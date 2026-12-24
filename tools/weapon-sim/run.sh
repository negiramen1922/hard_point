#!/bin/sh
# 全部の武器を並べて計算して res/ に保存し、docs/weapon-sim.html を作り直す
cd "$(dirname "$0")"
N=$(grep -o "^ '[^']*':dict" sim.py | cut -d"'" -f2 | sort -u)
echo "$N" | xargs -P4 -I{} python3 sim.py "{}"
echo "$N" | xargs -P4 -I{} python3 dist.py "{}"
python3 page.py
