"""小云雀 apiz 生图 / 参考图编辑（默认模型 apiz/gpt-image-2.6-flare）。

通过本机 apiz CLI 调用平台接口：
  apiz upload <file>                        -> 取 public_url（参考图必须是公网 URL）
  apiz generate <prompt> --model <id> --params '{...}' --json
  apiz tasks get <task_id> --json           -> 轮询（注意：tasks wait 会 404，不要用）

实测支持的参数（其余会 400）：
  reference_image_urls : string[]  最多 16 张，按顺序对应提示词里的图 1 / 图 2 ...
  aspect_ratio         : "9:16" | "16:9" | "1:1" | ...
  size                 : "1K" | "2K" | "4K"
  quality              : "low" | "medium" | "high" | ...
  output_format        : "png" | "jpeg" | "webp"
  width / height       : 自定义，必须成对出现

用法：
  python scripts/gen_image_apiz.py --prompt-file p.txt \
      -r ref/a.png -r ref/b.jpg -o out.png --aspect-ratio 9:16 --size 2K
"""
import argparse
import json
import pathlib
import shutil
import subprocess
import sys
import time
import urllib.request

APIZ_BIN = pathlib.Path(
    __import__("os").environ.get("APIZ_BIN", r"C:\Users\49707\.local\bin\apiz.exe")
)
DEFAULT_MODEL = "apiz/gpt-image-2.6-flare"
POLL_INTERVAL = 6
POLL_TIMEOUT = 900


class ApizError(RuntimeError):
    pass


def run_apiz(args, timeout=180):
    """调用 apiz CLI，返回解析后的 JSON。"""
    exe = str(APIZ_BIN)
    if not pathlib.Path(exe).exists():
        found = shutil.which("apiz")
        if not found:
            raise ApizError(
                f"找不到 apiz CLI（{exe}）。装好后用环境变量 APIZ_BIN 覆盖路径。"
            )
        exe = found
    proc = subprocess.run(
        [exe] + args + ["--json"],
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    out = (proc.stdout or "").strip()
    err = (proc.stderr or "").strip()
    if proc.returncode != 0:
        raise ApizError(err or out or f"apiz 退出码 {proc.returncode}")
    if not out:
        raise ApizError("apiz 没有返回内容")
    try:
        return json.loads(out)
    except json.JSONDecodeError:
        raise ApizError(f"apiz 返回的不是 JSON：{out[:300]}")


def upload(path, folder="ugc-ref"):
    """上传本地文件到 apiz CDN，返回公网 URL。"""
    p = pathlib.Path(path)
    if not p.exists():
        raise ApizError(f"文件不存在：{path}")
    data = run_apiz(["upload", str(p), "--folder", folder], timeout=300)
    url = data.get("public_url")
    if not url:
        raise ApizError(f"上传没有返回 public_url：{data}")
    return url


def is_remote(url):
    return url.startswith("http://") or url.startswith("https://")


def submit(prompt, model, params):
    data = run_apiz(
        ["generate", prompt, "--model", model, "--params", json.dumps(params)],
        timeout=180,
    )
    task_id = data.get("task_id") or data.get("id")
    if not task_id:
        raise ApizError(f"提交后没有拿到 task_id：{data}")
    return task_id, data.get("price")


def poll(task_id, timeout=POLL_TIMEOUT):
    deadline = time.time() + timeout
    while time.time() < deadline:
        data = run_apiz(["tasks", "get", task_id], timeout=120)
        status = data.get("status")
        if status in ("completed", "succeeded", "success"):
            return data
        if status in ("failed", "error", "cancelled", "canceled"):
            raise ApizError(f"任务失败：{json.dumps(data, ensure_ascii=False)[:400]}")
        time.sleep(POLL_INTERVAL)
    raise ApizError(f"轮询超时（{timeout}s），任务 {task_id} 仍在跑")


def download(url, dest):
    dest = pathlib.Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(url, timeout=300) as r:
        dest.write_bytes(r.read())
    return dest


def main():
    p = argparse.ArgumentParser(description="小云雀 apiz 生图 / 参考图编辑")
    p.add_argument("--prompt", help="提示词")
    p.add_argument("--prompt-file", help="提示词文件")
    p.add_argument("-r", "--ref", action="append", default=[], help="参考图（本地路径或 URL），可重复")
    p.add_argument("-o", "--out", required=True, help="输出路径（多图自动加序号）")
    p.add_argument("--model", default=DEFAULT_MODEL)
    p.add_argument("--aspect-ratio", default="9:16")
    p.add_argument("--size", default="1K", help="1K / 2K / 4K")
    p.add_argument("--quality", default="medium", help="low / medium / high / max")
    p.add_argument("--output-format", default="png")
    p.add_argument("--upload-folder", default="ugc-ref")
    p.add_argument("--wait", type=int, default=POLL_TIMEOUT, help="轮询超时秒数")
    args = p.parse_args()

    if args.prompt_file:
        prompt = pathlib.Path(args.prompt_file).read_text(encoding="utf-8").strip()
    elif args.prompt:
        prompt = args.prompt.strip()
    else:
        raise SystemExit("需要 --prompt 或 --prompt-file")
    if not prompt:
        raise SystemExit("提示词为空")

    refs = []
    for r in args.ref:
        refs.append(r if is_remote(r) else upload(r, args.upload_folder))

    params = {
        "aspect_ratio": args.aspect_ratio,
        "size": args.size,
        "quality": args.quality,
        "output_format": args.output_format,
    }
    if refs:
        params["reference_image_urls"] = refs

    print(f"模型 {args.model}｜参考图 {len(refs)} 张｜{args.aspect_ratio} {args.size} {args.quality}", flush=True)
    task_id, price = submit(prompt, args.model, params)
    print(f"已提交 task_id={task_id}｜预扣 {price} 积分", flush=True)

    data = poll(task_id, args.wait)
    images = (data.get("result") or {}).get("images") or []
    if not images:
        raise ApizError(f"任务完成但没有图片：{json.dumps(data, ensure_ascii=False)[:400]}")

    out = pathlib.Path(args.out)
    stem, suffix = out.stem, out.suffix or ".png"
    for i, item in enumerate(images):
        dest = out if len(images) == 1 else out.with_name(f"{stem}_{i + 1}{suffix}")
        download(item["url"], dest)
        print(f"已保存 {dest}", flush=True)


if __name__ == "__main__":
    try:
        main()
    except ApizError as e:
        raise SystemExit(str(e))
