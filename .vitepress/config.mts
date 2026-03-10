import { defineConfig } from 'vitepress'
import { withMermaid } from 'vitepress-plugin-mermaid'

// https://vitepress.dev/reference/site-config
export default withMermaid(
  defineConfig({
    title: 'ZFGridDoc',
    description: '高性能 C++ 运行时库文档 — 任务调度、会话管理与资源控制',
    lang: 'zh-CN',

    // 宽松 Markdown 配置
    markdown: {
      // 允许在 Markdown 中直接写 HTML 标签
      html: true,
      // 自动将 URL 文本转为可点击链接
      linkify: true,
      // 将换行符转换为 <br>（类 GitHub 风格）
      breaks: true,
      // 启用排版优化（引号、破折号等）
      typographer: true,
      // 代码块行号显示
      lineNumbers: true,
      // 图片懒加载
      image: {
        lazyLoading: true,
      },
      // 额外的 markdown-it 配置
      config(md) {
        // 允许更宽松的列表缩进（1个空格即可）
        md.options.xhtmlOut = true
      },
    },

    // Mermaid 图表配置
    mermaid: {
      theme: 'default',
    },

    themeConfig: {
      // https://vitepress.dev/reference/default-theme-config
      logo: '/logo.svg',
      siteTitle: 'ZFGridDoc',

      // 顶部导航
      nav: [
        { text: '首页', link: '/' },
        {
          text: '指南',
          items: [
            { text: '简介', link: '/docs/introduction' },
            { text: '安装', link: '/docs/installation' },
            { text: '快速开始', link: '/docs/getting-started' },
          ],
        },
        {
          text: '深入了解',
          items: [
            { text: '架构总览', link: '/docs/architecture' },
            { text: '内存模型', link: '/docs/memory-model' },
            { text: '线程安全', link: '/docs/thread-safety' },
            { text: '错误处理', link: '/docs/error-handling' },
            { text: '性能优化', link: '/docs/performance' },
            { text: '扩展机制', link: '/docs/extensions' },
          ],
        },
      ],

      // 侧边栏
      sidebar: {
        '/docs/': [
          {
            text: '入门指南',
            collapsed: false,
            items: [
              { text: '简介', link: '/docs/introduction' },
              { text: '安装与构建', link: '/docs/installation' },
              { text: '第一个程序', link: '/docs/getting-started' },
            ],
          },
          {
            text: '核心概念',
            collapsed: false,
            items: [
              { text: '架构总览', link: '/docs/architecture' },
              { text: '内存模型', link: '/docs/memory-model' },
              { text: '线程安全', link: '/docs/thread-safety' },
            ],
          },
          {
            text: '进阶主题',
            collapsed: false,
            items: [
              { text: '错误处理', link: '/docs/error-handling' },
              { text: '性能优化', link: '/docs/performance' },
              { text: '扩展机制', link: '/docs/extensions' },
            ],
          },
        ],
      },

      // 本地搜索
      search: {
        provider: 'local',
        options: {
          locales: {
            root: {
              translations: {
                button: {
                  buttonText: '搜索文档',
                  buttonAriaLabel: '搜索文档',
                },
                modal: {
                  noResultsText: '没有找到相关结果',
                  resetButtonTitle: '清除搜索',
                  footer: {
                    selectText: '选择',
                    navigateText: '切换',
                    closeText: '关闭',
                  },
                },
              },
            },
          },
        },
      },

      // 页脚
      footer: {
        message: '基于 MIT 协议发布',
        copyright: 'Copyright © 2026 ZFGrid',
      },

      // 文档页脚导航
      docFooter: {
        prev: '上一页',
        next: '下一页',
      },

      // 大纲（右侧目录）
      outline: {
        level: [2, 3],
        label: '本页目录',
      },

      // 返回顶部按钮
      returnToTopLabel: '返回顶部',

      // 外观切换
      darkModeSwitchLabel: '主题',
      lightModeSwitchTitle: '切换至浅色模式',
      darkModeSwitchTitle: '切换至深色模式',

      // 社交链接（可按需填写）
      socialLinks: [],

      // 最后更新时间
      lastUpdated: {
        text: '最后更新于',
        formatOptions: {
          dateStyle: 'short',
          timeStyle: 'short',
        },
      },
    },

    // 最后更新时间（需要 git）
    lastUpdated: true,
  })
)
