"""
将 Markdown 文件中 <center> 包裹图片 + 标题 的写法，
批量转换为 MyST {figure} 指令。

转换前:
    <center>
    
    ![alt](path/to/image.png)
    
    </center>
    
    <center>图1 标题文字</center>

转换后:
    ```{figure} path/to/image.png
    :align: center
    
    图1 标题文字
    ```

也处理没有后续标题的情况:
    <center>
    
    ![alt](path/to/image.png)
    
    </center>

转换为:
    ```{figure} path/to/image.png
    :align: center
    ```

用法:
    python scripts/convert_center_images.py                # 预览（dry-run）
    python scripts/convert_center_images.py --apply        # 实际写入
    python scripts/convert_center_images.py --root <dir>   # 指定根目录
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

# 匹配: <center> ... ![alt](path) ... </center>  可选跟  <center>标题</center>
# 允许 <center> 和图片之间有空行、空白行
PATTERN = re.compile(
    r'<center>\s*\n'              # <center> 开始
    r'(?:\s*\n)*'                 # 可选空行
    r'!\[([^\]]*)\]'              # ![alt]
    r'\(([^)]+)\)'                # (path)
    r'\s*\n'                      # 行尾
    r'(?:\s*\n)*'                 # 可选空行
    r'</center>'                  # </center>
    r'('                          # 可选的标题块 (group 3)
    r'\s*\n'                      #   换行
    r'(?:\s*\n)*'                 #   可选空行
    r'<center>([^<]+)</center>'   #   <center>标题</center> (group 4)
    r')?',
    re.MULTILINE
)


def convert_match(m: re.Match) -> str:
    alt = m.group(1).strip()
    path = m.group(2).strip()
    caption = (m.group(4) or '').strip()

    lines = ['```{figure} ' + path, ':align: center']
    if alt:
        lines.append(f':alt: {alt}')
    if caption:
        lines.append('')
        lines.append(caption)
    lines.append('```')
    return '\n'.join(lines)


def process_file(filepath: Path, apply: bool) -> int:
    text = filepath.read_text(encoding='utf-8')
    new_text, count = PATTERN.subn(convert_match, text)
    if count == 0:
        return 0

    rel = filepath
    print(f'  {rel}  ({count} 处替换)')

    if apply:
        filepath.write_text(new_text, encoding='utf-8')

    return count


def main():
    parser = argparse.ArgumentParser(description='将 <center>图片</center> 转为 {figure} 指令')
    parser.add_argument('--root', type=Path, default=Path('.'),
                        help='扫描根目录 (默认: 当前目录)')
    parser.add_argument('--apply', action='store_true',
                        help='实际写入文件 (默认只预览)')
    args = parser.parse_args()

    root = args.root.resolve()
    total_files = 0
    total_replacements = 0

    for md in sorted(root.rglob('*.md')):
        # 跳过构建产物
        rel_parts = set(md.relative_to(root).parts)
        if rel_parts & {'_build', 'node_modules', '.git', 'dist'}:
            continue
        count = process_file(md, args.apply)
        if count > 0:
            total_files += 1
            total_replacements += count

    mode = '已写入' if args.apply else '预览 (加 --apply 执行写入)'
    print(f'\n共 {total_files} 个文件, {total_replacements} 处替换  [{mode}]')


if __name__ == '__main__':
    main()
