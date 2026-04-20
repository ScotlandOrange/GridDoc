# 简介

**MyLib** 是一个高性能 C++ 运行时库，专为嵌入式和桌面应用设计，提供统一的任务调度、会话管理和资源控制接口。

:::{note} 离线文档
本文档网站完全离线运行，无需网络连接。
:::

## 核心特性

- **零开销抽象**：API 设计遵循 C++ 零成本原则，无虚函数开销
- **RAII 资源管理**：所有资源通过析构函数自动释放
- **线程安全**：Engine 和 Session 均支持多线程并发访问
- **跨平台**：支持 Windows / Linux / macOS

## 架构概览

下面是 MyLib 的整体组件关系图：

```mermaid
graph TD
    App["应用层 (Your Code)"]
    Engine["mylib::Engine\n（全局单例）"]
    Session1["Session A"]
    Session2["Session B"]
    Scheduler["内部调度器\n(Thread Pool)"]
    Resource["资源管理器\n(Memory / File)"]

    App --> Engine
    Engine --> Session1
    Engine --> Session2
    Session1 --> Scheduler
    Session2 --> Scheduler
    Scheduler --> Resource
```

## 版本要求

| 组件 | 最低版本 |
|------|---------|
| C++ 标准 | C++17 |
| CMake | 3.15 |
| GCC | 9.0 |
| Clang | 10.0 |
| MSVC | 2019 (16.x) |

## 快速示例

```cpp
#include <mylib/engine.h>
#include <mylib/session.h>

int main() {
    // 创建引擎（RAII，离开作用域自动 shutdown）
    mylib::Engine engine(
        mylib::Config{}.setThreads(4).setLogLevel(mylib::LogLevel::Info)
    );

    // 创建会话并执行任务
    auto session = engine.createSession();
    auto result  = session.run(mylib::Task{"hello"});

    if (result.ok()) {
        std::cout << result.data() << "\n";
    }
    return 0;
}
```

## 下一步

- 查看 [安装与构建](/docs/guide/installation) 了解如何集成到项目
- 查看 [快速开始](/docs/guide/getting-started) 了解完整使用流程