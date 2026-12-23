#!/bin/bash
# Build a local copy of the game for the replay tests and serve it on port 8769.
#   bash tools/replay-test/mk-site.sh <out-dir>      (e.g. the session's scratchpad + /site)
# The copy gets two test hooks: window.TX(code) evaluates code inside the game script, window.T exposes
# T.mok (models loaded) and T.st (state). ?forceTest in the URL makes it behave as the test version.
# For the share test, point the game at a local replay server:  sed -i "s#https://hardpoint-replay.negiramen23.workers.dev#http://localhost:8787#" <out-dir>/index.html
set -e
OUT=${1:?out dir}
rm -rf "$OUT"; mkdir -p "$OUT"; cd "$(git rev-parse --show-toplevel)"; git ls-files -z | xargs -0 -I{} cp --parents {} "$OUT"/
python3 - "$OUT/index.html" <<'P'
import sys;p=sys.argv[1];s=open(p).read()
import re;m=list(re.finditer(r'if\(RIP\)ripRender\(dt\);else R\.render\(scene,cam\);[^\n]*\n}\n',s));assert len(m)==1  # the end of the main loop
s=s[:m[0].end()]+'window.TX=k=>eval(k);window.T={get mok(){return modelsOK},get st(){return state}};\n'+s[m[0].end():]
b="if(!/\\/test\\//.test(location.pathname))return;window.HP_TEST";assert s.count(b)==1
s=s.replace(b,"if(!/\\/test\\/|forceTest/.test(location.href))return;window.HP_TEST")
open(p,'w').write(s)
P
pgrep -f "http.server 8769" >/dev/null || (cd "$OUT" && setsid nohup python3 -m http.server 8769 >/dev/null 2>&1 &)
echo "serving $OUT on http://localhost:8769/?forceTest"
