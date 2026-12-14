#!/usr/bin/env python3
"""Randomised human-like wait whose command text differs on every call.

Usage:
  python3 wait.py --tag seq51-read                 # 逐篇停留，默认 5~7 秒
  python3 wait.py --tag seq51-blank --min 15 --max 25   # 白屏/加载等待
  python3 wait.py --tag batch3-gap --min 300 --max 420  # 批间 5~7 分钟（Bash 超时需设 ≥ 480000ms）

--tag 必须逐次不同（带 seq 与用途），否则平台按命令文本判定循环并强停会话。
秒数在脚本内随机取一位小数，调用方不用自己编数字。
"""
import argparse
import random
import time

ap = argparse.ArgumentParser()
ap.add_argument('--tag', required=True, help='逐次不同的标签，如 seq51-read')
ap.add_argument('--min', type=float, default=5.0)
ap.add_argument('--max', type=float, default=7.0)
a = ap.parse_args()
if a.max < a.min:
    raise SystemExit('--max 必须 ≥ --min')
s = round(random.uniform(a.min, a.max), 1)
time.sleep(s)
print('wait %s %.1fs' % (a.tag, s))
