#!/bin/bash
set -euo pipefail
D=$(realpath "$(dirname "$0")")
bash "$D/setup.sh"
cd /var/tmp/mclos-h5
img=MCLOS-H5-Atom.img
if findmnt -rn -o TARGET | grep -F "$PWD/root/"; then exit 1; fi
truncate -s 0 mc.ext4
mkfs.ext4 -q -F -b 4096 -m 1 -O ^64bit,^metadata_csum,^orphan_file -L MCLOS -d root mc.ext4 2032M
e2fsck -fn mc.ext4
truncate -s 0 "$img"
truncate -s 2048M "$img"
printf 'label: dos\nstart=32768,type=83,bootable\n' | sfdisk "$img"
u="$D/u-boot-sunxi-with-spl.bin"
dd if="$u" of="$img" bs=8192 seek=1 conv=notrunc status=none
dd if=mc.ext4 of="$img" bs=1M seek=16 conv=notrunc,sparse status=none
sfdisk -V "$img"
cmp -n "$(stat -c %s "$u")" -i 8192:0 "$img" "$u"
cmp -i 16777216:0 "$img" mc.ext4
if [[ $* == *export* ]]; then
 sha256sum "$img" > "$img.sha256"
 cp "$img" "$img.sha256" "$D/"
 cd "$D"
 sha256sum -c "$img.sha256"
fi
