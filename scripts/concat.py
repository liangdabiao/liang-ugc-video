"""把生成的片段拼成一条成片。只用 Python 标准库 + ffmpeg。

用法（在项目文件夹里运行）：
  python scripts/concat.py --out final/ugc.mp4 clips/A01.mp4 clips/A02.mp4 clips/B01.mp4 --mute clips/B01.mp4
  python scripts/concat.py --out final/ugc.mp4 clips/A01.mp4 clips/A02.mp4 --bgm music.mp3

规则：
  --mute 指定的片段保留画面但静音（B-roll 盖在 A-roll 上时用），其余片段声音保留
  所有片段统一缩放到 --size（默认 1080x1920 竖版）、--fps（默认 30）、立体声 48k
  输出 H.264 + yuv420p + AAC，主流平台可直接上传
"""
import argparse
import json
import pathlib
import shutil
import subprocess


def need_ffmpeg():
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise SystemExit("没找到 ffmpeg / ffprobe。Windows 用 winget install Gyan.FFmpeg，macOS 用 brew install ffmpeg。")


def has_audio(video):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
         "-of", "json", str(video)],
        capture_output=True, text=True, check=True,
    ).stdout
    return bool(json.loads(out).get("streams"))


def build(args, clips):
    w, h = args.size.split("x")
    inputs, filters, concat_in = [], [], []
    for i, clip in enumerate(clips):
        inputs += ["-i", str(clip)]
        filters.append(
            f"[{i}:v]scale={w}:{h}:force_original_aspect_ratio=decrease,"
            f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1,fps={args.fps}[v{i}]"
        )
        if has_audio(clip):
            vol = "volume=0" if str(clip) in args.mute else "anull"
            filters.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,{vol}[a{i}]")
        else:
            filters.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{args.silence}[a{i}]")
        concat_in += [f"[v{i}]", f"[a{i}]"]

    filters.append("".join(concat_in) + f"concat=n={len(clips)}:v=1:a=1[vout][aout]")

    audio_label = "[aout]"
    if args.bgm:
        bgm_index = len(clips)
        inputs += ["-stream_loop", "-1", "-i", args.bgm]
        filters.append(f"[{bgm_index}:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.35[bgm]")
        filters.append("[aout][bgm]amix=inputs=2:duration=first:dropout_transition=0[aout2]")
        audio_label = "[aout2]"

    return [
        "ffmpeg", "-v", "error", "-y", *inputs,
        "-filter_complex", ";".join(filters),
        "-map", "[vout]", "-map", audio_label,
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(args.out),
    ]


def main():
    need_ffmpeg()
    p = argparse.ArgumentParser(description="拼接成片")
    p.add_argument("clips", nargs="+", help="按播放顺序列出的片段")
    p.add_argument("--out", default="final/ugc.mp4")
    p.add_argument("--mute", action="append", default=[], help="要静音的片段路径，可写多次")
    p.add_argument("--bgm", help="背景音乐文件，会压低到 35% 混进去")
    p.add_argument("--size", default="1080x1920")
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--silence", type=float, default=6.0, help="没有音轨的片段补多长的静音")
    args = p.parse_args()

    clips = [pathlib.Path(c) for c in args.clips]
    missing = [str(c) for c in clips if not c.exists()]
    if missing:
        raise SystemExit("片段不存在：" + "、".join(missing))
    args.mute = [str(pathlib.Path(m)) for m in args.mute]

    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = build(args, clips)
    subprocess.run(cmd, check=True)
    print("已保存", out, f"（{out.stat().st_size / 1048576:.1f}MiB）")


if __name__ == "__main__":
    main()
