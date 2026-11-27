"""实验 6 被测服务（标准库多线程 HTTP，无需 Flask）

    python app/server.py
监听 127.0.0.1:5001
  GET /api/products          轻接口（返回 3 条商品，几乎无计算）
  GET /api/search?kw=xxx     重查询（每次扫描 2000 条记录，CPU 型）
"""
import json
from difflib import SequenceMatcher
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

PRODUCTS = [
    {"id": 1, "name": "键盘", "price": 199.0, "stock": 12, "status": "on"},
    {"id": 2, "name": "鼠标", "price": 89.0, "stock": 0, "status": "on"},
    {"id": 3, "name": "显示器", "price": 1299.0, "stock": 5, "status": "off"},
]

# 2000 条目录数据（启动时生成，避免额外依赖与文件缺失）
CATALOG = [
    {"name": "item-%04d" % i, "desc": "测试商品描述 %d 关键词 item 与 商品 混排" % i}
    for i in range(2000)
]


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _send(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/api/products":
            self._send({"total": len(PRODUCTS), "items": PRODUCTS})
            return
        if u.path == "/api/search":
            kw = (parse_qs(u.query).get("kw") or [""])[0]
            hits, matched = [], 0
            for i, rec in enumerate(CATALOG):        # 故意做成 O(n) 模糊匹配（CPU 型重查询）
                text = rec["name"] + rec["desc"]
                if kw and SequenceMatcher(None, kw, text).ratio() > 0.35:
                    matched += 1
                    if len(hits) < 20:
                        hits.append({"id": i, "name": rec["name"]})
            self._send({"total": matched, "items": hits})
            return
        self._send({"code": "E_NOT_FOUND"}, 404)


class Server(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 128      # 默认 5：并发连接被拒会让"错误率"变成假象


if __name__ == "__main__":
    print("serving at http://127.0.0.1:5001")
    Server(("127.0.0.1", 5001), Handler).serve_forever()
