import { defineConfig } from 'vitepress'
import { withMermaid } from 'vitepress-plugin-mermaid'
import fs from 'fs'
import path from 'path'
import { fileURLToPath } from 'url'

const __dirname = path.dirname(fileURLToPath(import.meta.url))

/**
 * 自动扫描目录，生成 VitePress sidebar items。
 * @param dir  相对于项目根目录的文件夹路径，如 'docs/api'
 *             URL 前缀自动推导为 '/docs/api'
 */
function autoSidebarItems(
  dir: string,
  options: {
    /** 排除的文件名（不含扩展名），默认排除 index */
    exclude?: string[]
    /** 按文件名排序，默认 true */
    sort?: boolean
    /** 读取 md 一级标题作为显示名，默认 true */
    useH1?: boolean
    /** 递归扫描子目录，子目录变为折叠分组，默认 false */
    recursive?: boolean
  } = {}
) {
  const { exclude = ['index'], sort = true, useH1 = true, recursive = false } = options

  function scanDir(absDir: string, urlBase: string): any[] {
    if (!fs.existsSync(absDir)) return []

    const entries = fs.readdirSync(absDir, { withFileTypes: true })

    let files = entries
      .filter(e => e.isFile() && e.name.endsWith('.md') && !exclude.includes(e.name.replace(/\.md$/, '')))
      .map(e => e.name)

    if (sort) files = files.sort()

    const items: any[] = files.map(f => {
      const stem = f.replace(/\.md$/, '')
      const link = `${urlBase}/${stem}`
      let text = stem

      if (useH1) {
        const content = fs.readFileSync(path.join(absDir, f), 'utf-8')
        const match = content.match(/^#\s+(.+)$/m)
        if (match) text = match[1].trim()
      }

      return { text, link }
    })

    if (recursive) {
      let dirs = entries.filter(e => e.isDirectory()).map(e => e.name)
      if (sort) dirs = dirs.sort()

      for (const d of dirs) {
        const subItems = scanDir(path.join(absDir, d), `${urlBase}/${d}`)
        if (subItems.length > 0) {
          items.push({ text: d, collapsed: true, items: subItems })
        }
      }
    }

    return items
  }

  const absDir = path.resolve(__dirname, '..', dir)
  const urlBase = '/' + dir.replace(/\\/g, '/')
  return scanDir(absDir, urlBase)
}

/**
 * 读取 md frontmatter 里的 title
 */
function readApiTitle(filePath: string): string {
  try {
    const content = fs.readFileSync(filePath, 'utf-8')
    const match = content.match(/^---\s*\ntitle:\s*(.+?)\s*\n/m)
    return match ? match[1] : path.basename(filePath, '.md')
  } catch {
    return path.basename(filePath, '.md')
  }
}

/**
 * 判断 md 文件是否有实际内容（非空占位）
 */
function hasApiContent(filePath: string): boolean {
  try {
    const content = fs.readFileSync(filePath, 'utf-8')
    const body = content.replace(/^---[\s\S]*?---\n/, '').replace(/^#.+\n/m, '').trim()
    return body.length > 10
  } catch {
    return false
  }
}

/**
 * 扫描 docs/api/ 生成 API Reference 侧边栏
 * 过滤 dir_xxxx.md（doxybook2 目录 hash 文件）和空文件
 */
function buildApiSidebar() {
  const API_DIR = path.resolve(__dirname, '../docs/api')
  if (!fs.existsSync(API_DIR)) return []

  const GROUPS = [
    { dir: 'Classes',    label: 'Classes' },
    { dir: 'Namespaces', label: 'Namespaces' },
    { dir: 'Modules',    label: 'Modules' },
    { dir: 'Files',      label: 'Files' },
    { dir: 'Pages',      label: 'Pages' },
    { dir: 'Examples',   label: 'Examples' },
  ]

  const sidebar: any[] = []

  // 根目录 index_xxx.md 概览页
  const rootIndexes = [
    { file: 'index_classes.md',    text: 'Classes' },
    { file: 'index_namespaces.md', text: 'Namespaces' },
    { file: 'index_groups.md',     text: 'Modules' },
    { file: 'index_files.md',      text: 'Files' },
  ]
  const rootItems = rootIndexes
    .filter(r => {
      const fp = path.join(API_DIR, r.file)
      return fs.existsSync(fp) && hasApiContent(fp)
    })
    .map(r => ({ text: r.text, link: `/docs/api/${r.file.replace(/\.md$/, '')}` }))

  if (rootItems.length > 0) sidebar.push({ text: 'Overview', items: rootItems })

  for (const g of GROUPS) {
    const absDir = path.join(API_DIR, g.dir)
    if (!fs.existsSync(absDir)) continue
    const files = fs.readdirSync(absDir)
      .filter(f => f.endsWith('.md') && !/^dir_[0-9a-f]{32}\.md$/.test(f))
    const items: any[] = []
    for (const f of files) {
      const fp = path.join(absDir, f)
      if (!hasApiContent(fp)) continue
      items.push({
        text: readApiTitle(fp),
        link: `/docs/api/${g.dir}/${f.replace(/\.md$/, '')}`,
      })
    }
    if (items.length > 0) sidebar.push({ text: g.label, collapsed: false, items })
  }

  return sidebar
}

// https://vitepress.dev/reference/site-config
export default withMermaid(
  defineConfig({
    title: 'ZFGridDoc',
    outDir: 'dist',
    ignoreDeadLinks: true,
    srcExclude: ['code_test/**', 'api-dist/**', 'dist/**', 'docs/api/**/dir_*.md'],

    vite: {
      assetsInclude: ['**/*.PNG', '**/*.JPG', '**/*.GIF', '**/*.JPEG', '**/*.WEBP', '**/*.SVG'],
      preview: {
        headers: {
          'Cache-Control': 'no-cache, no-store, must-revalidate',
        },
      },
    },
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
        { text: 'API Reference', link: '/doxygen/annotated.html', target: '_blank' },
      ],

      // 侧边栏
      sidebar: {
        '/docs/api/': buildApiSidebar(),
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
          {
            text: 'API Reference',
            collapsed: false,
            items: [
              { text: '→ 进入 API Reference', link: '/doxygen/annotated.html', target: '_blank' },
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
                button: { buttonText: '搜索文档', buttonAriaLabel: '搜索文档' },
                modal: {
                  noResultsText: '没有找到相关结果',
                  resetButtonTitle: '清除搜索',
                  footer: { selectText: '选择', navigateText: '切换', closeText: '关闭' },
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
