"""秘塔开放平台 API 客户端 + 命令行工具（视频主线 MiniMax-H3 / HappyWan，
生图走即梦 Seedream，本文件里 image_generation 备用）。只用 Python 标准库。

命令行：
  python scripts/metaso_api.py models                   # 当前账号可用模型
  python scripts/metaso_api.py balance                  # 积分余额
  python scripts/metaso_api.py prices                   # 公开价格表
  python scripts/metaso_api.py tasks                    # 最近任务列表（免费）
  python scripts/metaso_api.py transactions             # 积分流水（免费）
  python scripts/metaso_api.py task <task_id>           # 查视频任务状态
  python scripts/metaso_api.py usage <task_id>          # 单任务积分拆分
  python scripts/metaso_api.py cancel <task_id>         # 取消排队/运行中的任务
  python scripts/metaso_api.py regen <task_id>          # 768P -> 2K 再生成
  python scripts/metaso_api.py estimate --resolution 2K --duration 5
  python scripts/metaso_api.py context-ir --prompt "..." --duration 5 --ratio 9:16

⚠️ 扣钱的接口只有四个：video_generation / h3_context_ir / video_regeneration /
   image_generation。其余（models / balance / prices / tasks / transactions /
   task / usage / estimate / cancel）全部免费。
   **想确认某个模型能不能用，用 models / tasks / estimate 这类免费命令，不要
   提交生成任务去「试一下」——seedance-2.5 一条 4 秒 720p 就是 1042.88 积分。**

库里给其他脚本用的接口：
  create_video / get_video_task / poll_video / download_video / tail_frame_url
  create_image / get_image_task / poll_image / download_image
  context_ir / regenerate_2k / balance / estimate / models / prices
  list_tasks / list_transactions（均免费）
  media_ref（本地文件 -> mm_file:// 或 base64 data URI）
"""
import argparse
import base64
import json
import mimetypes
import pathlib
import sys
import time
import urllib.error
import urllib.request
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import auth_headers, base_url, require, setting  # noqa: E402

VIDEO_CREATE = "/api/minimax/v2/video_generation"
VIDEO_QUERY = "/api/minimax/v2/query/video_generation"
VIDEO_REGEN = "/api/minimax/v2/video_regeneration"
CONTEXT_IR = "/api/minimax/v2/h3_context_ir"
IMAGE_CREATE = "/api/minimax/v2/image_generation"
IMAGE_QUERY = "/api/minimax/v2/query/image_generation"
CREDITS_BALANCE = "/api/minimax/v2/credits/balance"
CREDITS_ESTIMATE = "/api/minimax/v2/credits/estimate"
CREDITS_TRANSACTIONS = "/api/minimax/v2/credits/transactions"
MODELS = "/api/minimax/v1/models"
PRICES = "/api/h3/prices"

MANIFEST_NAME = "assets.json"
MAX_IMAGE_BYTES = 30 * 1024 * 1024
MAX_BODY_BYTES = 64 * 1024 * 1024
TERMINAL_OK = ("succeeded",)
TERMINAL_BAD = ("failed", "cancelled")


class MetasoError(RuntimeError):
    def __init__(self, message, status=None, code=None, request_id=None):
        super().__init__(message)
        self.status = status
        self.code = code
        self.request_id = request_id


# --------------------------------------------------------------------------- #
# 基础请求
# --------------------------------------------------------------------------- #
def request(method, path, body=None, headers=None, timeout=90, raw=False):
    url = path if path.startswith("http") else base_url() + path
    data = json.dumps(body).encode("utf-8") if body is not None else None
    hdrs = dict(headers or auth_headers())
    if data is not None and len(data) > MAX_BODY_BYTES:
        raise MetasoError(f"请求体 {len(data) / 1048576:.1f}MiB 超过 64MiB 上限")
    req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            payload = resp.read()
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", errors="replace")
        try:
            err = json.loads(detail).get("error", {})
            msg = err.get("message") or detail[:300]
            code = err.get("code")
            rid = json.loads(detail).get("request_id")
        except Exception:  # noqa: BLE001
            msg, code, rid = detail[:300], None, None
        raise MetasoError(f"HTTP {e.code}: {msg}", status=e.code, code=code, request_id=rid) from e
    except urllib.error.URLError as e:
        raise MetasoError(f"连不上 {base_url()}：{e.reason}") from e
    if raw:
        return payload
    text = payload.decode("utf-8", errors="replace")
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        raise MetasoError(f"返回不是 JSON：{text[:200]}") from e


