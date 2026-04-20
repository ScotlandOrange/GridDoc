import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "convert_html_tags.py"

SAMPLE = """# Test

行一<br>行二<br/>行三<br />行四

<img src="../images/a.png" alt="图A"/>

5，点击确定，几何导入成功，如下图所示
<center>
<img src="../images/solidassem-1.png"/>
</center>
<center>图1 导入几何</center>

<img src='../images/c.png' alt="单引号" title="标题文本">

inline <img src="x.png" alt="x"> 后续文字

行内代码 `<br>` 与 `<img src="y">` 不应替换

```
<br>
<img src="z.png">
```
"""

EXPECTED = """# Test

行一

行二

行三

行四

![图A](../images/a.png)

5，点击确定，几何导入成功，如下图所示

<center>

![](../images/solidassem-1.png)

</center>

<center>图1 导入几何</center>

![单引号](../images/c.png "标题文本")

inline ![x](x.png) 后续文字

行内代码 `<br>` 与 `<img src="y">` 不应替换

```
<br>
<img src="z.png">
```
"""


def main() -> int:
    tmp = Path(tempfile.mkdtemp(prefix="html_tags_test_"))
    try:
        f = tmp / "sample.md"
        f.write_text(SAMPLE, encoding="utf-8")

        # dry-run 不应改文件
        r = subprocess.run(
            [sys.executable, str(SCRIPT), str(tmp), "--dry-run"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        print("=== DRY RUN ===\n" + r.stdout)
        if r.returncode != 0:
            print("STDERR:", r.stderr); return 1
        if f.read_text(encoding="utf-8") != SAMPLE:
            print("[FAIL] dry-run 修改了文件"); return 1
        print("[OK] dry-run 未修改文件")

        # 实跑
        r = subprocess.run(
            [sys.executable, str(SCRIPT), str(tmp)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        print("=== WRITE ===\n" + r.stdout)
        if r.returncode != 0:
            print("STDERR:", r.stderr); return 1

        actual = f.read_text(encoding="utf-8")
        if actual != EXPECTED:
            print("[FAIL] 输出与预期不一致")
            print("--- ACTUAL ---"); print(repr(actual))
            print("--- EXPECTED ---"); print(repr(EXPECTED))
            return 2
        print("[OK] 输出匹配预期")

        # 幂等性
        r = subprocess.run(
            [sys.executable, str(SCRIPT), str(tmp)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        if "变更文件数: 0" not in r.stdout:
            print("[FAIL] 第二次运行应无变更\n" + r.stdout); return 3
        print("[OK] 幂等性验证通过")
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
