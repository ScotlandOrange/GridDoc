"""Self-test for fix-md-links.py in a temporary directory."""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).parent / 'fix-md-links.py'


def write(p: Path, content: str):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding='utf-8')


def run(root: Path, *extra):
    return subprocess.run(
        [sys.executable, str(SCRIPT), '--root', str(root), *extra],
        capture_output=True, text=True, check=False,
    )


def check(cond, msg):
    if not cond:
        print(f'FAIL: {msg}')
        sys.exit(1)
    print(f'PASS: {msg}')


def main():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        # Layout:
        #   index.md
        #   docs/guide/installation.md
        #   docs/guide/getting-started.md
        #   docs/advanced/architecture.md
        #   images/logo.png
        write(root / 'docs/guide/installation.md', '# Install\n')
        write(root / 'docs/guide/getting-started.md', '# Start\n')
        write(root / 'docs/advanced/architecture.md', '# Arch\n')
        write(root / 'images/logo.png', '')

        # index.md with a mix of correct and broken references
        index_md = root / 'index.md'
        write(index_md, (
            '# Home\n\n'
            # correct (no extension, sphinx-style) — should stay
            '- [Install OK](/docs/guide/installation)\n'
            # wrong extension .html → should become .md
            '- [Install wrong ext](/docs/guide/installation.html)\n'
            # wrong path + wrong extension, filename correct
            '- [Bad path](/wrongdir/getting-started.htm)\n'
            # relative broken (wrong dir)
            '- [Rel bad](docs/wrong/architecture.html)\n'
            # image with wrong path, correct filename
            '- ![logo](images/wrong/logo.png)\n'
            # external — untouched
            '- [External](https://example.com/foo.md)\n'
            # anchor-only — untouched
            '- [Anchor](#section)\n'
            # with anchor on broken link
            '- [With anchor](/docs/guide/installation.html#setup)\n'
            # missing file (no candidate) — warn, untouched
            '- [Missing](/does/not/exist.md)\n'
        ))

        r = run(root)
        print('STDOUT:\n' + r.stdout)
        print('STDERR:\n' + r.stderr)
        check(r.returncode == 0, 'exit code 0')

        new = index_md.read_text(encoding='utf-8')
        print('--- new index.md ---')
        print(new)

        check('(/docs/guide/installation)' in new, 'correct link preserved')
        check('(/docs/guide/installation.md)' in new, 'wrong extension fixed to .md')
        check('(/docs/guide/getting-started.md)' in new, 'wrong path+ext fixed (absolute)')
        check('(docs/advanced/architecture.md)' in new, 'relative broken link fixed')
        check('(images/logo.png)' in new, 'image wrong path fixed')
        check('(https://example.com/foo.md)' in new, 'external untouched')
        check('(#section)' in new, 'anchor-only untouched')
        check('(/docs/guide/installation.md#setup)' in new, 'anchor preserved on fixed link')
        check('(/does/not/exist.md)' in new, 'missing file left untouched')
        check('无法修复引用 "/does/not/exist.md"' in r.stderr, 'warning emitted for missing target')

        # Dry run should not modify
        write(index_md, '- [Bad](/docs/guide/installation.html)\n')
        r2 = run(root, '--dry-run')
        check(r2.returncode == 0, 'dry-run exit 0')
        check(index_md.read_text(encoding='utf-8') == '- [Bad](/docs/guide/installation.html)\n',
              'dry-run does not write')

        print('\nAll tests passed.')


if __name__ == '__main__':
    main()
