#!/bin/bash
set -euo pipefail
D=$(realpath "$(dirname "$0")")
cd /var/tmp/mclos-h5
img=MCLOS-H5-Atom.img
cmp -i 16777216:0 "$img" mc.ext4
sha256sum "$img" >"$img.sha256"
cp "$img" "$img.sha256" "$D/"
cd "$D"
sha256sum -c "$img.sha256"
python3 verify.py | tee verify.txt
