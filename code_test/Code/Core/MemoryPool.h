#pragma once
#include <cstdint>
#include <string>
#include <vector>
#include <functional>

/**
 * @file MemoryPool.h
 * @brief 内存池模块
 */

namespace ZFGrid {

/**
 * @brief 内存池统计信息
 */
struct PoolStats {
    size_t totalBytes;     ///< 池总字节数
    size_t usedBytes;      ///< 已使用字节数
    size_t freeBytes;      ///< 空闲字节数
    size_t allocCount;     ///< 分配次数
    size_t freeCount;      ///< 释放次数
    size_t fragmentation;  ///< 碎片率（0~100）
};

/**
 * @class MemoryPool
 * @brief 固定块大小内存池
 *
 * 预分配一块连续内存，按固定块大小切分，O(1) 分配和释放，无碎片。
 * 适合高频小对象分配场景（如网络包、事件对象）。
 *
 * @tparam BlockSize 每个内存块的字节大小
 * @tparam Capacity  池的最大块数量
 *
 * @code
 * MemoryPool<64, 1024> pool;  // 64字节/块，最多1024块
 * void* p = pool.allocate();
 * pool.deallocate(p);
 * @endcode
 */
template<size_t BlockSize, size_t Capacity>
class MemoryPool {
public:
    /**
     * @brief 构造内存池，预分配全部内存
     */
    MemoryPool();

    /**
     * @brief 析构，释放所有预分配内存
     */
    ~MemoryPool();

    /**
     * @brief 分配一个内存块
     * @return 指向内存块的指针，池已满时返回 nullptr
     */
    void* allocate();

    /**
     * @brief 释放内存块
     * @param ptr 由 allocate() 返回的指针
     */
    void deallocate(void* ptr);

    /**
     * @brief 检查指针是否属于本池
     * @param ptr 待检查的指针
     */
    bool owns(const void* ptr) const;

    /**
     * @brief 重置内存池（所有块变为空闲）
     * @warning 调用后所有已分配指针立即失效
     */
    void reset();

    /**
     * @brief 获取当前统计信息
     */
    PoolStats stats() const;
};

/**
 * @class DynamicMemoryPool
 * @brief 动态扩容内存池
 *
 * 与 MemoryPool 不同，容量不足时自动扩容，适合不确定分配量的场景。
 */
class DynamicMemoryPool {
public:
    /**
     * @brief 构造动态内存池
     * @param blockSize     每块字节大小
     * @param initialBlocks 初始块数（预热）
     * @param growFactor    扩容倍数，默认 2.0
     */
    explicit DynamicMemoryPool(size_t blockSize,
                               size_t initialBlocks = 64,
                               float  growFactor    = 2.0f);

    ~DynamicMemoryPool();

    /**
     * @brief 分配一个内存块
     * @return 内存块指针，不会返回 nullptr（扩容失败时抛出 std::bad_alloc）
     */
    void* allocate();

    /**
     * @brief 释放内存块
     */
    void deallocate(void* ptr);

    /**
     * @brief 获取统计信息
     */
    PoolStats stats() const;

    /**
     * @brief 手动触发收缩，释放多余空闲块
     * @param keepBlocks 保留的最小空闲块数
     */
    void shrink(size_t keepBlocks = 0);
};

} // namespace ZFGrid
