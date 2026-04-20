# 扩展开发

MyLib 提供钩子接口，允许用户扩展调度行为和日志输出。

## 自定义日志接收器

```cpp
#include <mylib/logger.h>

class MyLogger : public mylib::ILogSink {
public:
    void write(mylib::LogLevel level,
               std::string_view msg,
               std::string_view file,
               int line) override
    {
        // 接入你的日志系统
        spdlog::log(toSpdLevel(level), "[{}:{}] {}", file, line, msg);
    }
private:
    spdlog::level::level_enum toSpdLevel(mylib::LogLevel l) { /* ... */ }
};

// 注册（Engine 构造前调用）
mylib::Logger::setSink(std::make_shared<MyLogger>());
```

## 自定义任务调度钩子

```cpp
class PriorityHook : public mylib::ISchedulerHook {
public:
    int priority(const mylib::Task& t) override {
        // 根据任务属性返回优先级（越大越优先）
        return t.hasTag("urgent") ? 100 : 0;
    }
};

mylib::Config cfg;
cfg.setSchedulerHook(std::make_shared<PriorityHook>());
mylib::Engine engine(cfg);
```

:::{warning}
扩展接口在 minor 版本中可能变更，升级前请查阅更新日志。
:::