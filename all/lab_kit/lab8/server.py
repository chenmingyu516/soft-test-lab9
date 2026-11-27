"""实验 8 本地被测站点（标准库，无依赖）：python server.py 然后打开 http://127.0.0.1:8010

稳定性练习：http://127.0.0.1:8010/?slow=1 会让列表渲染变成异步（随机延迟 0–300ms）。
"""
import http.server
import os
import socketserver

PORT = 8010
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "site")
os.chdir(ROOT)


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True     # 刚 kill 掉进程后立刻重启不会 Address already in use
    daemon_threads = True


if __name__ == "__main__":
    with Server(("127.0.0.1", PORT), Handler) as httpd:
        print("serving at http://127.0.0.1:%d" % PORT)
        print("稳定性练习入口: http://127.0.0.1:%d/?slow=1" % PORT)
        httpd.serve_forever()
