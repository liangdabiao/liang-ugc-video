"""即梦 Seedream 5.5 生图封装（走 dreamina-canvas CLI）。

即梦 CLI 路径：C:\\Users\\49707\\bin\\dreamina-canvas.exe（可用 DREAMINA_BIN 覆盖）。

用法（在项目文件夹里运行）：
  # 文生图（母图）
  python scripts/gen_image_jimeng.py --prompt-file ref/master_prompt.txt -o ref/master.png

  # 图生图：第一张参考图=母图，第二张=产品图
  python scripts/gen_image_jimeng.py --prompt-file prompts/A01_frame.txt \
      -r ref/master.png -r ref/product.png -o frames/A01.png

参数：
  --prompt / --prompt-file   提示词，二选一（最多 5000 字符）
  -r / --ref                 参考图，可写多次；顺序 = 提示词里 <Picture 1>、<Picture 2> 的顺序，最多 10 张
  -o / --output              输出路径；-n 大于 1 时自动加 _1、_2 后缀
  -n                         出几张，默认 1
  --ratio                    宽高比，默认 9:16（可选 1:1 3:4 16:9 4:3 9:16 2:3 3:2 21:9）
  --resolution               1.5K / 2K / 3K，默认 1.5K（2K 与 3K 需要 VIP）
  --model                    默认 seedream_5.5，也可换 seedream_5.0_pro / seedream_4.7 等
  --canvas                   即梦画布 projectId；不给就自动用当前画布
  --new-canvas               新建一个画布并记住 projectId（存到项目 .dreamina_canvas）
  --dry-run                  只本地校验，不提交生成
  --json                     额外把返回的 JSON 打到标准输出

说明：即梦 CLI 按「画布 → 节点」工作，同一画布里会留下节点记录，这是正常的。
"""
import argparse
import json
import os
import pathlib
import shutil
import subprocess
import sys
import uuid

MAX_PROMPT = 5000
MAX_REFS = 10

CLI_CANDIDATES = [
    os.environ.get("DREAMINA_BIN", ""),
    r"C:\Users\49707\bin\dreamina-canvas.exe",
    shutil.which("dreamina-canvas") or "",
    shutil.which("dreamina-canvas.exe") or "",
]

RATIOS = ["1:1", "3:4", "16:9", "4:3", "9:16", "2:3", "3:2", "21:9"]
RESOLUTIONS = ["1.5K", "2K", "3K"]


def find_cli():
    for c in CLI_CANDIDATES:
        if c and pathlib.Path(c).exists():
            return c
    raise SystemExit(
        "找不到 dreamina-canvas CLI。已尝试：\n  " + "\n  ".join(c for c in CLI_CANDIDATES if c)
        + "\n安装后可用环境变量 DREAMINA_BIN 指定路径。"
    )


def run_cli(cli, args, check=True):
    cmd = [cli, "--format", "json"] + args
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = (proc.stdout or "").strip()
    if not out:
        detail = (proc.stderr or "").strip()[:800]
        raise SystemExit(f"即梦 CLI 没有返回内容（退出码 {proc.returncode}）：\n{detail}")
    try:
        data = json.loads(out)
    except json.JSONDecodeError:
        raise SystemExit(f"即梦 CLI 返回的不是 JSON：\n{out[:800]}")
    if not data.get("ok"):
        err = data.get("error") or {}
        diag = "; ".join(d.get("detail", "") for d in err.get("diagnostics", []) if d.get("detail"))
        raise SystemExit(
            f"即梦 CLI 报错：code={err.get('code')} {err.get('message')}"
            + (f"（{diag}）" if diag else "")
        )
    if check and proc.returncode != 0:
        raise SystemExit(f"即梦 CLI 退出码 {proc.returncode}")
    return data.get("data") or {}


def canvas_state_file():
    return pathlib.Path(__file__).resolve().parent.parent.parent.parent / ".dreamina_canvas"


def resolve_canvas(cli, args):
    """返回 projectId。优先用命令行参数，其次项目记忆文件，最后当前画布。"""
    if args.canvas:
        return args.canvas, None
    state = canvas_state_file()
    if state.exists():
        saved = state.read_text(encoding="utf-8").strip()
        if saved:
            return saved, None
    if args.new_canvas:
        data = run_cli(cli, ["canvas", "create", "ugc-h3 工作画布", "--use"])
        pid = data["project"]["projectId"]
        state.write_text(pid, encoding="utf-8")
        return pid, data["project"].get("webUrl")
    cur = run_cli(cli, ["canvas", "current"])
    canvas = (cur.get("currentCanvas") or {}).get("canvas") or {}
    pid = canvas.get("projectId")
    if not pid:
        raise SystemExit(
            "拿不到即梦画布。用 --new-canvas 新建一个，或用 --canvas <projectId> 指定。"
        )
    return pid, canvas.get("webUrl")


