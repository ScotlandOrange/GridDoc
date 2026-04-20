# 第一个程序

本节通过一个完整示例带你了解 MyLib 的基本使用流程。

## 完整示例

```cpp
#include <mylib/engine.h>
#include <mylib/session.h>
#include <mylib/task.h>
#include <iostream>

int main() {
    // 1. 配置并启动引擎
    mylib::Engine engine(
        mylib::Config{}
            .setThreads(2)
            .setLogLevel(mylib::LogLevel::Warn)
            .setMaxMemoryMB(512)
    );

    // 2. 创建会话
    auto session = engine.createSession();

    // 3. 构造任务
    mylib::Task task;
    task.setInput("Hello, MyLib!");
    task.setTimeout(std::chrono::seconds(5));

    // 4. 同步执行
    auto result = session.run(task);

    // 5. 处理结果
    if (result.ok()) {
        std::cout << "输出: " << result.data() << "\n";
    } else {
        std::cerr << "错误: " << result.errorMessage() << "\n";
        return 1;
    }

    // 6. engine 析构时自动 shutdown，无需手动清理
    return 0;
}
```

## 执行流程

```mermaid
sequenceDiagram
    participant App as 你的代码
    participant Engine as Engine
    participant Pool as 线程池
    participant Session as Session

    App->>Engine: 构造 Engine(config)
    Engine->>Pool: 初始化 N 个工作线程
    App->>Engine: createSession()
    Engine-->>App: Session 对象
    App->>Session: run(task)
    Session->>Pool: 提交任务
    Pool-->>Session: 执行完成
    Session-->>App: Result
    App->>Engine: (析构) shutdown()
    Engine->>Pool: 等待线程退出
```

## 异步执行

如果不希望阻塞主线程：

```cpp
// 异步提交
auto fut = session.runAsync(task);

// 主线程可以做其他事
doOtherWork();

// 等待并获取结果
auto result = fut.get();
```

:::{note}
`runAsync` 返回标准的 `std::future<Result>`，可以与 `std::when_all` 等工具配合使用。
:::