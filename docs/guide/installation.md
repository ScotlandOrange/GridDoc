# 安装与构建

## 通过 CMake FetchContent 集成（推荐）

在你的 `CMakeLists.txt` 中添加：

```cmake
include(FetchContent)

FetchContent_Declare(
    mylib
    GIT_REPOSITORY https://github.com/example/mylib.git
    GIT_TAG        v1.2.0
)

FetchContent_MakeAvailable(mylib)

target_link_libraries(your_target PRIVATE mylib::mylib)
```

:::{tip}
内网环境下，将仓库克隆到本地后使用 `SOURCE_DIR` 替代 `GIT_REPOSITORY`：

```cmake
FetchContent_Declare(mylib SOURCE_DIR /path/to/mylib)
```
:::

## 手动构建

```bash
git clone https://github.com/example/mylib.git
cd mylib
cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel
cmake --install build --prefix /usr/local
```

## CMake 选项

| 选项 | 默认 | 说明 |
|------|------|------|
| `MYLIB_BUILD_TESTS` | `OFF` | 构建单元测试 |
| `MYLIB_BUILD_EXAMPLES` | `OFF` | 构建示例程序 |
| `MYLIB_ENABLE_ASAN` | `OFF` | 启用 AddressSanitizer |
| `MYLIB_THREAD_COUNT` | `0` | 默认线程数（0=自动） |

## 验证安装

```cpp
#include <mylib/engine.h>
#include <iostream>

int main() {
    std::cout << "MyLib version: " << mylib::Engine::version() << "\n";
    return 0;
}
```

编译并运行后应输出：

```
MyLib version: 1.2.0
```

:::{warning}
MSVC 用户需确保以 `/std:c++17` 或更高标准编译，否则会出现编译错误。
:::