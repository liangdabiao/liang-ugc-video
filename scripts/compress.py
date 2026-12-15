"""把视频压到适合放进 GitHub 仓库 / 网页展示的体积。只用 Python 标准库 + ffmpeg。

用法（在项目文件夹里运行）：
  python scripts/compress.py clips/A01.mp4 --out-dir web/ --max-mb 1.0
  python scripts/compress.py clips/*.mp4 --out-dir web/ --max-mb 1.5 --width 540
  python scripts/compress.py clips/*.mp4 --inplace          # 原地覆盖（先自动备份 .bak）

规则：
  1. 输出 H.264 + yuv420p + AAC，faststart（浏览器边下边播），主流播放器通吃
  2. 体积达标策略：按 crf 阶梯 30 -> 32 -> 34 -> 36 逐级降质，
     仍超限则按 0.85 缩放长边重试，直到 --max-mb 或到最小画质为止
  3. 音轨保留但压到 64k 单声道；--no-audio 可去掉音轨（再省 ~10%）
  4. --inplace 会先在同目录留一份 <name>.bak 备份，确认无误可自行删除
"""
import argparse
import pathlib
import shutil
import subprocess
import sys


def need_ffmpeg():
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise SystemExit("没找到 ffmpeg / ffprobe。Windows 用 winget install Gyan.FFmpeg，macOS 用 brew install ffmpeg。")


def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-show_entries", "stream=codec_type,width,height", "-of", "json", str(path)],
        capture_output=True, text=True, check=True,
    ).stdout
    import json
    data = json.loads(out)
    duration = float(data.get("format", {}).get("duration") or 0)
    for s in data.get("streams", []):
        if s.get("codec_type") == "video":
            return duration, int(s["width"]), int(s["height"])
    return duration, 0, 0


def has_audio(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
         "-of", "json", str(path)],
        capture_output=True, text=True, check=True,
    ).stdout
    import json
    return bool(json.loads(out).get("streams"))


def encode(src, dst, crf, width, with_audio):
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(src)]
    if width:
        cmd += ["-vf", f"scale='min({width},iw)':-2:flags=bicubic"]
    cmd += [
        "-c:v", "libx264", "-preset", "slow", "-crf", str(crf),
        "-pix_fmt", "yuv420p", "-profile:v", "main",
    ]
    if with_audio:
        cmd += ["-c:a", "aac", "-b:a", "64k", "-ac", "1"]
    else:
        cmd += ["-an"]
    cmd += ["-movflags", "+faststart", str(dst)]
    subprocess.run(cmd, check=True)
    return pathlib.Path(dst).stat().st_size


def compress_one(src, out_path, max_bytes, width, keep_audio):
    """阶梯降质直到达标。返回 (最终大小, crf, 实际宽度)。"""
    duration, w, h = probe(src)
    audio = keep_audio and has_audio(src)
    attempts = []
    crfs = [30, 32, 34, 36]
    scales = [width] if width else [None]
    # 达标太慢时再叠加缩放
    if not width:
        scales = [None]
        if w:
            scales += [int(w * 0.75) // 2 * 2, int(w * 0.6) // 2 * 2]

    best = None
    for sc in scales:
        for crf in crfs:
            tmp = out_path.with_suffix(".tmp.mp4")
            size = encode(src, tmp, crf, sc, audio)
            attempts.append((sc, crf, size))
            if best is None or size < best[2]:
                best = (sc, crf, size)
            if size <= max_bytes:
                shutil.move(str(tmp), str(out_path))
                return size, crf, sc, attempts
            tmp.unlink(missing_ok=True)
    # 都不达标：保留最小的那次
    sc, crf, size = best
    tmp = out_path.with_suffix(".tmp.mp4")
    encode(src, tmp, crf, sc, audio)
    shutil.move(str(tmp), str(out_path))
    return size, crf, sc, attempts


def main():
    need_ffmpeg()
    p = argparse.ArgumentParser(description="压缩视频体积")
    p.add_argument("inputs", nargs="+", help="要压缩的视频")
    p.add_argument("--out-dir", default="web", help="输出目录，默认 web/")
    p.add_argument("--max-mb", type=float, default=1.0, help="单个文件目标上限（MiB），默认 1.0")
    p.add_argument("--width", type=int, default=0, help="缩放到指定宽度（保持比例），0 表示不缩放")
    p.add_argument("--no-audio", action="store_true", help="去掉音轨")
    p.add_argument("--inplace", action="store_true", help="原地覆盖原文件（自动留 .bak 备份）")
    args = p.parse_args()

    max_bytes = int(args.max_mb * 1048576)
    out_dir = pathlib.Path(args.out_dir)

    for item in args.inputs:
        src = pathlib.Path(item)
        if not src.exists():
            print(f"跳过（不存在）：{src}")
            continue
        if args.inplace:
            out_path = src
            bak = src.with_suffix(src.suffix + ".bak")
            if not bak.exists():
                shutil.copy2(src, bak)
        else:
            out_dir.mkdir(parents=True, exist_ok=True)
            out_path = out_dir / src.name

        size, crf, sc, attempts = compress_one(src, out_path, max_bytes, args.width, not args.no_audio)
        before = src.stat().st_size
        tag = f"crf{crf}" + (f" @{sc}px" if sc else "")
        print(f"{src.name}: {before/1048576:.2f}MiB -> {size/1048576:.2f}MiB  ({tag})")
        if size > max_bytes:
            print(f"  ! 仍超 --max-mb {args.max_mb}MiB，已是最小体积，可再降画质或改用 --width 缩放")


if __name__ == "__main__":
    main()
