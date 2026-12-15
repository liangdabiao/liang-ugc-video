"""校验文档里的图片/链接引用都指向真实文件。只用 Python 标准库。

用法：
  python scripts/check_links.py            # 检查 skill 根目录下的所有 md
  python scripts/check_links.py README.md  # 只检查指定文件
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

IMG_RE = re.compile(r'!\[[^\]]*\]\(([^)\s]+)')
LINK_RE = re.compile(r'(?<!!)\[[^\]]*\]\(([^)\s]+)')
HTML_IMG_RE = re.compile(r'<img[^>]+src="([^"]+)"', re.I)


def check(path):
    text = path.read_text(encoding="utf-8")
    refs = set()
    refs |= set(IMG_RE.findall(text))
    refs |= set(LINK_RE.findall(text))
    refs |= set(HTML_IMG_RE.findall(text))

    bad = []
    for ref in sorted(refs):
        if ref.startswith(("http://", "https://", "#", "mailto:")):
            continue
        target = (path.parent / ref.split("#")[0]).resolve()
        if not target.exists():
            bad.append(ref)
    return refs, bad


def main():
    if len(sys.argv) > 1:
        files = [pathlib.Path(a) if pathlib.Path(a).is_absolute() else ROOT / a for a in sys.argv[1:]]
    else:
        files = sorted(ROOT.rglob("*.md"))

    total_bad = 0
    for f in files:
        if not f.exists():
            print(f"缺失文件：{f}")
            total_bad += 1
            continue
        refs, bad = check(f)
        rel = f.relative_to(ROOT)
        if bad:
            print(f"✗ {rel}")
            for b in bad:
                print(f"    引用不存在：{b}")
            total_bad += len(bad)
        else:
            print(f"✓ {rel}（{len(refs)} 个引用全部有效）")
    if total_bad:
        print(f"\n共 {total_bad} 个失效引用")
        sys.exit(1)
    print("\n全部引用有效")


if __name__ == "__main__":
    main()
