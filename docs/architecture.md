# 架构总览

## 模块层次

```mermaid
graph TB
    subgraph Public["公开 API"]
        Engine["Engine"]
        Session["Session"]
        Config["Config"]
        Task["Task"]
        Result["Result"]
    end

    subgraph Internal["内部实现（不直接使用）"]
        Scheduler["Scheduler\n任务队列 + 优先级"]
        ThreadPool["ThreadPool\n工作线程管理"]
        MemManager["MemoryManager\n内存池 + 限额"]
        Logger["Logger\n异步日志"]
    end

    Engine --> Scheduler
    Engine --> MemManager
    Engine --> Logger
    Session --> Scheduler
    Scheduler --> ThreadPool
    ThreadPool --> MemManager
```

## 生命周期

| 对象 | 创建方式 | 销毁方式 | 线程安全 |
|------|---------|---------|---------|
| `Engine` | 直接构造 | 析构 / `shutdown()` | ✅ |
| `Session` | `Engine::createSession()` | 析构 | ✅ |
| `Task` | 直接构造 | 值语义，自动管理 | ❌（单线程构造） |
| `Result` | 由 `Session::run()` 返回 | 值语义 | ✅（只读） |

:::warning
不要在多个线程中同时向同一个 `Task` 对象写入数据。`Task` 设计为单线程构造，构造完成后传给 `Session` 才是线程安全的。
:::

## 内存模型

MyLib 使用分层内存管理：

1. **全局内存池**（Engine 级别）：固定大小的块，用于高频小对象
2. **会话级别缓冲区**：每个 Session 独立，避免跨 Session 竞争
3. **Task 数据**：零拷贝传递，大数据使用 `std::shared_ptr` 共享

```mermaid
graph LR
    subgraph EnginePool["全局内存池 (Engine)"]
        Block1["Block 1\n4KB"]
        Block2["Block 2\n4KB"]
        BlockN["Block N\n4KB"]
    end
    subgraph SessionBuf["会话缓冲区"]
        SA["Session A\n专用缓冲"]
        SB["Session B\n专用缓冲"]
    end

    EnginePool --> SA
    EnginePool --> SB
```
22222