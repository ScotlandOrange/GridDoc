"""
修复 Markdown 文件中错误的文件引用路径。

策略：
1. 递归扫描根目录下所有 .md / .MD 文件。
2. 提取每个文件内的 Markdown 链接 `[text](target)` 和图片 `![alt](target)`。
3. 对每个 target：
   - 跳过外部链接（http、https、mailto、裸锚点等）。
   - 去除 `#anchor` 和 `?query`。
   - 解析为实际路径：以 `/` 开头视为相对工程根；否则相对当前 md 文件目录。
   - 如果目标文件直接存在，或者加上候选扩展名（.md / .html / .rst）后存在 → 视为正确。
   - 否则取 basename（不管原始扩展名，因为用户保证文件名正确但扩展名可能错），
     在整个工程树中按 stem 搜索同名文件，选出最佳匹配并改写链接。
4. 改写后保留：原始链接是绝对路径（以 `/` 开头）则仍然输出绝对路径；
   否则输出相对于当前 md 文件的路径；锚点/查询串原样保留；使用正斜杠。

用法：
    python fix-md-links.py                 # 在当前目录下递归修复
    python fix-md-links.py --root <dir>    # 指定根目录
    python fix-md-links.py --dry-run       # 只报告不写回
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path
from typing import Iterable

# 匹配 Markdown 链接 / 图片：捕获 (!?)[text](target "optional title")
# - 链接 target 不允许空白；支持可选的 " title"
LINK_RE = re.compile(
    r'(?P<bang>!?)'
    r'\[(?P<text>[^\]]*)\]'
    r'\((?P<target>[^)\s]+)'
    r'(?P<title>\s+"[^"]*")?'
    r'\)'
)

EXTERNAL_RE = re.compile(r'^[a-zA-Z][a-zA-Z0-9+.\-]*:')  # http:, https:, mailto:, tel:, etc.
CANDIDATE_EXTS = ('.md', '.html', '.htm', '.rst', '.txt')


def iter_markdown_files(root: Path) -> Iterable[Path]:
    for p in root.rglob('*'):
        if p.is_file() and p.suffix.lower() == '.md':
            # 跳过构建产物
            try:
                rel = p.relative_to(root)
            except ValueError:
                rel = p
            parts = set(rel.parts)
            if '_build' in parts or 'node_modules' in parts or '.git' in parts:
                continue
            yield p


def split_fragment(target: str) -> tuple[str, str]:
    """Split off `#anchor` / `?query` suffix. Return (path, suffix)."""
    m = re.match(r'^([^#?]*)(.*)$', target)
    assert m is not None
    return m.group(1), m.group(2)


def try_resolve_existing(base_path: Path) -> Path | None:
    """如果 base_path 或加上候选扩展名后指向已存在的文件，返回该文件路径。"""
    if not base_path.parts:
        return None
    if base_path.is_file():
        return base_path
    # 若已有扩展名但文件不存在 → 再尝试替换扩展名
    if base_path.suffix:
        stem_path = base_path.with_suffix('')
        if stem_path.is_file():
            return stem_path
        for ext in CANDIDATE_EXTS:
            cand = base_path.with_suffix(ext)
            if cand.is_file():
                return cand
    else:
        for ext in CANDIDATE_EXTS:
            cand = Path(str(base_path) + ext)
            if cand.is_file():
                return cand
    return None


def resolve_target(md_file: Path, root: Path, target_path: str) -> Path:
    """把链接中的 target 路径解析成绝对路径（未必存在）。"""
    # 规范化分隔符
    t = target_path.replace('\\', '/')
    if t.startswith('/'):
        return (root / t.lstrip('/')).resolve()
    return (md_file.parent / t).resolve()


def build_file_index(root: Path) -> dict[str, list[Path]]:
    """按文件名小写（不含扩展名）建立索引，便于按 basename 查找候选。"""
    index: dict[str, list[Path]] = {}
    for p in root.rglob('*'):
        if not p.is_file():
            continue
        try:
            rel_parts = p.relative_to(root).parts
        except ValueError:
            continue
        if '_build' in rel_parts or 'node_modules' in rel_parts or '.git' in rel_parts:
            continue
        key = p.stem.lower()
        index.setdefault(key, []).append(p)
    return index


def pick_best_match(candidates: list[Path], md_file: Path, original_resolved: Path, original_ext: str) -> Path | None:
    """从同名候选里挑一个最可能正确的：优先扩展名匹配 / 同目录 / 最近。"""
    if not candidates:
        return None
    if len(candidates) == 1:
        return candidates[0]

    orig_ext = original_ext.lower()

    def score(p: Path) -> tuple[int, int, int, int]:
        # 1) 扩展名是否与原始链接一致（最强偏好）
        same_ext = 0 if p.suffix.lower() == orig_ext else 1
        # 2) 与 original_resolved 的父目录共同前缀长度（越长越好）
        orig_parts = original_resolved.parent.parts
        p_parts = p.parent.parts
        common = 0
        for a, b in zip(orig_parts, p_parts):
            if a.lower() == b.lower():
                common += 1
            else:
                break
        # 3) 若原扩展名不匹配，仍然偏好文档类扩展名
        ext_rank = CANDIDATE_EXTS.index(p.suffix.lower()) if p.suffix.lower() in CANDIDATE_EXTS else 99
        # 4) 相对路径长度越短越好
        try:
            rel_len = len(os.path.relpath(p, md_file.parent).split(os.sep))
        except ValueError:
            rel_len = 999
        return (same_ext, -common, ext_rank, rel_len)

    return sorted(candidates, key=score)[0]


def to_link_target(original_target: str, fixed_file: Path, md_file: Path, root: Path) -> str:
    """根据原始风格（绝对 / 相对）生成新的 target 字符串。"""
    was_absolute = original_target.startswith('/')
    if was_absolute:
        rel = fixed_file.resolve().relative_to(root.resolve())
        return '/' + str(rel).replace('\\', '/')
    rel = os.path.relpath(fixed_file, md_file.parent)
    return rel.replace('\\', '/')


def process_file(md_file: Path, root: Path, index: dict[str, list[Path]], dry_run: bool) -> list[tuple[str, str]]:
    text = md_file.read_text(encoding='utf-8')
    changes: list[tuple[str, str]] = []

    def repl(m: re.Match) -> str:
        bang = m.group('bang')
        label = m.group('text')
        target = m.group('target')
        title = m.group('title') or ''

        # 跳过外部 / 纯锚点
        if EXTERNAL_RE.match(target) or target.startswith('#'):
            return m.group(0)

        path_part, suffix = split_fragment(target)
        if not path_part:
            return m.group(0)

        resolved = resolve_target(md_file, root, path_part)

        # 先检查是否已经指向一个存在的文件（含扩展名猜测）
        existing = try_resolve_existing(resolved)
        if existing is not None:
            # 如果原始 target 本身就匹配一个已存在的文件（扩展名也对或无扩展名） → 认为正确
            # 仅当原始带了错误扩展名时才重写
            original_points_to_existing = (
                resolved.is_file()
                or (not resolved.suffix and existing.is_file())
            )
            if original_points_to_existing:
                return m.group(0)
            new_target = to_link_target(path_part, existing, md_file, root) + suffix
            changes.append((target, new_target))
            return f'{bang}[{label}]({new_target}{title})'

        # 否则按 basename 在索引中找候选
        stem = Path(path_part).stem  # 忽略可能错误的扩展名
        if not stem:
            return m.group(0)
        candidates = index.get(stem.lower(), [])
        best = pick_best_match(candidates, md_file, resolved, Path(path_part).suffix)
        if best is None:
            print(f'[WARN] {md_file}: 无法修复引用 "{target}"（找不到同名文件）', file=sys.stderr)
            return m.group(0)

        new_target = to_link_target(path_part, best, md_file, root) + suffix
        if new_target == target:
            return m.group(0)
        changes.append((target, new_target))
        return f'{bang}[{label}]({new_target}{title})'

    new_text = LINK_RE.sub(repl, text)
    if changes and not dry_run:
        md_file.write_text(new_text, encoding='utf-8')
    return changes


def main() -> int:
    ap = argparse.ArgumentParser(description='Fix broken markdown file references.')
    ap.add_argument('--root', default='.', help='Root directory to scan (default: current dir).')
    ap.add_argument('--dry-run', action='store_true', help='Only report, do not modify files.')
    args = ap.parse_args()

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f'Root not found: {root}', file=sys.stderr)
        return 2

    index = build_file_index(root)
    total_changes = 0
    changed_files = 0

    for md in iter_markdown_files(root):
        changes = process_file(md, root, index, args.dry_run)
        if changes:
            changed_files += 1
            total_changes += len(changes)
            print(f'{md.relative_to(root)}:')
            for old, new in changes:
                print(f'  - {old}')
                print(f'  + {new}')

    verb = 'Would fix' if args.dry_run else 'Fixed'
    print(f'\n{verb} {total_changes} reference(s) in {changed_files} file(s).')
    return 0


if __name__ == '__main__':
    sys.exit(main())
