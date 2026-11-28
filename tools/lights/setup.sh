#!/bin/bash
# FanCave lights: install on the Pixelbook's Linux (or any Debian / Ubuntu box) and start it in the background.
#   curl -fsSL https://raw.githubusercontent.com/justright21-ACE/sports-ticker/main/tools/lights/setup.sh | bash
# Run it again any time to update the program (your saved login and bulbs are kept).
set -e
RAW=https://raw.githubusercontent.com/justright21-ACE/sports-ticker/main/tools/lights
D="$HOME/fancave-lights"
mkdir -p "$D"
if ! python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)'; then
  echo "This Linux is too old (Python $(python3 -V 2>&1 | cut -d' ' -f2); 3.11 or newer is needed)."
  echo "On the Chromebook: Settings > Advanced > Developers > Linux development environment > Upgrade, then run this again."
  exit 1
fi
echo "== Installing what it needs (a minute or two)..."
sudo apt-get update -qq
sudo apt-get install -y -qq python3-venv tzdata curl >/dev/null
[ -x "$D/venv/bin/python" ] || python3 -m venv "$D/venv"
"$D/venv/bin/pip" install -q --upgrade pip python-kasa
curl -fsSL "$RAW/fancave_lights.py" -o "$D/fancave_lights.py"
if [ ! -s "$D/lights.json" ] || [ "$1" = "--setup" ]; then
  echo "== Setup"
  "$D/venv/bin/python" "$D/fancave_lights.py" setup < /dev/tty
fi
echo "== Starting it in the background (and every time Linux starts)"
sudo tee /etc/systemd/system/fancave-lights.service >/dev/null <<UNIT
[Unit]
Description=FanCave lights (Kasa bulbs flash on scores)
After=network-online.target
Wants=network-online.target

[Service]
User=$USER
ExecStart=$D/venv/bin/python $D/fancave_lights.py run
Restart=always
RestartSec=20

[Install]
WantedBy=multi-user.target
UNIT
sudo systemctl daemon-reload
sudo systemctl enable --now fancave-lights >/dev/null 2>&1
sudo systemctl restart fancave-lights
sleep 3
systemctl --no-pager --lines=4 status fancave-lights | sed -n '1,3p;/watching/p'
cat <<MSG

All set. The lights are watching your teams' games now.
  Test flash:     ~/fancave-lights/venv/bin/python ~/fancave-lights/fancave_lights.py test usc
  What it's done: journalctl -u fancave-lights -n 30
  Pause / resume: sudo systemctl stop fancave-lights   /   sudo systemctl start fancave-lights
  Change bulbs:   run this installer again with  --setup  on the end
  Settings (TV delay, opponents, teams...): nano ~/fancave-lights/lights.json, then sudo systemctl restart fancave-lights
MSG
