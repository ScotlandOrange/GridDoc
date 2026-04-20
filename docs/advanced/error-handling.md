# 错误处理

## 异常层次

```
std::exception
└── mylib::Error
    ├── mylib::InitError      — Engine 初始化失败
    ├── mylib::ResourceError  — 资源不足（内存超限等）
    ├── mylib::TimeoutError   — 任务执行超时
    └── mylib::TaskError      — 任务本身执行失败
```

## 错误码

每个异常对象都携带 `errorCode()` 和 `errorMessage()`：

```cpp
try {
    auto result = session.run(task);
} catch (const mylib::TimeoutError& e) {
    std::cerr << "超时: " << e.errorMessage()
              << " (code=" << e.errorCode() << ")\n";
} catch (const mylib::TaskError& e) {
    std::cerr << "任务失败: " << e.errorMessage() << "\n";
} catch (const mylib::Error& e) {
    std::cerr << "未知MyLib错误: " << e.what() << "\n";
}
```

## Result 错误（非异常路径）

轻量级错误也可通过 `Result` 对象返回，避免异常开销：

```cpp
auto result = session.run(task);
if (!result.ok()) {
    // 非抛出式错误处理
    switch (result.errorCode()) {
        case mylib::ErrCode::Timeout:   /* ... */ break;
        case mylib::ErrCode::Cancelled: /* ... */ break;
        default: /* ... */ break;
    }
}
```

:::{tip}
高性能路径推荐使用 `Result` 错误路径，异常只用于真正意外的错误。
:::