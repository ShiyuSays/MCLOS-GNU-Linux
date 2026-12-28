"""Simulate writing to a larger blank card. No physical devices used."""
from pathlib import Path
import os,subprocess as sp,tempfile
out=Path(__file__).resolve().parent
os.chdir('/var/tmp/mclos-h5')
os.environ['OUT']=str(out)
src=Path('/var/tmp/quark13/test-lcd.py').read_text().split('    run("cat /etc/debian_version')[0]
src=src.replace('Quark-N-H5-XFCE-LCD-Desktop.img','card.img').replace('mirror-root/','root/').replace('xfce-','card-').replace('quark-n','mclos').replace('out.parent.joinpath("首次登录.txt")','out.joinpath("维护账户.txt")').replace("lcd-progress.log","card-progress.log")
src+=r'''
    run("echo "+newpass+" | sudo -S -v")
    run("df -h /; lsblk; sudo journalctl -b -u quark-grow --no-pager; sudo test -e /var/lib/quark-expanded && echo EXPANDED")
    run("for i in {1..50}; do pgrep -x xterm && break; sleep 1; done; sleep 6; loginctl list-sessions --no-pager; systemctl --failed --no-pager; loginctl show-session $(loginctl list-sessions --no-legend | awk '/seat0/{print $1;exit}') -p Active -p State")
    run('pid=$(pgrep -x xterm | head -1); test -n "$pid" && for a in NetworkManager.wifi.scan NetworkManager.enable-disable-wifi NetworkManager.network-control NetworkManager.settings.modify.own login1.power-off login1.reboot; do sudo pkcheck --process "$pid" --action-id org.freedesktop.$a && echo "ALLOWED $a" || echo "CHECK $a"; done')
    run('game(){ sudo -u player env DISPLAY=:0 XAUTHORITY=/home/player/.Xauthority XDG_RUNTIME_DIR=/run/user/1001 "$@"; }; game xdotool key w; sleep 5')
    snap('wifi')
    run('game xdotool key Escape s; sleep 2')
    snap('power')
    run('game xdotool key Escape v slash; sleep 1; game xdotool type 1.12.2; game xdotool key Return; sleep 2')
    snap('search')
finally:
    p.terminate()
    p.wait(timeout=15)
    clean=re.sub(r'\x1b\[[?0-9;]*[a-zA-Z]','',log.decode(errors='replace')).replace(password,'***').replace(newpass,'***').replace('\r','')
    (out/'card.log').write_text(clean)
    print(clean[-3300:])
'''
with tempfile.TemporaryDirectory(dir=os.getcwd()) as td:
    card=Path(td)/'card.img'
    sp.run(['cp','--sparse=always','MCLOS-H5-Atom.img',card],check=True)
    with card.open('r+b') as f:f.truncate(8*1024**3)
    exec(src.replace("Path('card.img')",'card'))
