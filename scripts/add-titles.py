import os
import re
import sys

def has_title(content):
    for line in content.splitlines():
        stripped = line.strip()
        if stripped.startswith("# ") or (stripped.startswith("#") and len(stripped) > 1 and stripped[1] != "#"):
            return True
    return False

def add_title(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    if has_title(content):
        return False

    name = os.path.splitext(os.path.basename(filepath))[0]
    title = f"# {name}\n\n"
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(title + content)
    return True

def main():
    root = os.path.dirname(os.path.abspath(__file__))
    for dirpath, _, filenames in os.walk(root):
        for fn in filenames:
            if fn.lower().endswith(".md"):
                fp = os.path.join(dirpath, fn)
                if add_title(fp):
                    print(f"Added title: {fp}")
                else:
                    print(f"Already has title: {fp}")

if __name__ == "__main__":
    main()