def download(url, out_path, timeout=300):
    """下载签名链接产物（不需要 Authorization）。"""
    out_path = pathlib.Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_path.with_suffix(out_path.suffix + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": "liang-ugc-video/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp, open(tmp, "wb") as f:
        while True:
            chunk = resp.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)
    size = tmp.stat().st_size
    if size < 1024:
        tmp.unlink()
        raise MetasoError(f"下载到的文件只有 {size} 字节，不是有效产物")
    tmp.replace(out_path)
    return out_path


# --------------------------------------------------------------------------- #
# 素材清单：H3 生图产物用 mm_file:// 复用，省掉公网中转
# --------------------------------------------------------------------------- #
def manifest_path():
    return pathlib.Path(MANIFEST_NAME)


def load_manifest():
    p = manifest_path()
    if not p.exists():
        return {}
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def save_manifest(data):
    manifest_path().write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def _rel(path):
    return str(pathlib.Path(path)).replace("\\", "/")


def remember_asset(path, file_id=None, url=None, kind="image"):
    if not file_id and not url:
        return
    man = load_manifest()
    entry = man.setdefault(_rel(path), {})
    entry["kind"] = kind
    if file_id:
        entry["file_id"] = file_id
    if url:
        entry["url"] = url
    save_manifest(man)


def media_ref(path, allow_data=True):
    """本地素材 -> 可直接塞进请求体的地址。

    优先级：本来就是 URL / mm_file:// > 清单里的 file_id（mm_file://）> base64 data URI。
    """
    s = str(path)
    if s.startswith(("http://", "https://", "data:", "mm_file://")):
        return s
    p = pathlib.Path(s)
    if not p.exists():
        raise MetasoError(f"素材不存在：{s}")
    man = load_manifest()
    entry = man.get(_rel(p)) or {}
    if entry.get("file_id"):
        return "mm_file://" + entry["file_id"]
    if not allow_data:
        raise MetasoError(f"{s} 不是本账号生成的素材，只能传公网 HTTP(S) 链接")
    raw = p.read_bytes()
    if len(raw) > MAX_IMAGE_BYTES:
        raise MetasoError(f"{s} 超过 30MiB，请压缩或改传公网链接")
    mime = mimetypes.guess_type(p.name)[0] or "image/png"
    return "data:" + mime + ";base64," + base64.b64encode(raw).decode("ascii")


# --------------------------------------------------------------------------- #
# 视频
# --------------------------------------------------------------------------- #
def create_video(payload, idempotency_key=None):
    headers = auth_headers()
    headers["Idempotency-Key"] = idempotency_key or str(uuid.uuid4())
    result = request("POST", VIDEO_CREATE, payload, headers=headers, timeout=120)
    task_id = result.get("task_id")
    if not task_id:
        raise MetasoError(f"创建视频任务没有返回 task_id：{result}")
    return task_id


def get_video_task(task_id, return_result_prompt=False):
    path = f"{VIDEO_QUERY}/{task_id}"
    if return_result_prompt:
        path += "?return_result_prompt=true"
    return request("GET", path, timeout=60).get("task", {})


def cancel_video(task_id):
    return request("DELETE", f"{VIDEO_CREATE}/{task_id}", timeout=60)


def poll_video(task_id, interval=8, timeout=1800, on_status=None):
    started = time.time()
    last = None
    while time.time() - started < timeout:
        task = get_video_task(task_id)
        status = task.get("status")
        if status != last:
            last = status
            if on_status:
                on_status(status, task)
        if status in TERMINAL_OK:
            return task
        if status in TERMINAL_BAD:
            err = task.get("error") or {}
            raise MetasoError(
                f"任务 {task_id} {status}：{err.get('message') or err or '未知错误'}",
                code=err.get("code"),
            )
        time.sleep(interval)
    raise MetasoError(f"任务 {task_id} 等待超时（{timeout}s）")


def tail_frame_url(video_url):
    """尾帧链接复用同一套 expires/signature，把 /content 换成 /last-frame。"""
    return video_url.replace("/content?", "/last-frame?", 1)


def task_usage(task_id):
    return request("GET", f"{VIDEO_QUERY}/{task_id}/usage", timeout=60)


def regenerate_2k(source_task_id=None, content=None, idempotency_key=None):
    if bool(source_task_id) == bool(content):
        raise MetasoError("source_task_id 与 content 必须且只能提供其一")
    payload = {"model": "MiniMax-H3", "resolution": "2K"}
    if source_task_id:
        payload["source_task_id"] = source_task_id
    else:
        payload["content"] = content
    headers = auth_headers()
    headers["Idempotency-Key"] = idempotency_key or str(uuid.uuid4())
    result = request("POST", VIDEO_REGEN, payload, headers=headers, timeout=120)
    return result.get("task_id")


