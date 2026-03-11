#pragma once
#include <string>
#include <vector>
#include <functional>
#include <memory>

/**
 * @file EventBus.h
 * @brief 事件总线模块
 */

namespace ZFGrid {

/**
 * @brief 事件基类
 *
 * 所有自定义事件需继承此类。
 */
struct Event {
    virtual ~Event() = default;

    /**
     * @brief 获取事件类型名称
     */
    virtual const char* type() const = 0;

    int64_t timestamp = 0; ///< 事件时间戳（Unix 毫秒）
    bool    consumed  = false; ///< 是否已被消费（设为 true 可阻止后续处理器接收）
};

/**
 * @brief 事件处理器句柄，用于取消订阅
 */
using SubscriberHandle = uint64_t;

/**
 * @class EventBus
 * @brief 同步/异步事件总线
 *
 * 发布-订阅模式实现，支持同步分发和异步队列分发两种模式。
 * 线程安全。
 *
 * @code
 * struct UserLoginEvent : Event {
 *     const char* type() const override { return "UserLogin"; }
 *     std::string userId;
 * };
 *
 * auto& bus = EventBus::getInstance();
 * auto handle = bus.subscribe<UserLoginEvent>([](const UserLoginEvent& e) {
 *     log("User logged in: " + e.userId);
 * });
 *
 * bus.publish(UserLoginEvent{ .userId = "alice" });
 * bus.unsubscribe(handle);
 * @endcode
 */
class EventBus {
public:
    /**
     * @brief 获取全局事件总线单例
     */
    static EventBus& getInstance();

    /**
     * @brief 订阅事件
     * @tparam T       事件类型（需继承 Event）
     * @param handler  事件处理函数
     * @param priority 处理优先级，数值越大越先执行，默认 0
     * @return 订阅句柄，用于取消订阅
     */
    template<typename T>
    SubscriberHandle subscribe(std::function<void(const T&)> handler,
                               int priority = 0);

    /**
     * @brief 取消订阅
     * @param handle 由 subscribe() 返回的句柄
     */
    void unsubscribe(SubscriberHandle handle);

    /**
     * @brief 同步发布事件（阻塞直到所有处理器执行完毕）
     * @tparam T 事件类型
     * @param event 事件对象（右值引用）
     */
    template<typename T>
    void publish(T&& event);

    /**
     * @brief 异步发布事件（加入队列，由后台线程分发）
     * @tparam T 事件类型
     * @param event 事件对象
     */
    template<typename T>
    void publishAsync(T event);

    /**
     * @brief 清除指定事件类型的所有订阅者
     * @tparam T 事件类型
     */
    template<typename T>
    void clearSubscribers();

    /**
     * @brief 获取指定事件类型的订阅者数量
     * @tparam T 事件类型
     */
    template<typename T>
    size_t subscriberCount() const;
};

} // namespace ZFGrid
