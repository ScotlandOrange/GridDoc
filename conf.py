# -- Project information -------------------------------------------------------
project = "ZFGrid"
copyright = "2026, ZFGrid Team"
author = "ZFGrid Team"
release = "1.2.0"

# -- General configuration -----------------------------------------------------
import sys, os
sys.path.insert(0, os.path.abspath("_ext"))

extensions = [
    "myst_parser",
    "mermaid_local",
    "sphinx_copybutton",
]

# MyST Parser settings
myst_enable_extensions = [
    "colon_fence",      # ::: 容器语法 → admonition
    "fieldlist",
    "tasklist",
]

# Mermaid settings — 离线渲染，使用本地 mermaid.min.js

# 让 MyST 将 ```mermaid 代码块转为 mermaid 指令
myst_fence_as_directive = ["mermaid"]

# Source file settings
source_suffix = {
    ".rst": "restructuredtext",
    ".md": "markdown",
}

# Exclude patterns
exclude_patterns = [
    "_build",
    "dist",
    "node_modules",
    "README.MD",
    "code_test",
    "examples/doxygen-comparison/docs",
    ".vitepress",
    "public",
]

# -- HTML output ---------------------------------------------------------------
html_theme = "sphinx_book_theme"

html_theme_options = {
    "repository_url": "https://github.com/example/ZFGrid",
    "use_repository_button": True,
    "show_toc_level": 2,
    "navigation_with_keys": True,
    "show_navbar_depth": 1,
    "home_page_in_toc": True,
}

html_title = "ZFGrid 文档"

# 将 Doxygen 生成的 HTML 嵌入最终输出的 /api/ 路径下
# 构建前需先运行: cd code_test && doxygen Doxyfile.xml
import os
_doxygen_html = os.path.join(os.path.dirname(os.path.abspath(__file__)), "code_test", "sphinx_build", "doxygen_html")
if os.path.isdir(os.path.join(_doxygen_html, "api")):
    html_extra_path = [_doxygen_html]
else:
    html_extra_path = []

html_static_path = ["_static"]

# 加载本地 mermaid JS（离线环境，无需 CDN）
# chinese-stemmer.js: Sphinx 9.x language_data.js 引用了 ChineseStemmer 但未定义，
# 需在其之前加载一个 no-op 实现，否则搜索功能报错不可用。
html_js_files = ["chinese-stemmer.js", "sidebar-persist.js", "mermaid.min.js", "mermaid-init.js"]

# -- Suppress warnings ---------------------------------------------------------
suppress_warnings = [
    "myst.header",               # Document headings start at H2, not H1
    "myst.xref_missing",         # Cross-reference target not found
    "image.not_readable",        # Image file not readable / missing
    "toc.not_included",          # Document isn't included in any toctree
    "misc.highlighting_failure", # Code block syntax highlighting failure
    "docutils",                  # Document may not begin/end with a transition (---)
]

# -- Language ------------------------------------------------------------------
language = "en"

# -- Sphinx 9.x compatibility --------------------------------------------------
# Sphinx 9.x changed toctree.py to access node['anchorname'] directly (no .get fallback).
# Under certain document structures this attribute may be absent; ensure it exists.
from docutils import nodes as _nodes

def _ensure_anchorname(app, doctree):
    env = app.env
    docname = getattr(env, 'docname', None)
    if docname and hasattr(env, 'tocs') and docname in env.tocs:
        for node in env.tocs[docname].findall(_nodes.reference):
            if 'anchorname' not in node.attributes:
                node['anchorname'] = ''

# -- Fix: MyST URL-encodes non-ASCII image paths (%E5%88%98... → 刘松源) ------
from urllib.parse import unquote as _unquote
from sphinx.transforms import SphinxTransform as _SphinxTransform

class _DecodeImageUri(_SphinxTransform):
    """Decode percent-encoded image URIs before Sphinx collects them."""
    # Priority must be lower than ImageConverter (200) and any image collector.
    default_priority = 1

    def apply(self):
        for node in self.document.findall(_nodes.image):
            uri = node.get('uri', '')
            decoded = _unquote(uri)
            if decoded != uri:
                node['uri'] = decoded

def setup(app):
    app.connect('doctree-read', _ensure_anchorname)
    app.add_transform(_DecodeImageUri)

