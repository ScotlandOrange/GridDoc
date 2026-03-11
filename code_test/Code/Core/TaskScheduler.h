#pragma once
#include <functional>
#include <string>
#include <vector>
#include <chrono>

/**
 * @file TaskScheduler.h
 * @brief 任务调度器模块
 */

namespace ZFGrid {

/**
 * @brief 任务优先级枚举
 */
enum class TaskPriority {
    Low    = 0,  ///< 低优先级，后台任务
    Normal = 1,  ///< 普通优先级（默认）
    High   = 2,  ///< 高优先级，优先执行
    RealTime = 3 ///< 实时优先级，立即执行
};

/**
 * @brief 任务状态枚举
 */
enum class TaskStatus {
    Pending,   ///< 等待调度
    Running,   ///< 正在执行
    Completed, ///< 已完成
    Cancelled, ///< 已取消
    Failed     ///< 执行失败
};

/**
 * @brief 任务描述结构体
 */
struct TaskDescriptor {
    std::string name;               ///< 任务名称
    TaskPriority priority;          ///< 任务优先级
    std::chrono::milliseconds timeout; ///< 超时时间，0 表示不超时
};

/**
 * @class TaskScheduler
 * @brief 高性能任务调度器
 *
 * 提供基于优先级队列的异步任务调度，支持任务取消、超时控制和状态回调。
 *
 * @code
 * auto& scheduler = TaskScheduler::getInstance();
 * scheduler.init(4); // 4 个工作线程
 * scheduler.submit([]{ doWork(); }, { "my_task", TaskPriority::Normal });
 * @endcode
 */
class TaskScheduler {
public:
    /**
     * @brief 获取单例实例
     * @return TaskScheduler 的唯一实例引用
     */
    static TaskScheduler& getInstance();

    /**
     * @brief 初始化调度器
     * @param threadCount 工作线程数量，默认使用硬件并发数
     */
    void init(int threadCount = 0);

    /**
     * @brief 提交任务
     * @param func 要执行的函数对象
     * @param desc 任务描述（可选）
     * @return 任务 ID，用于后续查询或取消
     */
    uint64_t submit(std::function<void()> func,
                    TaskDescriptor desc = {"", TaskPriority::Normal, {}});

    /**
     * @brief 取消任务
     * @param taskId 任务 ID
     * @return 取消成功返回 true，任务已开始执行则返回 false
     */
    bool cancel(uint64_t taskId);

    /**
     * @brief 查询任务状态
     * @param taskId 任务 ID
     * @return 当前任务状态
     */
    TaskStatus status(uint64_t taskId) const;

    /**
     * @brief 等待所有任务完成
     * @param timeout 最大等待时间，0 表示无限等待
     */
    void waitAll(std::chrono::milliseconds timeout = {});

    /**
     * @brief 获取待执行任务数量
     */
    size_t pendingCount() const;

    /**
     * @brief 关闭调度器，等待所有任务完成后退出
     */
    void shutdown();

private:
    TaskScheduler() = default;
    ~TaskScheduler();
    TaskScheduler(const TaskScheduler&) = delete;
    TaskScheduler& operator=(const TaskScheduler&) = delete;
};

} // namespace ZFGrid
