"""实验 6 压测脚本（标准库实现，无需 JMeter / Locust）

用法：
    python app/server.py                                    # 另开一个窗口
    python load.py --concurrency 5 --duration 60
    python load.py --concurrency 20 --duration 60 --path "/api/search?kw=item-0001" --out raw/c20.csv

每条连接复用（keep-alive），否则客户端端口会被 TIME_WAIT 耗尽，
错误率会变成"客户端自己打不动"而不是"服务端不行"。
只允许压本机 127.0.0.1。打公网或共享服务直接判 0 分。
"""
import argparse
import csv
import http.client
import os
import statistics
import threading
import time
from concurrent.futures import ThreadPoolExecutor

HOST, PORT = "127.0.0.1", 5001
lat, errs, ok = [], [], [0]
lock = threading.Lock()


def run_worker(path, stop_at):
    global_conn = None

    def one(conn):
        t0 = time.perf_counter()
        conn.request("GET", path, headers={"Connection": "keep-alive"})
        resp = conn.getresponse()
        resp.read()
        elapsed = (time.perf_counter() - t0) * 1000
        with lock:
            if 200 <= resp.status < 300:
                lat.append(elapsed)
                ok[0] += 1
            else:
                errs.append(resp.status)

    while time.time() < stop_at:
        try:
            if global_conn is None:
                global_conn = http.client.HTTPConnection(HOST, PORT, timeout=5)
            one(global_conn)
        except Exception as e:  # noqa: BLE001
            with lock:
                errs.append(type(e).__name__)
            try:
                global_conn.close()
            except Exception:  # noqa: BLE001
                pass
            global_conn = None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--concurrency", type=int, default=5)
    ap.add_argument("--duration", type=int, default=60)
    ap.add_argument("--path", default="/api/products")
    ap.add_argument("--out", default="")
    a = ap.parse_args()

    # 每次运行前清空全局计数：同一进程连跑两轮不会累加
    lat.clear()
    errs.clear()
    ok[0] = 0

    stop_at = time.time() + a.duration
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=a.concurrency) as ex:
        for _ in range(a.concurrency):
            ex.submit(run_worker, a.path, stop_at)
    wall = time.time() - t0

    total = ok[0] + len(errs)
    srt = sorted(lat) or [0.0]
    p90 = srt[int(len(srt) * 0.9) - 1] if len(srt) > 1 else srt[0]
    tps = ok[0] / wall if wall else 0
    print("并发=%d 时长=%.0fs 总请求=%d 成功=%d 错误=%d" % (a.concurrency, wall, total, ok[0], len(errs)))
    print("TPS=%.2f 平均=%.1fms P90=%.1fms 中位=%.1fms 错误率=%.2f%%"
          % (tps, statistics.mean(lat) if lat else 0, p90, statistics.median(lat) if lat else 0,
             100.0 * len(errs) / total if total else 0))
    if a.out:
        d = os.path.dirname(os.path.abspath(a.out))
        os.makedirs(d, exist_ok=True)   # 没这句，--out raw/c5.csv 会在跑满 60 秒后抛 FileNotFoundError，数据全丢
        with open(a.out, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["seq", "kind", "status_or_exc", "latency_ms"])
            for i, v in enumerate(lat):
                w.writerow([i, "ok", "200", round(v, 2)])
            for i, e in enumerate(errs, start=len(lat)):
                w.writerow([i, "err", e, ""])
        print("明细已写入", a.out, "（成功 %d 行 + 失败 %d 行）" % (len(lat), len(errs)))


if __name__ == "__main__":
    main()
