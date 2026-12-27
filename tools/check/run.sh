#!/bin/sh
# Every check before an update goes out (Dec 26): the old-browser (ES5) check on the TV pages, the tablet program
# for ~25 s with fake lights and a fake Bears game, and every page loaded in a test browser.
# Usage from the repo:  sh tools/check/run.sh
cd "$(dirname "$0")/../.." || exit 1
fail=0
for f in index.html bar.html; do
  if npx --yes acorn@8.11.3 --ecma5 /dev/stdin >/dev/null 2>/tmp/es5.err <<JS
$(sed -n '/<script>/,/<\/script>/p' "$f" | sed '1d;$d')
JS
  then echo "ok   ES5 $f"; else echo "FAIL ES5 $f: $(head -c 200 /tmp/es5.err)"; fail=1; fi
done
python3 -m py_compile tools/lights/fancave_lights.py && echo "ok   python compiles" || fail=1
python3 tools/check/hub_smoke.py > /tmp/hub_smoke.out 2>&1 && echo "ok   hub smoke" || { echo "FAIL hub smoke:"; sed -n '/=== hub smoke/,$p' /tmp/hub_smoke.out; fail=1; }
NODE_PATH=$(npm root -g) node tools/check/screens.js > /tmp/screens.out 2>&1 && echo "ok   screens" || { echo "FAIL screens:"; grep -v '^ok' /tmp/screens.out; fail=1; }
NODE_PATH=$(npm root -g) node tools/check/season.js > /tmp/season.out 2>&1 && echo "ok   playoff switch" || { echo "FAIL playoff switch:"; cat /tmp/season.out; fail=1; }
[ $fail = 0 ] && echo "=== ALL CHECKS PASS ===" || echo "=== CHECKS FAILED ==="
exit $fail
