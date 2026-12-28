#!/bin/bash
set -euo pipefail
D=$(realpath "$(dirname "$0")")
B=/var/tmp/mclos-h5
mkdir -p "$B"
cd "$B"
if [ ! -d root ]; then python3 "$D/assemble.py"; fi
R=$PWD/root
Q=/var/tmp/quark13
sed '/^int main(/,$d' "$D/panel.c" > base.c
L=$R/usr/lib/aarch64-linux-gnu
aarch64-linux-gnu-gcc -O3 -mcpu=cortex-a53 -Wall -Wextra -Werror -I "$Q/lcd-includes/usr/include" -I . -I "$D" "$D/mirror.c" -Wl,-rpath-link,"$L" -L"$L" -l:libX11.so.6 -l:libXfixes.so.3 -s -o root/usr/local/sbin/atom-mirror
python3 - "$D" <<'PY'
import zipfile,sys,pathlib
d=pathlib.Path(sys.argv[1])
with zipfile.ZipFile('root/opt/mclos/panel.jar','w') as z:
 z.writestr('META-INF/MANIFEST.MF','Manifest-Version: 1.0\nPremain-Class: mclos.Panel\n\n')
 for f in (d/'classes/mclos').glob('Panel*.class'):z.write(f,'mclos/'+f.name)
PY
install -m644 "$D"/{console.sh,manifest.json,components.txt,launcher.py,game.py,download.py,hud.py,zone.py} root/opt/mclos/
install -m755 "$D/session.sh" root/usr/local/bin/mclos-session
install -m755 "$D/tune.sh" root/usr/local/sbin/mclos-tune
cat >root/usr/lib/os-release <<'EOF'
NAME="MCLOS"
PRETTY_NAME="MCLOS 1.0 GNU/Linux (Quark-N H5)"
ID=mclos
VERSION_ID=1.0
VERSION="1.0"
EOF
ln -sfn ../usr/lib/os-release root/etc/os-release
echo mclos >root/etc/hostname
sed -i 's/quark-n/mclos/g' root/etc/hosts
printf 'MCLOS 1.0 GNU/Linux \\m \\l\n' >root/etc/issue
echo 'MCLOS / Quark-N H5 + Atom' >root/etc/motd
if [ ! -e "$D/维护账户.txt" ]; then
 (umask 077; printf 'quark\n%s\n' "$(openssl rand -hex 10)" >"$D/维护账户.txt")
fi
printf 'quark:%s\n' "$(sed -n 2p "$D/维护账户.txt")" | chroot root chpasswd
chroot root chage -d 0 quark
cp -p root/etc/shadow root/etc/shadow-
ln -sfn /usr/bin/xterm root/etc/alternatives/x-terminal-emulator
cat > root/etc/lightdm/lightdm.conf.d/90-mclos.conf <<'EOF'
[LightDM]
logind-check-graphical=true
[Seat:*]
autologin-user=player
autologin-user-timeout=0
autologin-session=mclos
user-session=mclos
allow-guest=false
greeter-hide-users=true
greeter-show-manual-login=true
EOF
cat >root/usr/share/xsessions/mclos.desktop <<'EOF'
[Desktop Entry]
Name=MCLOS
Type=Application
Exec=/usr/local/bin/mclos-session
EOF
cat >root/etc/systemd/system/mclos.target <<'EOF'
[Unit]
Description=MCLOS console and game runtime
Requires=multi-user.target
Wants=display-manager.service mclos-tune.service
After=multi-user.target display-manager.service
AllowIsolate=yes
EOF
ln -sfn /etc/systemd/system/mclos.target root/etc/systemd/system/default.target
cat >root/etc/systemd/system/mclos-tune.service <<'EOF'
[Unit]
Description=H5 memory and storage policy
After=systemd-modules-load.service local-fs.target
[Service]
Type=oneshot
ExecStart=/usr/local/sbin/mclos-tune
RemainAfterExit=yes
EOF
cat >root/etc/sysctl.d/90-mclos.conf <<'EOF'
vm.swappiness=110
vm.page-cluster=0
vm.dirty_background_bytes=4194304
vm.dirty_bytes=16777216
vm.watermark_scale_factor=30
vm.vfs_cache_pressure=80
EOF
printf 'ALGO=lz4\nPERCENT=50\nPRIORITY=100\n' >root/etc/default/zramswap
printf 'lima\nsun4i-drm\nrtw88_8821cu\nusbhid\nhid_generic\n' >root/etc/modules-load.d/mclos.conf
echo 'options rtw88_core disable_lps_deep=Y' >root/etc/modprobe.d/mclos.conf
printf '[connection]\nwifi.powersave=2\n[device]\nwifi.scan-rand-mac-address=no\n' >root/etc/NetworkManager/conf.d/90-game.conf
mkdir -p root/etc/{systemd/timesyncd.conf.d,NetworkManager/dispatcher.d}
printf '[Time]\nNTP=ntp.aliyun.com time.cloudflare.com pool.ntp.org\n' >root/etc/systemd/timesyncd.conf.d/90-mclos.conf
cat >root/etc/NetworkManager/dispatcher.d/90-mclos <<'EOF'
#!/bin/sh
case "$2" in
 up|dhcp4-change|connectivity-change)
 systemctl --no-block start mclos-zone.service ;;
esac
EOF
chmod 755 root/etc/NetworkManager/dispatcher.d/90-mclos
cat >root/etc/systemd/system/mclos-zone.service <<'EOF'
[Unit]
Description=Select local time zone by public IP
After=NetworkManager.service systemd-timesyncd.service
[Service]
Type=oneshot
ExecStart=/usr/bin/python3 -B /opt/mclos/zone.py
TimeoutStartSec=100
NoNewPrivileges=yes
ProtectHome=yes
PrivateTmp=yes
EOF
ln -sfn /usr/share/zoneinfo/Asia/Shanghai root/etc/localtime
echo Asia/Shanghai >root/etc/timezone
sed -e 's/loglevel=7/loglevel=3 quiet consoleblank=0 transparent_hugepage=never rootflags=noatime/' -e 's/Atom:/MCLOS:/g' "$Q/mc/root/boot/boot.cmd" >root/boot/boot.cmd
mkimage -A arm64 -O linux -T script -C none -n 'MCLOS H5' -d root/boot/boot.cmd root/boot/boot.scr
find root -maxdepth 1 -type f \( -name 'hs_err_pid*.log' -o -name 'core.*' \) -delete
for n in apt-daily apt-daily-upgrade dpkg-db-backup; do
 f="root/etc/systemd/system/timers.target.wants/$n.timer"
 if [ -L "$f" ]; then unlink "$f"; fi
done
test ! -s root/etc/machine-id
test ! -e root/var/lib/quark-expanded
test -z "$(ls -A root/etc/NetworkManager/system-connections)"
test -z "$(ls -A root/tmp)"
test ! -e root/home/player/.minecraft
test -s root/usr/lib/modules/*/kernel/drivers/gpu/drm/lima/lima.ko.xz
test -s root/usr/lib/firmware/rtw88/rtw8821c_fw.bin
test -s root/usr/lib/modules/*/kernel/drivers/net/wireless/realtek/rtw88/rtw88_8821cu.ko.xz
test -s root/usr/lib/aarch64-linux-gnu/dri/lima_dri.so
test "$(fdtget root/boot/*.dtb /soc/gpu@1e80000 status)" = okay
test -s root/etc/ssl/certs/java/cacerts
chroot root portablemc -V
du -sh root
