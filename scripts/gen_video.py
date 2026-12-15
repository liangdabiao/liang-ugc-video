"""把一批视频任务提交到秘塔（MiniMax-H3 / HappyWan），轮询到完成并下载到本地。只用 Python 标准库。

用法（在项目文件夹里运行）：
  python scripts/gen_video.py jobs/batch1.json clips/
  python scripts/gen_video.py jobs/batch1.json clips/ --ir-first          # 先跑 Context IR 增强提示词再生成
  python scripts/gen_video.py jobs/batch1.json clips/ --upgrade-2k        # 审片通过后把 768P 升级成 2K

jobs 文件格式（路径都相对项目文件夹）：
  [
    {
      "id": "A01",
      "prompt_file": "prompts/A01_video.txt",
      "duration": 7,
      "resolution": "768P",
      "ratio": "9:16",
      "fast_mode": false,
      "context_ir_enabled": true,
      "generate_audio": true,
      "generate_tail_frame": true,
      "first_frame": "frames/A01.png",
      "last_frame": "frames/A01_end.png",
      "references": [
        {"path": "ref/master.png", "role": "reference_image"},
        {"path": "ref/product.png", "role": "reference_image"}
      ]
    }
  ]

参考图按数组顺序编号，提示词里的「图片1、图片2」就是它们；首帧/尾帧排在参考图之后。
输出目录里已经有 <id>.mp4 的任务会跳过。重跑某一段，先把旧文件改名。
"""
import argparse
import concurrent.futures
import json
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from metaso_api import (  # noqa: E402
    MetasoError, build_content, context_ir, create_video, download, estimate, get_video_task,
    poll_video, regenerate_2k, tail_frame_url, task_usage,
)

DEFAULT_RESOLUTION = "768P"
DEFAULT_RATIO = "9:16"


def load_prompt(job):
    if job.get("prompt_file"):
        p = pathlib.Path(job["prompt_file"])
        if not p.exists():
            raise SystemExit(f"{job.get('id')} 的提示词文件不存在：{job['prompt_file']}")
        return p.read_text(encoding="utf-8").strip()
    if job.get("prompt"):
        return job["prompt"].strip()
    raise SystemExit(f"{job.get('id')} 没有 prompt 或 prompt_file")


def job_payload(job, args):
    prompt = load_prompt(job)
    duration = int(args.duration or job.get("duration", 8))
    resolution = args.resolution or job.get("resolution", DEFAULT_RESOLUTION)
    ratio = args.ratio or job.get("ratio", DEFAULT_RATIO)
    model = job.get("model", "MiniMax-H3")
    generate_audio = bool(job.get("generate_audio", True)) if not args.no_audio else False

    content = build_content(
        prompt,
        references=job.get("references"),
        first_frame=job.get("first_frame"),
        last_frame=job.get("last_frame"),
        reference_video=job.get("reference_video"),
        reference_audio=job.get("reference_audio"),
    )

    if model.lower() == "happywan":
        # HappyWan（阿里百炼 Wan 4.0）参数和 MiniMax-H3 有一批硬差异：
        #   - 分辨率全小写：480p / 720p / 1080p
        #   - 不支持 fast_mode、Context IR、视频再生成
        #   - 音频开关在 model_parameters.generate_audio，不在顶层
        #   - 时长 2-45 整数秒，无自动时长
        #   - 首尾帧与参考素材互斥：用了首帧/尾帧就不能再传 references
        if (job.get("first_frame") or job.get("last_frame")) and job.get("references"):
            raise SystemExit(
                f"{job.get('id')}：HappyWan 不支持首尾帧与参考素材混用。"
                "要么只用首帧+尾帧（把母图/人设写进提示词），要么只用参考图（去掉首帧尾帧）。"
            )
        payload = {
            "model": "happywan",
            "content": content,
            "resolution": str(resolution).lower(),
            "duration": duration,
            "ratio": ratio,
            "model_parameters": {"generate_audio": generate_audio},
            "generate_tail_frame": bool(job.get("generate_tail_frame", False)),
            "aigc_watermark": bool(job.get("aigc_watermark", False)),
        }
        if job.get("seed") is not None:
            payload["model_parameters"]["seed"] = int(job["seed"])
        return payload, duration, payload["resolution"]

    payload = {
        "model": model,
        "content": content,
        "resolution": resolution,
        "duration": duration,
        "ratio": ratio,
        "fast_mode": bool(args.fast or job.get("fast_mode")),
        "context_ir_enabled": bool(job.get("context_ir_enabled", True)) if not args.no_ir else False,
        "generate_audio": generate_audio,
        "generate_tail_frame": bool(job.get("generate_tail_frame", False)),
        "aigc_watermark": bool(job.get("aigc_watermark", False)),
    }
    if args.ir_first:
        payload["context_ir_enabled"] = False
    return payload, duration, resolution


