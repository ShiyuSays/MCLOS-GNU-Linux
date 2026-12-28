#!/bin/sh
umask 077
export LANG=C.UTF-8 LC_ALL=C.UTF-8 NO_AT_BRIDGE=1
cd /opt/mclos
exec >>"$HOME/mclos.log" 2>&1
xset s off
xset -dpms 2>/dev/null || :
if ! xrandr --query | grep -q ' connected'; then xrandr --fb 480x270; fi
xfwm4 --compositor=off --replace &
for n in $(seq 1 40); do
    xprop -root _NET_SUPPORTED 2>/dev/null | grep -q _NET_WM_STATE_FULLSCREEN && break
    sleep .25
done
glxinfo -B 2>/dev/null | grep 'OpenGL renderer' >"$XDG_RUNTIME_DIR/renderer" &
exec xterm -geometry 48x14+0+0 -fullscreen -b 0 -bd '#101820' -bg '#101820' -fg '#e8eeee' -fa 'DejaVu Sans Mono' -fw 'WenQuanYi Micro Hei Mono' -fs 12 -u8 -xrm 'XTerm*allowTitleOps:false' -xrm 'XTerm*allowWindowOps:false' -xrm 'XTerm*scrollBar:false' -tn xterm-256color -T MCLOS -e /bin/sh /opt/mclos/console.sh
