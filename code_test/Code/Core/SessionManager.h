#pragma once
#include <string>
#include <memory>
#include <unordered_map>
#include <functional>

/**
 * @file SessionManager.h
 * @brief 会话管理模块
 */

namespace ZFGrid {

/**
 * @brief 会话配置
 */
struct SessionConfig {
    uint32_t maxSessions    = 1024;   ///< 最大并发会话数
    uint32_t timeoutSeconds = 3600;   ///< 会话超时时间（秒）
    bool     autoExtend     = true;   ///< 访问时自动延长超时
};

/**
 * @class Session
 * @brief 单个会话对象
 *
 * 会话对象存储用户上下文数据，线程安全。
 */
class Session {
public:
    /**
     * @brief 获取会话 ID
     */
    const std::string& id() const;

    /**
     * @brief 设置会话属性
     * @param key   属性键
     * @param value 属性值（任意类型，内部以 string 序列化存储）
     */
    void set(const std::string& key, const std::string& value);

    /**
     * @brief 获取会话属性
     * @param key          属性键
     * @param defaultValue 键不存在时的默认值
     * @return 属性值
     */
    std::string get(const std::string& key,
                    const std::string& defaultValue = "") const;

    /**
     * @brief 删除会话属性
     * @param key 属性键
     */
    void remove(const std::string& key);

    /**
     * @brief 检查属性是否存在
     */
    bool has(const std::string& key) const;

    /**
     * @brief 使会话立即失效
     */
    void invalidate();

    /**
     * @brief 获取会话创建时间戳（Unix 秒）
     */
    int64_t createdAt() const;

    /**
     * @brief 获取最后访问时间戳（Unix 秒）
     */
    int64_t lastAccessedAt() const;
};

/**
 * @class SessionManager
 * @brief 会话管理器
 *
 * 负责会话的创建、查找、超时清理。线程安全，可在多线程环境下使用。
 *
 * @code
 * SessionManager mgr;
 * mgr.init({.maxSessions = 512, .timeoutSeconds = 1800});
 *
 * auto session = mgr.create();
 * session->set("userId", "42");
 *
 * auto found = mgr.find(session->id());
 * @endcode
 */
class SessionManager {
public:
    /**
     * @brief 构造函数
     */
    explicit SessionManager();

    /**
     * @brief 初始化会话管理器
     * @param config 会话配置
     */
    void init(const SessionConfig& config = {});

    /**
     * @brief 创建新会话
     * @return 新会话的共享指针
     * @throws std::runtime_error 超过最大会话数时抛出
     */
    std::shared_ptr<Session> create();

    /**
     * @brief 根据 ID 查找会话
     * @param sessionId 会话 ID
     * @return 找到返回共享指针，否则返回 nullptr
     */
    std::shared_ptr<Session> find(const std::string& sessionId);

    /**
     * @brief 销毁指定会话
     * @param sessionId 会话 ID
     */
    void destroy(const std::string& sessionId);

    /**
     * @brief 当前活跃会话数量
     */
    size_t count() const;

    /**
     * @brief 注册会话过期回调
     * @param callback 回调函数，参数为过期的会话 ID
     */
    void onExpired(std::function<void(const std::string&)> callback);

    /**
     * @brief 清理所有已过期会话
     * @return 清理的会话数量
     */
    size_t purgeExpired();
};

} // namespace ZFGrid