def run_context_ir(job, duration, ratio):
    """先跑 Context IR 拿增强提示词。

    关键：必须把首帧/参考图一起传进去。只传文本的话，IR 看不到画面，
    会凭空编一套服装和场景，跟真实首帧打架 —— 表现为视频中途硬切换装换景。
    """
    prompt = load_prompt(job)
    content = build_content(
        prompt,
        references=job.get("references"),
        first_frame=job.get("first_frame"),
        last_frame=job.get("last_frame"),
        reference_video=job.get("reference_video"),
        reference_audio=job.get("reference_audio"),
    )
    task_id = context_ir({
        "model": "MiniMax-H3",
        "content": content,
        "duration": duration,
        "ratio": ratio,
    })
    task = poll_video(task_id, interval=5)
    return (task.get("content") or {}).get("prompt", "")


def submit(job, payload):
    return create_video(payload)


def main():
    p = argparse.ArgumentParser(description="批量生成视频（MiniMax-H3 / HappyWan）")
    p.add_argument("jobs")
    p.add_argument("out_dir")
    p.add_argument("--resolution", help="覆盖 jobs 里的分辨率：480p / 768P / 1080p / 2K")
    p.add_argument("--ratio", help="覆盖画面比例，默认 9:16")
    p.add_argument("--duration", type=int, help="覆盖时长（秒）")
    p.add_argument("--fast", action="store_true", help="走优先通道，排队更快，按优先通道计价")
    p.add_argument("--no-ir", action="store_true", help="关闭 Context IR 提示词增强")
    p.add_argument("--ir-first", action="store_true", help="先用 Context IR 增强提示词，存到 prompts/<id>_ir.txt，再用增强版生成")
    p.add_argument("--no-audio", action="store_true", help="生成无音轨视频（注意：无音轨片段不能再升级 2K）")
    p.add_argument("--estimate", action="store_true", help="只预估积分，不提交任务")
    p.add_argument("--upgrade-2k", action="store_true", help="不生成新任务，把上一批已完成的 768P 升级成 2K")
    p.add_argument("--poll", type=int, default=8, help="轮询间隔秒数")
    p.add_argument("--timeout", type=int, default=1800, help="单任务最长等待秒数")
    args = p.parse_args()

    jobs_path = pathlib.Path(args.jobs)
    jobs = json.loads(jobs_path.read_text(encoding="utf-8"))
    out_dir = pathlib.Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    results_path = jobs_path.with_name(jobs_path.stem + "_results.json")
    results = {}
    if results_path.exists():
        results = json.loads(results_path.read_text(encoding="utf-8"))

    # ---- 2K 升级模式 ----
    if args.upgrade_2k:
        upgraded = []
        for job in jobs:
            jid = job["id"]
            info = results.get(jid)
            if not info or info.get("status") != "succeeded":
                print(jid, "没有已完成的 768P 任务，跳过", flush=True)
                continue
            src = info["task_id"]
            print(jid, "提交 2K 再生成…", flush=True)
            task_id = regenerate_2k(source_task_id=src)
            task = poll_video(task_id, interval=args.poll, timeout=args.timeout)
            url = (task.get("content") or {}).get("url")
            dest = out_dir / f"{jid}_2k.mp4"
            download(url, dest)
            usage = task_usage(task_id)
            info["task_id_2k"] = task_id
            info["video_2k"] = str(dest)
            info["credits_2k"] = usage.get("total_credits")
            upgraded.append(jid)
            print(jid, "2K 完成：", dest, "积分", usage.get("total_credits"), flush=True)
        results_path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
        print("升级完成：", "、".join(upgraded) or "无")
        return

    # ---- 预估模式 ----
    if args.estimate:
        total = 0
        for job in jobs:
            payload, duration, resolution = job_payload(job, args)
            data = estimate(
                model=payload["model"], resolution=resolution, output_seconds=duration,
                image_count=(len(job.get("references") or [])
                            + (1 if job.get("first_frame") else 0)
                            + (1 if job.get("last_frame") else 0)),
                fast_mode=payload.get("fast_mode", False),
                context_ir=payload.get("context_ir_enabled", False),
            ).get("data", {})
            print(job["id"], payload["model"], resolution, f"{duration}s", "预估积分", data.get("totalCreditCost"))
            total += data.get("totalCreditCost") or 0
        print("这一批合计约", round(total, 2), "积分")
        return

    # ---- 提交 ----
    pending = {}
    for job in jobs:
        jid = job["id"]
        out = out_dir / f"{jid}.mp4"
        if out.exists():
            print(jid, "已存在，跳过", flush=True)
            continue
        payload, duration, resolution = job_payload(job, args)
        if args.ir_first and payload["model"].lower() == "happywan":
            print(jid, "HappyWan 不支持 Context IR，跳过提示词增强", flush=True)
        elif args.ir_first:
            enhanced = run_context_ir(job, duration, payload["ratio"])
            ir_path = pathlib.Path("prompts") / f"{jid}_ir.txt"
            ir_path.parent.mkdir(parents=True, exist_ok=True)
            ir_path.write_text(enhanced, encoding="utf-8")
            payload["content"][0]["text"] = enhanced
            print(jid, "Context IR 增强提示词已存", ir_path, flush=True)
        try:
            task_id = submit(job, payload)
        except MetasoError as e:
            print(jid, "提交失败：", e, file=sys.stderr, flush=True)
            continue
        pending[task_id] = {"id": jid, "out": out, "started": time.time(),
                            "resolution": resolution, "duration": duration,
                            "tail": bool(payload.get("generate_tail_frame"))}
        results[jid] = {"task_id": task_id, "status": "submitted", "resolution": resolution,
                        "duration": duration, "video": str(out)}
        print(jid, "已提交", task_id, flush=True)
        time.sleep(0.5)

    # ---- 轮询 ----
    total_credits = 0.0
    failed = []
    while pending:
        time.sleep(args.poll)
        for tid, meta in list(pending.items()):
            try:
                task = get_video_task(tid)
            except MetasoError as e:
                print(meta["id"], "查询出错，稍后重试：", e, flush=True)
                continue
            status = task.get("status")
            if status == "succeeded":
                content = task.get("content") or {}
                url = content.get("url")
                download(url, meta["out"])
                tail_path = None
                if meta.get("tail"):
                    try:
                        tail = pathlib.Path("frames") / f"{meta['id']}_tail.jpg"
                        download(tail_frame_url(url), tail)
                        tail_path = str(tail)
                        print(meta["id"], "尾帧已存", tail, flush=True)
                    except MetasoError as e:
                        print(meta["id"], "尾帧下载失败：", e, flush=True)
                usage = task_usage(tid)
                credits = usage.get("total_credits")
                total_credits += credits or 0
                results[meta["id"]] = {
                    "task_id": tid, "status": "succeeded", "resolution": meta["resolution"],
                    "duration": meta["duration"], "video": str(meta["out"]),
                    "tail_frame": tail_path, "credits": credits,
                    "result_prompt": task.get("result_prompt"),
                }
                print(meta["id"], "完成", meta["out"], "积分", credits, flush=True)
                del pending[tid]
            elif status in ("failed", "cancelled"):
                err = task.get("error") or {}
                print(meta["id"], "失败：", err.get("message") or status, file=sys.stderr, flush=True)
                results[meta["id"]] = {"task_id": tid, "status": status, "error": err}
                failed.append(meta["id"])
                del pending[tid]
            elif time.time() - meta["started"] > args.timeout:
                print(meta["id"], "等超时了，任务号", tid, flush=True)
                results[meta["id"]] = {"task_id": tid, "status": "timeout"}
                failed.append(meta["id"])
                del pending[tid]

    results_path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print("这一批合计积分", round(total_credits, 2))
    if failed:
        raise SystemExit("没完成的段：" + "、".join(failed))


if __name__ == "__main__":
    main()
