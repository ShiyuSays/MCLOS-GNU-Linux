#!/bin/bash
# Run with unshare -m. The temporary player's game cache exists only in a private mount.
set -euo pipefail
cd /var/tmp/mclos-h5
mount --make-rprivate /
mount -t tmpfs -o size=160m tmpfs root/home/player
mount -t tmpfs -o size=32m tmpfs root/tmp
mount -t proc proc root/proc
cp -a /var/tmp/quark13/mc/fixture/.minecraft root/home/player/
chown -R 1001:1001 root/home/player
chroot --userspec=1001:1001 root env HOME=/home/player PYTHONPATH=/opt/mclos python3 -B - <<'PY'
import game as g,download as d,threading
ver='1.8.9'
meta=d.version_dir(ver)/(ver+'.json')
entry={'id':ver,'sha1':d.digest(meta),'url':'https://piston-meta.mojang.com/unused'}
assert not g.installed(ver)
g.run(entry,384,'Player',False,True,threading.Event(),lambda _:None)
assert g.installed(ver)
print('PASS cached installer on ARM64 with local 1.8.9 fixture (empty assets index)')
PY
