# 测试组件

本章介绍 ZFGrid 的内置测试工具与组件。

## 测试框架集成

ZFGrid 提供开箱即用的测试支持，通过 CMake 选项启用：

```cmake
set(ZFGRID_BUILD_TESTS ON)
```

## TestEngine

`TestEngine` 是一个轻量封装，方便单元测试中快速创建和销毁引擎：

```cpp
#include <zfgrid/testing.h>

TEST(MyTest, BasicExecution) {
    zfgrid::TestEngine engine;  // 使用默认测试配置
    auto session = engine.createSession();

    auto result = session.execute(zfgrid::Task([] {
        return 42;
    }));

    EXPECT_TRUE(result.ok());
    EXPECT_EQ(result.value<int>(), 42);
}
```

## MockScheduler

用于测试自定义调度逻辑：

```cpp
zfgrid::MockScheduler scheduler;
scheduler.setPolicy([](const zfgrid::Task& t) {
    return t.priority() > 5 ? zfgrid::Schedule::Immediate
                             : zfgrid::Schedule::Queued;
});

zfgrid::Config cfg;
cfg.scheduler = &scheduler;
zfgrid::TestEngine engine(cfg);
```

## 性能基准

通过 `ZFGRID_BUILD_BENCHMARKS` 启用内置基准测试：

```cmake
set(ZFGRID_BUILD_BENCHMARKS ON)
```

运行基准：

```bash
./build/benchmarks/zfgrid_bench --benchmark_repetitions=5
```
