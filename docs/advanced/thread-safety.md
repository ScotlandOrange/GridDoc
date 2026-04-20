# 线程安全

## 保证

| 类 | 并发读 | 并发写 | 跨线程使用 |
|-----|--------|--------|----------|
| `Engine` | ✅ | ✅ | ✅ |
| `Session` | ✅ | ✅ | ✅ |
| `Config` | ✅ | ❌ | 构造后只读安全 |
| `Task` | ✅ | ❌ | 提交后只读安全 |
| `Result` | ✅ | — | ✅（不可变） |

## 典型多线程模式

### 多线程共享一个 Session

```cpp
mylib::Engine engine;
auto session = engine.createSession();

// 多线程并发提交任务是安全的
std::vector<std::thread> threads;
for (int i = 0; i < 8; ++i) {
    threads.emplace_back([&, i] {
        auto result = session.run(makeTask(i));
        // 处理 result...
    });
}
for (auto& t : threads) t.join();
```

### 每线程独立 Session（推荐，减少竞争）

```cpp
mylib::Engine engine;

std::vector<std::thread> threads;
for (int i = 0; i < 8; ++i) {
    threads.emplace_back([&, i] {
        auto session = engine.createSession();  // 每线程独立会话
        auto result = session.run(makeTask(i));
    });
}
```

:::{tip}
每线程独立 Session 能避免内部互斥锁竞争，在高并发场景下性能更优。
:::

## 注意事项

:::{warning}
不要在多个线程中同时构造或修改同一个 `Config` / `Task` 对象。这两个类不提供写并发保护。
:::