def upload(cli, path, pid, name=None):
    data = run_cli(cli, [
        "resource", "upload", "--file", str(path),
        "--project-id", pid, "--name", name or pathlib.Path(path).name,
    ])
    return data["resourceId"]


def generate(cli, args, pid, prompt, refs, ratio, resolution, model, count):
    node_args = [
        "node", "create", "image",
        "--model", model,
        "--mode", "i2i" if refs else "t2i",
        "--prompt", prompt,
        "--ratio", ratio,
        "--resolution", resolution,
        "--count", str(count),
        "--project-id", pid,
        "--run", "--wait", "--timeout", "8m",
    ]
    for rid in refs:
        node_args += ["--ref", f"res:{rid}"]
    node_args += ["--yes"]
    data = run_cli(cli, node_args)
    sub = data.get("submission") or {}
    resources = [r["resourceId"] for r in sub.get("resources", []) if r.get("state") == "succeeded"]
    if not resources:
        raise SystemExit(f"生成没有拿到产物：{json.dumps(data, ensure_ascii=False)[:500]}")
    node = data.get("node") or {}
    return {
        "node_id": node.get("nodeId"),
        "submit_id": sub.get("submitId"),
        "resource_ids": resources,
        "quote": data.get("quote") or {},
    }


def download(cli, resource_id, pid, out_path):
    tmp_dir = out_path.parent
    tmp_dir.mkdir(parents=True, exist_ok=True)
    data = run_cli(cli, ["resource", "download", resource_id, "-o", str(tmp_dir), "--project-id", pid])
    src = pathlib.Path(data["path"])
    if src.resolve() != out_path.resolve():
        if out_path.exists():
            out_path.unlink()
        shutil.move(str(src), str(out_path))
    return data


def main():
    p = argparse.ArgumentParser(description="用即梦 Seedream 5.5 生图")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--prompt")
    g.add_argument("--prompt-file")
    p.add_argument("-r", "--ref", action="append", default=[])
    p.add_argument("-o", "--output", required=True)
    p.add_argument("-n", type=int, default=1)
    p.add_argument("--ratio", default="9:16", choices=RATIOS)
    p.add_argument("--resolution", default="1.5K", choices=RESOLUTIONS)
    p.add_argument("--model", default="seedream_5.5")
    p.add_argument("--canvas", default="")
    p.add_argument("--new-canvas", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--json", action="store_true")
    args = p.parse_args()

    prompt = args.prompt if args.prompt else pathlib.Path(args.prompt_file).read_text(encoding="utf-8").strip()
    if not prompt:
        raise SystemExit("提示词是空的")
    if len(prompt) > MAX_PROMPT:
        raise SystemExit(f"提示词 {len(prompt)} 字符，超过上限 {MAX_PROMPT}")
    if len(args.ref) > MAX_REFS:
        raise SystemExit(f"参考图最多 {MAX_REFS} 张")
    for r in args.ref:
        if not pathlib.Path(r).exists():
            raise SystemExit(f"参考图不存在：{r}")
    if args.resolution in ("2K", "3K") and not args.model.startswith("seedream_5.5"):
        print(f"提示：{args.model} 可能不支持 {args.resolution}", file=sys.stderr)

    cli = find_cli()

    if args.dry_run:
        print(json.dumps({
            "ok": True,
            "plan": {
                "cli": cli, "model": args.model,
                "mode": "i2i" if args.ref else "t2i",
                "ratio": args.ratio, "resolution": args.resolution,
                "count": args.n, "refs": args.ref,
                "prompt_len": len(prompt),
            },
        }, ensure_ascii=False, indent=2))
        return

    pid, web_url = resolve_canvas(cli, args)
    print(f"画布 projectId={pid}", file=sys.stderr)
    if web_url:
        print(f"画布链接 {web_url}", file=sys.stderr)

    ref_ids = [upload(cli, r, pid) for r in args.ref]
    if ref_ids:
        print(f"已上传参考图 {len(ref_ids)} 张", file=sys.stderr)

    out = pathlib.Path(args.output)
    results = []
    if args.n == 1:
        plan = [(out, None)]
    else:
        plan = [(out.with_name(f"{out.stem}_{i}{out.suffix}"), None) for i in range(1, args.n + 1)]

    for target, _ in plan:
        info = generate(cli, args, pid, prompt, ref_ids, args.ratio, args.resolution, args.model, 1)
        rid = info["resource_ids"][0]
        dl = download(cli, rid, pid, target)
        results.append({
            "path": str(target),
            "node_id": info["node_id"],
            "submit_id": info["submit_id"],
            "resource_id": rid,
            "bytes": dl.get("size"),
            "canvas_url": web_url,
        })
        print("已保存", target, file=sys.stderr)

    if args.json:
        print(json.dumps({"ok": True, "results": results}, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
