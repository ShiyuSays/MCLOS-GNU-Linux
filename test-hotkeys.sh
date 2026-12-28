#!/bin/bash
set -eu
D=$(realpath "$(dirname "$0")")
cd /var/tmp/mclos-h5
mount --make-rprivate /
mount -t tmpfs -o size=32m tmpfs root/tmp
mount -t proc proc root/proc
mkdir root/tmp/player
chown 1001:1001 root/tmp/player
export DISPLAY=:189
Xvfb :189 -screen 0 480x270x24 -nolisten tcp -ac > xvfb.log 2>&1 &
x=$!
trap 'kill "$x" || :' EXIT
sleep 1
stdbuf -oL xev -name MCTest -event keyboard > keys.log 2>&1 &
ev=$!
sleep 2
xwininfo -root -tree
xdotool search --sync --name MCTest windowfocus
chroot --userspec=1001:1001 root env DISPLAY=:189 XDG_RUNTIME_DIR=/tmp/player HOME=/tmp/player python3 -B /opt/mclos/hud.py > hud.log 2>&1 &
app=$!
trap 'kill "$app" "$ev" "$x" 2>/dev/null || :' EXIT
echo '10' > root/tmp/player/game.fps
for i in {1..45}; do
    xwininfo -root -tree | grep '480x2[1-9]' && break
    sleep 1
done
xwininfo -root -tree
kill -0 "$app" || { cat hud.log; exit 1; }
xdotool keydown F10; sleep 1; xdotool keyup F10; sleep 1
xdotool keydown F12; sleep 1; xdotool keyup F12; sleep 1
ls -lA root/tmp/player/.mclos/
grep 'keysym' keys.log
grep -q 'Escape' keys.log
test -e root/tmp/player/.mclos/hide
echo 'PASS F10 generated Escape, F12 disabled HUD (ARM64 Xvfb)'
