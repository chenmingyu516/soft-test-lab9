# 软件测试实验任务包（lab1–lab8）

每个实验 3 课时，线上完成，全部在本机跑，不需要服务器、不需要 Docker、不压任何外网服务。

> 口径统一说明：实验 1–7 必做计分，实验 8 选修（+5），实验 9 选修（+3，不提供新代码）。
> 端口固定为 **5050（实验 5）/ 5001（实验 6）/ 8010（实验 8）**，全包不允许再出现 5000 或 8000。

## 一次性准备（只做一次，约 5–10 分钟）

### 1) 装 Python（3.9 及以上）
- Windows：到 python.org 下载 3.12 安装包，安装时**勾选 Add python.exe to PATH**。
- macOS：`brew install python@3.12` 或到 python.org 下载。
- 验证：`python --version`（Windows 上可能是 `py --version`）
- 最低版本以 `check_env.py` 的 `MIN_PY=(3,9)` 为准，和手册写的 3.9+ 一致。

### 2) 建虚拟环境并装依赖
```bash
# Windows
python -m venv venv
venv\Scripts\activate
python -m pip install -U pip

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
python -m pip install -U pip
```

然后**按实验装**（不要一次装全部）：
```bash
pip install -r lab1/requirements.txt     # 实验 1、3（pytest + coverage + pytest-cov）
pip install -r lab4/requirements.txt     # 实验 4（pytest）
pip install -r lab5/requirements.txt     # 实验 5（pytest + requests + flask）
pip install -r lab7/requirements.txt     # 实验 7（pytest）
pip install -r lab8/requirements.txt     # 实验 8（pytest + playwright）
python -m playwright install chromium    # 只有本机没有 Chrome/Edge 时才需要（约 150MB）
```
- 实验 2：纯设计，不装包。
- 实验 6：纯标准库，不装包。

> `--cov` 需要 `pytest-cov`。lab1/lab3 的 requirements 已包含它，`check_env.py` 也会检查；
> 自己手写 `pip install pytest coverage` 会漏掉它，跑 `--cov=app` 时报
> `error: unrecognized arguments`。

### 3) 自检（在**包根目录**执行）
```bash
python lab_kit/check_env.py
```
输出 PASS/FAIL 清单，FAIL 项会直接给出要粘贴的修复命令。
合格标准：没有 FAIL；只允许 `flask`（实验 5 之前）与 `Playwright`（实验 8 之前）两项 SKIP。

## 每个实验怎么跑

| 实验 | 命令 |
|---|---|
| 1 | `cd lab1 && python -m pytest` |
| 2 | 无需运行，写等价类表 + 判定表 |
| 3 | `cd lab3 && python -m coverage run --branch --source=app -m pytest && python -m coverage report -m` |
| 4 | `cd lab4 && python -m pytest` |
| 5 | 终端 A：`cd lab5 && python app/api.py`（5050）；终端 B：`cd lab5 && python -m pytest` |
| 6 | 终端 A：`cd lab6 && python app/server.py`（5001）；终端 B：`cd lab6 && python load.py --concurrency 5 --duration 60 --out raw/light_c5.csv` |
| 7 | `cd lab7 && python -m pytest`（**起点 4 失败 / 1 通过**，不是环境坏了） |
| 8 | 终端 A：`cd lab8 && python server.py`（8010）；终端 B：`python -m pytest`、`python check_selectors.py tests/test_ui.py`、`python flaky_demo.py` |

## 三条硬纪律

1. **只压/只测本机**（127.0.0.1），禁止对任何外网或共享服务做性能测试。
2. **`app/` 下的被测程序不许改**；唯一例外是实验 7：缺陷要修，但必须在 `fix/` 分支修，
   留 diff 与提交记录，回归通过后合回 `main`。
3. 报告里每个数字必须来自你自己那次运行的输出，粘贴原始输出，不许写"应该大约是"。

## 常见问题

| 现象 | 处理 |
|---|---|
| `python: command not found` | Windows 用 `py`，macOS 用 `python3` |
| `No module named pytest` | 虚拟环境没激活，重新 `activate` |
| `--cov` 报 `unrecognized arguments` | 缺 `pytest-cov`：`pip install pytest-cov` |
| 端口 5050/5001/8010 被占用 | 关掉占用进程。**不要**随手改成 5001：那会和实验 6 撞车。确实要换，必须同时改 `app/*.py` 里的 port 和 `tests/` 里的 `BASE` |
| `Address already in use` 反复出现 | 刚 kill 过服务，等 1–2 分钟或重启终端；lab8 的 `server.py` 已开 `allow_reuse_address` |
| `playwright` 报 `Executable doesn't exist` | 实验 8 会优先用本机 Chrome/Edge；都没有时才 `python -m playwright install chromium` |
| `top -l 1 \| grep python` 没输出 | macOS 改 `top -l 2 \| grep -i python \| tail -3`，或 `ps -Ao pid,pcpu,comm \| grep -i python` |
| `--out raw/xxx.csv` 报 `FileNotFoundError` | 已修：`load.py` 会自动建目录；若仍报错说明用的是旧包 |
| `pip` 装得很慢 | 加国内镜像：`pip install -r xxx.txt -i https://pypi.tuna.tsinghua.edu.cn/simple` |