def context_ir(payload, idempotency_key=None):
    headers = auth_headers()
    headers["Idempotency-Key"] = idempotency_key or str(uuid.uuid4())
    result = request("POST", CONTEXT_IR, payload, headers=headers, timeout=120)
    return result.get("task_id")


def build_content(prompt, references=None, first_frame=None, last_frame=None,
                  reference_video=None, reference_audio=None, text_type="text"):
    """按固定顺序拼 content 数组。

    顺序：text -> references(参考图) -> first_frame -> last_frame。
    于是提示词里的「图片1、图片2」= references 的出现顺序，
    首帧/尾帧在图片编号之后，用「首帧/尾帧」称呼，不用编号。
    """
    content = []
    if prompt:
        content.append({"type": text_type, "text": prompt})
    for ref in references or []:
        role = ref.get("role", "reference_image")
        content.append({
            "type": "image_url",
            "image_url": {"url": media_ref(ref["path"])},
            "role": role,
        })
    if first_frame:
        content.append({
            "type": "image_url",
            "image_url": {"url": media_ref(first_frame)},
            "role": "first_frame",
        })
    if last_frame:
        content.append({
            "type": "image_url",
            "image_url": {"url": media_ref(last_frame)},
            "role": "last_frame",
        })
    if reference_video:
        content.append({
            "type": "video_url",
            "video_url": {"url": media_ref(reference_video, allow_data=False)},
            "role": "reference_video",
        })
    if reference_audio:
        content.append({
            "type": "audio_url",
            "audio_url": {"url": media_ref(reference_audio, allow_data=False)},
            "role": "reference_audio",
        })
    return content


# --------------------------------------------------------------------------- #
# 图片
# --------------------------------------------------------------------------- #
def create_image(payload, idempotency_key=None):
    headers = auth_headers()
    headers["Idempotency-Key"] = idempotency_key or str(uuid.uuid4())
    result = request("POST", IMAGE_CREATE, payload, headers=headers, timeout=120)
    return result.get("task_id"), result.get("output_format", "jpeg")


def get_image_task(task_id):
    return request("GET", f"{IMAGE_QUERY}/{task_id}", timeout=60).get("task", {})


def poll_image(task_id, interval=4, timeout=900, on_status=None):
    started = time.time()
    last = None
    while time.time() - started < timeout:
        task = get_image_task(task_id)
        status = task.get("status")
        if status != last:
            last = status
            if on_status:
                on_status(status, task)
        if status == "succeeded":
            return task
        if status == "failed":
            raise MetasoError(f"生图任务 {task_id} 失败：{task.get('error_message') or '未知错误'}")
        time.sleep(interval)
    raise MetasoError(f"生图任务 {task_id} 等待超时（{timeout}s）")


# --------------------------------------------------------------------------- #
# 账户
# --------------------------------------------------------------------------- #
def balance():
    return request("GET", CREDITS_BALANCE, timeout=30)


def estimate(model="MiniMax-H3", task_type="GENERATION", resolution="2K",
             output_seconds=5, input_seconds=0, image_count=0,
             fast_mode=False, context_ir=True):
    payload = {
        "model": model,
        "taskType": task_type,
        "resolution": resolution,
        "outputVideoSeconds": output_seconds,
        "inputVideoSeconds": input_seconds,
        "inputImageCount": image_count,
        "fastMode": fast_mode,
        "contextIrEnabled": context_ir,
    }
    return request("POST", CREDITS_ESTIMATE, payload, timeout=30)


def models():
    return request("GET", MODELS, timeout=30)


def prices():
    return request("GET", PRICES, headers={"Content-Type": "application/json"}, timeout=30)


def list_tasks(page_num=1, page_size=50, status=None):
    """分页查询最近 7 天的视频生成任务。免费查询，不产生任何扣费。"""
    q = f"{VIDEO_QUERY}?page_num={page_num}&page_size={page_size}"
    if status:
        q += f"&filter.status={status}"
    return request("GET", q, timeout=30)


def list_transactions(page_num=1, page_size=20):
    """分页查询积分流水。免费查询，不产生任何扣费。"""
    return request("GET", f"{CREDITS_TRANSACTIONS}?page_num={page_num}&page_size={page_size}", timeout=30)


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def _cmd_task(args):
    task = get_video_task(args.task_id, return_result_prompt=True)
    print(json.dumps(task, ensure_ascii=False, indent=2))


def _cmd_usage(args):
    print(json.dumps(task_usage(args.task_id), ensure_ascii=False, indent=2))


