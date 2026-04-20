"""mermaid_local – 纯客户端 Mermaid 渲染的 Sphinx 扩展。

将 ``mermaid`` 指令输出为 ``<pre class="mermaid">`` 块，
由页面中加载的本地 mermaid.min.js 在浏览器端渲染。
"""

from __future__ import annotations

from typing import List

from docutils import nodes
from docutils.parsers.rst import directives
from sphinx.directives import SphinxDirective
from sphinx.util.docutils import SphinxRole


class mermaid_node(nodes.General, nodes.Element):
    """自定义 Mermaid 节点。"""
    pass


class MermaidDirective(SphinxDirective):
    """``mermaid`` 指令 — 接受 Mermaid 图表代码。"""

    has_content = True
    option_spec = {
        "alt": directives.unchanged,
        "align": directives.unchanged,
    }

    def run(self) -> List[nodes.Node]:
        node = mermaid_node()
        node["code"] = "\n".join(self.content)
        return [node]


def html_visit_mermaid(self, node: mermaid_node) -> None:
    code = node["code"]
    self.body.append(f'<pre class="mermaid">\n{self.encode(code)}\n</pre>\n')
    raise nodes.SkipNode


def text_visit_mermaid(self, node: mermaid_node) -> None:
    self.add_text(node["code"])
    raise nodes.SkipNode


def setup(app):
    app.add_node(
        mermaid_node,
        html=(html_visit_mermaid, None),
        text=(text_visit_mermaid, None),
    )
    app.add_directive("mermaid", MermaidDirective)
    return {
        "version": "0.1",
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
