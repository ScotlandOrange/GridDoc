# 性能调优

## 基准数据

以下测试基于 8 核 Intel i7-12700、16GB RAM、Linux 5.15、GCC 12、`-O2` 编译：

| 场景 | QPS | 延迟(p99) |
|------|-----|----------|
| 单 Session，单线程 | 120,000 | 0.8ms |
| 单 Session，8线程并发 | 680,000 | 1.2ms |
| 8 Session，各自单线程 | 950,000 | 0.9ms |

## 推荐配置

```cpp
mylib::Config cfg;
cfg.setThreads(std::thread::hardware_concurrency())  // 匹配 CPU 核数
   .setMaxMemoryMB(0)      // 不限制（高吞吐场景）
   .setLogLevel(mylib::LogLevel::Off);  // 关闭日志（生产环境）
```

## 常见性能陷阱

:::{danger} 频繁创建销毁 Engine
`Engine` 初始化成本高（线程池启动），应作为全局单例使用，进程生命周期内只创建一次。
:::

:::{warning} Session 重用
每次请求创建新 Session 会产生分配开销，建议使用 Session 池或 `thread_local` Session。
:::

```cpp
// 推荐：thread_local Session 复用
mylib::Engine g_engine;

void handleRequest(const Request& req) {
    thread_local auto session = g_engine.createSession();
    auto result = session.run(buildTask(req));
    // ...
}
```