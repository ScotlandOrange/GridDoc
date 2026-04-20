# ZFGrid 文档网站

基于 **Sphinx** + **sphinx-book-theme** 的纯离线文档站点，为 ZFGrid C++ 运行时库提供完整的技术文档。

## 特性

- **纯离线可用**：站点依赖本地静态资源构建与预览，不依赖外部 CDN，适合内网环境。
- **Markdown 友好**：基于 MyST Parser 编写文档，保留 Markdown 易写易读的体验，同时兼容 Sphinx 能力。
- **结构清晰**：文档按使用指南、参考手册、深入主题分层组织，方便读者按场景查阅。
- **图表支持完善**：内置 Mermaid 本地渲染能力，可直接在文档中维护流程图、时序图和架构图。
- **构建方式简单**：提供 `build.bat` 一键构建，默认输出到 `_build/html`，也支持自定义输出目录。
- **便于发布**：最终产物是纯静态 HTML，可直接复制到内网服务器、文件共享或打包分发。

---

## Getting Started

### 1. 克隆仓库

```powershell
git clone http://192.168.2.4/chaoyuwang/ZFGrid-Docs.git
cd ZFGrid-Docs
```

### 2. 本地预览文档

默认输出到 `_build/html`：

```powershell
.\build.bat
```

如果你希望输出到自定义目录，可以传入一个输出根目录参数，最终 HTML 会生成到 `目录\html` 下：

```powershell
.\build.bat D:\xxx\xxx
```

### 3. 提交文档修改

确认本地预览无误后，再提交并推送：

```powershell
git add .
git commit -m "docs: update documentation"
git push
```

---

## 技术架构

**核心技术栈：**


---

## 目录结构

```
ZFGridDocWeb/
├── conf.py                  # Sphinx 核心配置（主题、扩展、路径等）
├── index.md                 # 站点首页（使用 autotoctree 自动生成导航）
├── requirements.txt         # Python 依赖声明
├── make.bat                 # Windows 构建脚本
│
├── docs/                    # 📁 文档源文件（按功能模块分目录）
│   ├── _nav.yml             #    导航配置（分组标题、排序）
│   ├── ...md
│
├── _ext/                    # 📁 自定义 Sphinx 扩展
│
└── _build/                  # 📁 Sphinx 构建产物（git 忽略）
    └── html/                #    最终的 HTML 站点
```

## 构建与发布

### 完整构建流程

```bash
# 1. 安装 Python 依赖
pip install -r requirements.txt

# 2. 使用脚本构建文档（默认输出到 _build/html）
build.bat

# 3. 指定自定义输出根目录（实际输出到 out/html）
build.bat out

# 4. 或直接调用 sphinx-build
sphinx-build -b html . _build/html
```

### CI部署

将 `_build/html/` 目录整体复制到目标服务器或内网文件共享即可：

```bash
# 示例：复制到内网服务器
xcopy /E /I _build\html \\server\docs\ZFGrid

# 示例：打包为 zip 分发
powershell Compress-Archive -Path _build\html\* -DestinationPath ZFGrid-docs.zip
```
