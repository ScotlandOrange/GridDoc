# API 参考

本章列出 ZFGrid 公开 API 的核心类型与函数。

## Engine

| 方法 | 说明 |
|------|------|
| `Engine(const Config&)` | 根据配置创建引擎实例 |
| `createSession()` | 创建新的 Session |
| `shutdown()` | 优雅关闭引擎，等待所有任务完成 |
| `isRunning()` | 返回引擎是否处于运行状态 |

## Session

| 方法 | 说明 |
|------|------|
| `execute(Task)` | 同步执行任务，返回 `Result` |
| `runAsync(Task)` | 异步执行任务，返回 `std::future<Result>` |
| `cancel()` | 取消当前 Session 中的所有未完成任务 |

## Task

| 方法 | 说明 |
|------|------|
| `Task(callable)` | 从可调用对象构造任务 |
| `setData(const void*, size_t)` | 设置任务附加数据（>4KB 时零拷贝） |
| `setPriority(int)` | 设置任务优先级 |

## Result

| 方法 | 说明 |
|------|------|
| `ok()` | 任务是否成功 |
| `errorCode()` | 错误码 |
| `errorMessage()` | 错误描述字符串 |
| `value<T>()` | 获取任务返回值 |

## Config

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `thread_count` | `int` | `4` | 工作线程数 |
| `max_sessions` | `int` | `64` | 最大并发 Session 数 |
| `enable_logging` | `bool` | `true` | 是否启用日志 |
| `pool_size_mb` | `int` | `32` | 内存池大小 (MB) |

## 异常类型

```cpp
namespace zfgrid {
    struct InitError    : std::runtime_error { int errorCode(); };
    struct ResourceError: std::runtime_error { int errorCode(); };
    struct TimeoutError : std::runtime_error { int errorCode(); };
    struct TaskError    : std::runtime_error { int errorCode(); };
}
```
