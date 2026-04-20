"""
递归扫描 .md 文件，做两类替换：

1. <img src="..." alt="..." [title="..."]/>  →  ![alt](src)
   （即使外层包着 <center> 等容器，<img> 本身也会被替换）
2. <br> / <br/> / <br />                       →  空行（段落分隔）

其它 HTML 标签（<center> 等）保留原样。
跳过围栏代码块 (``` 与 ~~~) 和行内代码 (`...`)。

用法：
  python scripts/convert_html_tags.py [root_dir] [--dry-run]
默认 root = docs/
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


IMG_RE = re.compile(r'<img\b([^>]*?)/?>', re.IGNORECASE)
BR_RE = re.compile(r'<br\s*/?\s*>', re.IGNORECASE)
ATTR_RE = re.compile(r'''(\w[\w:-]*)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'>`]+))''')
FENCE_RE = re.compile(r'^(\s*)(```+|~~~+)(.*)$')
INLINE_CODE_RE = re.compile(r'(`+)(?:(?!\1).)+\1')

# 块级 HTML 标签：单独占一行的 <tag> 或 </tag>，前后需要空行才能让 MyST 解析内部的 markdown
BLOCK_TAGS = ("center", "div", "section", "article", "aside", "header", "footer")
BLOCK_TAG_LINE_RE = re.compile(
    rf'^([ \t]*)(</?(?:{"|".join(BLOCK_TAGS)})\b[^>]*>)[ \t]*$',
    re.IGNORECASE,
)


def parse_attrs(attr_str: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for m in ATTR_RE.finditer(attr_str):
        name = m.group(1).lower()
        val = m.group(2) if m.group(2) is not None else (
            m.group(3) if m.group(3) is not None else m.group(4) or ""
        )
        out[name] = val
    return out


def conv_img(text: str) -> tuple[str, int]:
    n = 0

    def _r(m: re.Match) -> str:
        nonlocal n
        a = parse_attrs(m.group(1))
        src = a.get("src", "")
        if not src:
            return m.group(0)
        alt = a.get("alt", "")
        title = a.get("title", "")
        n += 1
        if title:
            return f'![{alt}]({src} "{title}")'
        return f'![{alt}]({src})'

    return IMG_RE.sub(_r, text), n


def conv_br(text: str) -> tuple[str, int]:
    return BR_RE.subn("\n\n", text)


def conv_block_tag_blanks(text: str) -> tuple[str, int]:
    """
    确保独占一行的块级 HTML 标签（如 <center>、</center>）前后各有空行，
    以便 MyST 把标签之间的内容当作 markdown 解析。
    """
    lines = text.splitlines(keepends=True)
    out: list[str] = []
    n = 0
    for i, line in enumerate(lines):
        m = BLOCK_TAG_LINE_RE.match(line.rstrip("\n").rstrip("\r"))
        if not m:
            out.append(line)
            continue
        # 前一行（已写入 out 的最后一行）若非空，则插入空行
        if out:
            prev = out[-1]
            if prev.strip() != "":
                out.append("\n")
                n += 1
        out.append(line if line.endswith("\n") else line + "\n")
        # 下一行若非空，则插入空行
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        if nxt.strip() != "":
            out.append("\n")
            n += 1
    return "".join(out), n


CONVERTERS = [
    ("img", conv_img),
    ("br", conv_br),
    ("blocktag", conv_block_tag_blanks),
]


def split_segments(text: str) -> list[tuple[str, str]]:
    """切分为 [('md'|'code', chunk), ...]，code 段保留原样。"""
    segs: list[tuple[str, str]] = []
    buf: list[str] = []
    in_fence = False
    fence_char = ""
    for line in text.splitlines(keepends=True):
        if not in_fence:
            m = FENCE_RE.match(line)
            if m:
                if buf:
                    segs.append(("md", "".join(buf)))
                    buf = []
                in_fence = True
                fence_char = m.group(2)[0]
                buf.append(line)
                continue
            buf.append(line)
        else:
            buf.append(line)
            stripped = line.strip()
            if stripped and set(stripped) == {fence_char} and len(stripped) >= 3:
                segs.append(("code", "".join(buf)))
                buf = []
                in_fence = False
    if buf:
        segs.append(("code" if in_fence else "md", "".join(buf)))
    return segs


def transform_md_chunk(chunk: str) -> tuple[str, dict[str, int]]:
    holders: list[str] = []

    def _hide(m: re.Match) -> str:
        holders.append(m.group(0))
        return f"\x00CODE{len(holders) - 1}\x00"

    masked = INLINE_CODE_RE.sub(_hide, chunk)
    counts: dict[str, int] = {}
    for name, fn in CONVERTERS:
        masked, n = fn(masked)
        counts[name] = n
    for i, c in enumerate(holders):
        masked = masked.replace(f"\x00CODE{i}\x00", c)
    return masked, counts


def process_text(text: str) -> tuple[str, dict[str, int]]:
    out: list[str] = []
    total = {name: 0 for name, _ in CONVERTERS}
    for kind, chunk in split_segments(text):
        if kind == "code":
            out.append(chunk)
            continue
        new, counts = transform_md_chunk(chunk)
        out.append(new)
        for k, v in counts.items():
            total[k] += v
    return "".join(out), total


def process_file(path: Path, dry_run: bool) -> dict[str, int] | None:
    original = path.read_text(encoding="utf-8")
    new, counts = process_text(original)
    if new == original:
        return None
    if not dry_run:
        path.write_text(new, encoding="utf-8")
    return counts


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Convert <img> and <br> HTML tags in .md files to Markdown."
    )
    parser.add_argument("root", nargs="?", default="docs", help="扫描根目录 (默认 docs)")
    parser.add_argument("--dry-run", action="store_true", help="只显示将要变更，不写文件")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.exists():
        print(f"[ERR] 路径不存在: {root}", file=sys.stderr)
        return 1

    files = sorted(root.rglob("*.md"))
    print(f"扫描 {len(files)} 个 .md 文件，根目录: {root}")
    print(f"模式: {'DRY-RUN' if args.dry_run else 'WRITE'}")
    print("-" * 60)

    changed = 0
    total = {name: 0 for name, _ in CONVERTERS}
    for f in files:
        counts = process_file(f, args.dry_run)
        if counts is None:
            continue
        changed += 1
        for k, v in counts.items():
            total[k] += v
        summary = ", ".join(f"{k}={v}" for k, v in counts.items() if v)
        print(f"  [{'D' if args.dry_run else 'W'}] {f.relative_to(root)}  ({summary})")

    print("-" * 60)
    print(f"变更文件数: {changed}，总替换: {', '.join(f'{k}={v}' for k, v in total.items())}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
