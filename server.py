#!/usr/bin/env python3
"""
ZFGridDoc Python HTTP Server
============================
为 VitePress 构建产物提供静态文件服务，并支持 SPA 路由回退。

用法:
    python server.py [port]   (默认端口: 8080)

构建流程:
    1. npm run build          # 构建 VitePress 静态站点
    2. python server.py       # 启动 HTTP 服务器
"""

import http.server
import socketserver
import os
import sys
from pathlib import Path

# ── 硬编码 MIME 类型表（完全绕过 Windows 注册表）──────────────────────
# Python mimetypes.add_type() 在 Windows 上不能可靠地覆盖注册表。
# 最安全的做法是在 handler.guess_type() 中直接返回硬编码值。
MIME_MAP = {
    '.js':    'application/javascript; charset=utf-8',
    '.mjs':   'application/javascript; charset=utf-8',
    '.cjs':   'application/javascript; charset=utf-8',
    '.css':   'text/css; charset=utf-8',
    '.html':  'text/html; charset=utf-8',
    '.htm':   'text/html; charset=utf-8',
    '.json':  'application/json; charset=utf-8',
    '.svg':   'image/svg+xml',
    '.png':   'image/png',
    '.jpg':   'image/jpeg',
    '.jpeg':  'image/jpeg',
    '.gif':   'image/gif',
    '.webp':  'image/webp',
    '.ico':   'image/x-icon',
    '.woff':  'font/woff',
    '.woff2': 'font/woff2',
    '.ttf':   'font/ttf',
    '.eot':   'application/vnd.ms-fontobject',
    '.txt':   'text/plain; charset=utf-8',
    '.xml':   'application/xml',
    '.map':   'application/json',
}

# ── 配置 ──────────────────────────────────────────────────────────────
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
DIST_DIR = Path(__file__).parent / '.vitepress' / 'dist'
HOST = '0.0.0.0'


class SPAHandler(http.server.SimpleHTTPRequestHandler):
    """
    静态文件处理器，带 SPA 路由回退支持。
    对不存在的路径返回 index.html，让前端路由接管。
    """

    def guess_type(self, path):
        # 直接用硬编码表返回 MIME 类型，完全绕过 Python mimetypes 和 Windows 注册表。
        # 这是解决 Windows 上 .js/.mjs 被误判为 text/plain 导致页面无法交互的根本原因。
        ext = Path(path).suffix.lower()
        return MIME_MAP.get(ext, 'application/octet-stream')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(DIST_DIR), **kwargs)

    def do_GET(self):
        # 尝试直接映射文件
        request_path = self.translate_path(self.path)
        if not os.path.exists(request_path):
            # 文件不存在 → 回退到 index.html（支持 VitePress 客户端路由）
            self.path = '/index.html'
        elif os.path.isdir(request_path):
            # 目录 → 尝试 index.html
            index = os.path.join(request_path, 'index.html')
            if os.path.exists(index):
                self.path = self.path.rstrip('/') + '/index.html'
        super().do_GET()

    def end_headers(self):
        self.send_header('X-Frame-Options', 'SAMEORIGIN')
        # 静态资源缓存（带 hash 的文件名可长期缓存）
        if '/assets/' in self.path:
            self.send_header('Cache-Control', 'public, max-age=31536000, immutable')
        else:
            self.send_header('Cache-Control', 'no-cache')
        super().end_headers()

    def log_message(self, fmt, *args):
        print(f'  {self.address_string()}  {fmt % args}')


def main():
    # 检查构建产物是否存在
    if not DIST_DIR.exists():
        print(f'[错误] 未找到构建产物: {DIST_DIR}')
        print('请先运行: