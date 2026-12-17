#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Acme 合同档案中心 —— 新手向「路径穿越」题（纯标准库，无第三方依赖，跨平台）。

启动:  python app.py          # 0.0.0.0:5000
       python app.py 9000     # 指定端口
"""

import html
import json
import os
import sys
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "instance")          # 下载根目录
FLAG_FILE = "data/flag_9f8a3c1d.txt"            # 相对 ROOT
FLAG = "flag{tr4v3rs4l_b34ts_n41v3_r3pl4c3}"

DOCS = {
    "public/2026-supply-contract.txt": "供应商合同（公开版）\n甲方：Acme 集团\n乙方：某供应链有限公司\n金额：见附件\n",
    "public/handover-checklist.txt": "交接清单\n1. 工牌\n2. 门禁卡\n3. 笔记本\n4. VPN 令牌\n",
    "public/readme.txt": "档案中心说明：仅公开目录对外提供下载，其余文件需走 OA 审批。\n",
}

TITLES = {
    "public/2026-supply-contract.txt": "2026 年度供应商合同（公开版）",
    "public/handover-checklist.txt": "离职交接清单模板",
    "public/readme.txt": "档案中心下载说明",
}


def ensure_instance():
    for rel, text in DOCS.items():
        p = os.path.join(ROOT, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    data = os.path.join(ROOT, "data")
    os.makedirs(data, exist_ok=True)
    with open(os.path.join(data, "meta.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"owner": "ops",
                   "admin_token": "tok_5d1c9e (demo only, no flag here)",
                   "note": "flag 单独存放，文件名写在服务端代码里"}, f, ensure_ascii=False, indent=2)
    with open(os.path.join(ROOT, FLAG_FILE), "w", encoding="utf-8", newline="\n") as f:
        f.write(FLAG + "\n")


STYLE = """
 body{margin:0;background:#0e1117;color:#d7dde8;font:15px/1.7 -apple-system,"Segoe UI",sans-serif}
 header{padding:18px 28px;border-bottom:1px solid #1e2531;display:flex;gap:18px;align-items:baseline}
 header b{color:#7cc4ff;font-size:18px}
 header a{color:#8b98ab;text-decoration:none;font-size:14px}
 main{max-width:820px;margin:0 auto;padding:32px 24px 80px}
 h1{font-size:22px;margin:0 0 18px;color:#eef3fb}
 h2{font-size:17px;margin:26px 0 8px;color:#cfe0f5}
 .item{border-bottom:1px solid #1a212c;padding:14px 0}
 .item a{color:#9fd0ff;text-decoration:none;font-size:15px}
 .meta{color:#5f6d80;font-size:13px}
 pre{background:#0a0e14;border:1px solid #1e2531;padding:14px;overflow:auto;border-radius:6px;color:#c9d4e3}
 .warn{background:#2a1518;border:1px solid #5c232a;color:#ffb3bb;padding:12px 14px;border-radius:6px}
 .err{background:#241a10;border:1px solid #5a3f1e;color:#ffcf9a;padding:12px 14px;border-radius:6px}
 footer{position:fixed;bottom:0;left:0;right:0;padding:10px 28px;background:#0b0f15;border-top:1px solid #1a212c;color:#4d596b;font-size:12px}
 input,button{background:#141a23;border:1px solid #26303e;color:#d7dde8;padding:9px 12px;border-radius:5px;font-size:14px}
 button{background:#1d3f66;border-color:#2b5c94;cursor:pointer}
"""

PAGE = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>{title} · Acme 档案中心</title><style>""" + STYLE + """</style></head><body>
<header><b>Acme 档案中心</b><a href="/">档案列表</a><a href="/download?file=public/readme.txt">下载说明</a></header>
<main>{body}</main>
<footer>Acme Corp · 内部档案 · flag 格式 flag{...}</footer>
</body></html>"""


def render(title, body):
    return PAGE.replace("{title}", title).replace("{body}", body)


def fix_path(user_path):
    """老代码的"清洗"：看见 ../ 就删掉。"""
    return user_path.replace("../", "")


class Handler(BaseHTTPRequestHandler):
    server_version = "AcmeArchive/2.1"
    sys_version = ""

    def log_message(self, fmt, *args):
        sys.stderr.write("[%s] %s\n" % (self.address_string(), fmt % args))

    def _send(self, code, body, ctype="text/html; charset=utf-8"):
        raw = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("X-Powered-By", "Acme-Archive/2.1")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        path, _, query = self.path.partition("?")
        params = urllib.parse.parse_qs(query)

        if path == "/":
            items = "\n".join(
                '<div class="item"><a href="/download?file=%s">%s</a>'
                '<div class="meta">%s · 公开档案</div></div>'
                % (urllib.parse.quote(rel), html.escape(TITLES.get(rel, rel)),
                   html.escape(rel)) for rel in sorted(DOCS))
            note = ('<!-- 下载接口是老代码：os.path.join(ROOT, file)，只在前面 replace 了一下 ../，别动它 -->\n'
                    "<!-- 新档案不用加白名单，公开目录就够了 -->")
            return self._send(200, render("档案列表", "<h1>公开档案</h1>" + items + note))

        if path == "/robots.txt":
            return self._send(200, "User-agent: *\nDisallow: /data\n"
                                   "# 别抓数据目录，里面只有运维配置\n", "text/plain; charset=utf-8")

        if path == "/download":
            user_path = params.get("file", [""])[0]
            if not user_path:
                return self._send(200, render("下载", '<h1>下载</h1>'
                                              '<p>示例：<code>/download?file=public/readme.txt</code></p>'))
            if "\\" in user_path or user_path.startswith("/") or ":" in user_path:
                return self._send(400, render("拒绝", '<h1>400</h1>'
                                              '<div class="warn">路径不合法：不允许反斜杠、绝对路径或盘符。</div>'))
            cleaned = fix_path(user_path)
            full = os.path.normpath(os.path.join(ROOT, cleaned))
            rel = os.path.relpath(full, HERE)
            if not os.path.exists(full) or not os.path.isfile(full):
                return self._send(404, render("文件不存在",
                                              '<h1>404 文件不存在</h1>'
                                              '<div class="err">请求：<code>%s</code>\n'
                                              '清洗后：<code>%s</code>\n'
                                              '服务端解析为：<code>%s</code></div>'
                                              % (html.escape(user_path), html.escape(cleaned),
                                                 html.escape(rel))))
            size = os.path.getsize(full)
            try:
                with open(full, "r", encoding="utf-8", errors="replace") as f:
                    content = f.read(200000)
            except OSError as exc:
                return self._send(500, render("读取失败",
                                              '<h1>读取失败</h1><div class="err">%s</div>' % html.escape(str(exc))))
            return self._send(200, render("下载 " + rel,
                                          '<h1>%s</h1><div class="meta">%d 字节</div><pre>%s</pre>'
                                          % (html.escape(rel), size,
                                             html.escape(content, quote=False))))

        if path == "/data":
            return self._send(403, render("403", '<h1>403 禁止访问</h1>'
                                          '<div class="warn">/data 目录不对外。请走 OA 审批流程。</div>'))

        return self._send(404, render("404", "<h1>404</h1><p>页面不存在。</p>"))


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else int(os.environ.get("PORT", "5000"))
    ensure_instance()
    srv = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print("Acme Archive running on http://127.0.0.1:%d" % port, flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
