#!/bin/sh
# 全武器を並列で計算して res/ に保存し、docs/weapon-sim.html を作り直す
cd "$(dirname "$0")"
grep -o "^ '[^']*':dict" sim.py | cut -d"'" -f2 | xargs -P4 -I{} python3 sim.py "{}"
python3 page.py
