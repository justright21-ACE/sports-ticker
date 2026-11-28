#!/data/data/com.termux/files/usr/bin/bash
# FanCave lights on an Android tablet (Termux). In Termux:
#   yes | pkg upgrade && curl -fsSL https://raw.githubusercontent.com/justright21-ACE/sports-ticker/main/tools/lights/setup-android.sh | bash
# Run it again any time to update the program (your saved login and bulbs are kept; add --setup to redo them).
set -e
RAW=https://raw.githubusercontent.com/justright21-ACE/sports-ticker/main/tools/lights
D="$HOME/fancave-lights"
mkdir -p "$D" "$HOME/.termux/boot"
echo "== Installing what it needs (5-10 minutes the first time)..."
yes | pkg upgrade -y -o Dpkg::Options::=--force-confnew >/dev/null 2>&1 || yes | pkg upgrade -y   # everything up to date together (a half-updated Termux breaks curl)
pkg install -y python clang make libffi openssl curl termux-tools >/dev/null
pkg install -y python-cryptography >/dev/null 2>&1 || pkg install -y rust >/dev/null
export AIOHTTP_NO_EXTENSIONS=1 MULTIDICT_NO_EXTENSIONS=1 YARL_NO_EXTENSIONS=1 FROZENLIST_NO_EXTENSIONS=1 PROPCACHE_NO_EXTENSIONS=1
pip install -q --upgrade python-kasa tzdata 2>/dev/null || pip install -q --upgrade --break-system-packages python-kasa tzdata
curl -fsSL "$RAW/fancave_lights.py" -o "$D/fancave_lights.py"
if [ ! -s "$D/lights.json" ] || [ "$1" = "--setup" ]; then
  echo "== Setup"
  python "$D/fancave_lights.py" setup < /dev/tty
fi
# the starter: keeps the tablet from sleeping the program, restarts it if it ever stops, and runs again at every power-on (Termux:Boot)
cat > "$D/start.sh" <<'START'
#!/data/data/com.termux/files/usr/bin/sh
termux-wake-lock
pkill -f "fancave_lights.py run" 2>/dev/null
cd "$HOME/fancave-lights"
[ -f lights.log ] && [ "$(wc -c < lights.log)" -gt 1000000 ] && mv lights.log lights.old.log
nohup sh -c 'while true; do python fancave_lights.py run; sleep 20; done' >> lights.log 2>&1 &
START
chmod +x "$D/start.sh"
cp "$D/start.sh" "$HOME/.termux/boot/fancave-lights"
"$D/start.sh"
sleep 4
tail -n 2 "$D/lights.log" || true
cat <<MSG

All set. The lights are watching your teams' games now (keep Termux's notification; that's what keeps it running).
  Test flash:     python ~/fancave-lights/fancave_lights.py test usc
  What it's done: tail -n 30 ~/fancave-lights/lights.log
  Stop / start:   pkill -f fancave_lights   /   ~/fancave-lights/start.sh
  Change bulbs:   run this installer again with  --setup  on the end
  Settings (TV delay, opponents, teams...): nano ~/fancave-lights/lights.json, then ~/fancave-lights/start.sh
MSG
