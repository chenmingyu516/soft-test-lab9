@echo off
REM 实验 1 一键运行（Windows）
cd /d %~dp0
python -m pytest -q tests/ --cov=app --cov-report=term-missing
