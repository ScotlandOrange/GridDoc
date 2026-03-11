#pragma once
#include <string>
#include <variant>
#include <vector>
#include <optional>
#include <functional>

/**
 * @file Config.h
 * @brief 配置管理模块
 */

namespace ZFGrid {

/**
 * @brief 配置值类型（支持 bool / int / double / string）
 */
using ConfigValue = std::variant<bool, int64_t, double, std::string>;

/**
 * @brief 配置变更事件
 */
struct ConfigChangeEvent {
    std::string  key;      ///< 变更的配置键
    ConfigValue  oldValue; ///< 旧值
    ConfigValue  newValue; ///< 新值
};

/**
 * @class Config
 * @brief 层级化配置管理器
 *
 * 支持从文件（JSON/TOML/INI）、环境变量、命令行参数加载配置，
 * 多来源配置按优先级合并，支持运行时热更新和变更通知。
 *
 * **优先级（高→低）：** 命令行 > 环境变量 > 配置文件 > 默认值
 *
 * @code
 * Config& cfg = Config::getInstance();
 * cfg.loadFile("config.json");
 * cfg.loadEnv("ZFGRID_");  // 前缀过滤
 *
 * int port    = cfg.get<int>("server.port", 8080);
 * bool debug  = cfg.get<bool>("debug", false);
 *
 * cfg.watch("server.port", [](const ConfigChangeEvent& e) {
 *     restartServer(std::get<int64_t>(e.newValue));
 * });
 * @endcode
 */
class Config {
public:
    /**
     * @brief 获取全局配置单例
     */
    static Config& getInstance();

    /**
     * @brief 从 JSON 文件加载配置
     * @param path 文件路径
     * @throws std::runtime_error 文件不存在或格式错误时抛出
     */
    void loadFile(const std::string& path);

    /**
     * @brief 从环境变量加载配置
     * @param prefix 只加载以此前缀开头的环境变量（前缀本身不计入键名）
     */
    void loadEnv(const std::string& prefix = "");

    /**
     * @brief 设置配置值
     * @param key   点分隔的键名，如 `"server.port"`
     * @param value 配置值
     */
    void set(const std::string& key, ConfigValue value);

    /**
     * @brief 获取配置值
     * @tparam T         期望类型（bool / int64_t / double / std::string）
     * @param key        点分隔的键名
     * @param defaultVal 键不存在时的默认值
     * @return 配置值
     */
    template<typename T>
    T get(const std::string& key, T defaultVal = T{}) const;

    /**
     * @brief 检查键是否存在
     */
    bool has(const std::string& key) const;

    /**
     * @brief 删除配置键
     */
    void remove(const std::string& key);

    /**
     * @brief 监听配置变更
     * @param key      要监听的键（支持 `*` 通配符，如 `"server.*"`）
     * @param callback 变更回调
     * @return 监听句柄，用于取消监听
     */
    uint64_t watch(const std::string& key,
                   std::function<void(const ConfigChangeEvent&)> callback);

    /**
     * @brief 取消监听
     * @param handle watch() 返回的句柄
     */
    void unwatch(uint64_t handle);

    /**
     * @brief 重新从文件加载（热更新）
     */
    void reload();

    /**
     * @brief 将当前配置导出为 JSON 字符串
     */
    std::string toJson() const;
};

} // namespace ZFGrid