def _cmd_tasks(args):
    """列出最近的任务。免费——想知道账号跑过什么、某模型是否可用，用这个而不是真金白银去试。"""
    data = list_tasks(page_num=args.page_num, page_size=args.page_size, status=args.status)
    items = (data.get("data") or {}).get("items") or data.get("items") or []
    import datetime
    print(f"最近任务 {len(items)} 条（查询免费，不扣费）：")
    for it in items:
        ts = it.get("create_time") or it.get("created_at") or 0
        when = datetime.datetime.fromtimestamp(ts).strftime("%m-%d %H:%M:%S") if ts else "?"
        print(f"  {when} | {it.get('model', '?'):20s} | {it.get('task_type', '?'):14s} | "
              f"{it.get('status', '?'):10s} | {it.get('task_id') or it.get('id') or ''}")


def _cmd_transactions(args):
    """列出积分流水。免费——用来核对花了什么、什么时候花的。"""
    data = list_transactions(page_num=args.page_num, page_size=args.page_size)
    items = (data.get("data") or {}).get("items") or data.get("items") or []
    total = 0.0
    for it in items:
        amt = it.get("amount") or 0
        total += amt
        print(f"  {it.get('createTime', '?')} | {it.get('type', '?'):8s} | {amt:>10.2f} | "
              f"余额 {it.get('balanceAfter')} | {it.get('reason', '')[:80]}")
    print(f"\n合计 {total:.2f} 积分（{len(items)} 条，查询免费，不扣费）")


def _cmd_cancel(args):
    print(json.dumps(cancel_video(args.task_id), ensure_ascii=False, indent=2))


def _cmd_regen(args):
    task_id = regenerate_2k(source_task_id=args.task_id)
    print("2K 再生成任务：", task_id)
    task = poll_video(task_id, interval=8)
    url = (task.get("content") or {}).get("url")
    print("完成，下载地址：", url)
    print(json.dumps(task_usage(task_id), ensure_ascii=False, indent=2))


def _cmd_estimate(args):
    print(json.dumps(estimate(resolution=args.resolution, output_seconds=args.duration,
                               image_count=args.image_count, fast_mode=args.fast,
                               context_ir=not args.no_context_ir), ensure_ascii=False, indent=2))


def _cmd_context_ir(args):
    payload = {
        "model": "MiniMax-H3",
        "content": [{"type": "text", "text": args.prompt}],
        "duration": args.duration,
        "ratio": args.ratio,
    }
    task_id = context_ir(payload)
    task = poll_video(task_id, interval=5)
    print((task.get("content") or {}).get("prompt", ""))


def main():
    p = argparse.ArgumentParser(description="秘塔 H3 API 小工具")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("models", help="可用模型列表")
    sub.add_parser("balance", help="积分余额")
    sub.add_parser("prices", help="公开价格表")

    t = sub.add_parser("task", help="查任务")
    t.add_argument("task_id")
    t.set_defaults(func=_cmd_task)

    u = sub.add_parser("usage", help="单任务积分拆分")
    u.add_argument("task_id")
    u.set_defaults(func=_cmd_usage)

    ts = sub.add_parser("tasks", help="列出最近的任务（免费）")
    ts.add_argument("--page-num", type=int, default=1)
    ts.add_argument("--page-size", type=int, default=50)
    ts.add_argument("--status", choices=["queued", "running", "succeeded", "failed", "cancelled"])
    ts.set_defaults(func=_cmd_tasks)

    tr = sub.add_parser("transactions", help="积分流水（免费）")
    tr.add_argument("--page-num", type=int, default=1)
    tr.add_argument("--page-size", type=int, default=20)
    tr.set_defaults(func=_cmd_transactions)

    c = sub.add_parser("cancel", help="取消任务")
    c.add_argument("task_id")
    c.set_defaults(func=_cmd_cancel)

    r = sub.add_parser("regen", help="768P -> 2K 再生成")
    r.add_argument("task_id")
    r.set_defaults(func=_cmd_regen)

    e = sub.add_parser("estimate", help="积分预估")
    e.add_argument("--resolution", default="2K")
    e.add_argument("--duration", type=int, default=5)
    e.add_argument("--image-count", type=int, default=0)
    e.add_argument("--fast", action="store_true")
    e.add_argument("--no-context-ir", action="store_true")
    e.set_defaults(func=_cmd_estimate)

    ci = sub.add_parser("context-ir", help="提示词增强")
    ci.add_argument("--prompt", required=True)
    ci.add_argument("--duration", type=int, default=5)
    ci.add_argument("--ratio", default="9:16")
    ci.set_defaults(func=_cmd_context_ir)

    args = p.parse_args()
    if args.cmd == "models":
        print(json.dumps(models(), ensure_ascii=False, indent=2))
    elif args.cmd == "balance":
        print(json.dumps(balance(), ensure_ascii=False, indent=2))
    elif args.cmd == "prices":
        print(json.dumps(prices(), ensure_ascii=False, indent=2))
    else:
        args.func(args)


if __name__ == "__main__":
    main()
