#!/usr/bin/env bash
# 实验 1 一键运行（macOS / Linux）
set -e
cd "$(dirname "$0")"
python -m pytest -q tests/ --cov=app --cov-report=term-missing
