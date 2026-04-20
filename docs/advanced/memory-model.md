# 内存模型

## 内存分配策略

MyLib 内部使用三级内存策略，优先使用内存池，减少系统调用。

```mermaid
flowchart TD
    Req["分配请求"]
    Pool{"池中有\n空闲块?"}
    SmallBuf["从线程本地\n小对象池分配"]
    GlobalPool["从全局内存池\n分配"]
    SysAlloc["系统 malloc\n（添加到池中）"]
    Limit{"超出\nsetMaxMemoryMB?"}
    Error["抛出 ResourceError"]

    Req --> Pool
    Pool -->|"是"| SmallBuf
    Pool -->|"否"| Limit
    Limit -->|"是"| Error
    Limit -->|"否"| GlobalPool
    GlobalPool --> SysAlloc
```

## 内存归还

所有 Session 析构时，其占用的缓冲区归还到全局内存池（不立即释放给 OS），供后续 Session 复用。这显著减少了频繁创建/销毁 Session 场景下的内存碎片。

:::{note}
如需立即释放内存给操作系统，可调用 `engine.trimMemory()`（v1.3.0 计划引入）。
:::

## 零拷贝 Task 数据

当 Task 输入数据大于 4KB 时，MyLib 自动切换为 `shared_ptr` 共享语义，避免复制：

```cpp
// 大数据：自动零拷贝
auto bigData = std::make_shared<std::vector<uint8_t>>(1024 * 1024);
mylib::Task task;
task.setInputBuffer(bigData);  // 仅复制 shared_ptr，不复制数据
```