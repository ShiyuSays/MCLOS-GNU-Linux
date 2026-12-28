import os
from pathlib import Path
out=Path(__file__).resolve().parent
os.chdir('/var/tmp/mclos-h5')
os.environ['OUT']=str(out)
src=Path('/var/tmp/quark13/test-lcd.py').read_text().split('    run("cat /etc/debian_version')[0]
src=src.replace('Quark-N-H5-XFCE-LCD-Desktop.img','MCLOS-H5-Atom.img').replace('mirror-root/','root/').replace('xfce-','mclos-').replace('quark-n','mclos').replace('out.parent.joinpath("首次登录.txt")','out.joinpath("维护账户.txt")')
src=src.replace('root=/dev/vda1','root=LABEL=MCLOS transparent_hugepage=never rootflags=noatime').replace("'-append',","'-drive','file=/var/tmp/quark13/mc/trial.ext4,if=none,format=raw,snapshot=on,id=f','-device','virtio-blk-device,drive=f','-append',")
src+=r'''
    run("echo "+newpass+" | sudo -S -v")
    run("cat /etc/os-release; free -m; df -h /; cat /proc/sys/vm/swappiness; systemctl --failed --no-pager; systemctl is-active NetworkManager lightdm zramswap systemd-timesyncd; loginctl list-sessions --no-pager")
    run("game(){ sudo -u player env DISPLAY=:0 XAUTHORITY=/home/player/.Xauthority XDG_RUNTIME_DIR=/run/user/1001 \"$@\"; }; game xrandr | head -4; sudo tail -20 /home/player/mclos.log; sudo tail -15 /home/player/.xsession-errors; game cat /run/user/1001/renderer; game xdotool search --onlyvisible --name MCLOS getwindowgeometry")
    run('sleep 12; game xwininfo -root -tree | head -28; ps -eo comm | grep -E "xterm|xfwm|python"; sudo tail -20 /home/player/mclos.log; sudo tail -8 /home/player/.xsession-errors; free -m')
    time.sleep(6)
    snap('home')
    run('game /usr/local/sbin/atom-mirror --preview > /tmp/home.ppm; game nmcli general permissions; systemctl is-active mclos-tune; cat /sys/block/zram0/comp_algorithm')
    if os.getenv("PLAY"):
        run("sudo mount LABEL=mctest /mnt; sudo cp -a /mnt/.minecraft /home/player/; sudo chown -R player:player /home/player; sudo umount /mnt; game touch /home/player/.mclos/1.8.9.installed; cd /tmp")
        run("game xdotool key v; sleep 2")
        snap('versions')
        run("game xdotool key Escape plus minus o; sleep 1; game xdotool key ctrl+u; game xdotool type MCLOSTest; game xdotool key Return; sleep 2")
        snap('ready')
        run("game xdotool key F12; sleep 2")
        snap('hidden')
        run("game xdotool key F12 p; sleep 3")
        for k in range(36):
            time.sleep(6)
            r=run("sudo tail -4 /home/player/mclos.log; game xdotool search --onlyvisible --name Minecraft getwindowgeometry; free -m; sudo test -s /run/user/1001/game.fps && echo FPS-UP")
            if b'FPS-UP\r\n' in r:
                time.sleep(25)
                snap('game')
                run("game xdotool keydown F11; sleep .4; game xdotool keyup F11; sleep 14; game xdotool search --onlyvisible --name Minecraft getwindowgeometry; sudo cat /run/user/1001/game.fps")
                snap('full')
                run("game xdotool keydown F12; sleep .3; game xdotool keyup F12; sleep 3")
                snap('fullhidden')
                run("game xdotool keydown F12; sleep .3; game xdotool keyup F12; sleep 3; sudo tail -12 /home/player/mclos.log")
                snap('restored')
                if os.getenv('WORLD'):
                    def click(x,y,delay=7):
                        run(f'game xdotool mousemove {x} {y}; sleep .6; game xdotool mousedown 1; sleep .35; game xdotool mouseup 1; sleep {delay}')
                    run('game xdotool keydown F11; sleep .4; game xdotool keyup F11; sleep 16')
                    click(230,131)
                    snap("single")
                    click(315,214)
                    snap("create")
                    click(240,212)
                    click(322,124)
                    click(160,126)
                    snap("flat")
                    click(157,237)
                    for j in range(40):
                        time.sleep(7)
                        reply=run('sudo tail -6 /home/player/.minecraft/instances/1.8.9/logs/latest.log; free -m; sudo cat /run/user/1001/game.fps')
                        if b'joined the game' in reply or b'logged in with entity' in reply:
                            time.sleep(25)
                            break
                        if j in (4,13,26):snap('generating')
                    else:raise RuntimeError('No player join detected, inspect VM screenshots')
                    snap('world')
                    run('game xdotool keydown F10; sleep .35; game xdotool keyup F10; sleep 6; game xdotool mousemove 95 130; sleep 2; game xdotool getmouselocation; free -m')
                    snap('paused')
                    click(236,205,9)
                    run('sudo tail -12 /home/player/.minecraft/instances/1.8.9/logs/latest.log; free -m')
                    snap('saved')
                break
            if k in (2,8):snap('loading')
    run("sudo journalctl -b -p err --no-pager | tail -25; sudo tail -20 /home/player/mclos.log; game /usr/local/sbin/atom-mirror --preview | wc -c")
finally:
    p.terminate()
    p.wait(timeout=15)
    clean=re.sub(r'\x1b\[[?0-9;]*[a-zA-Z]','',log.decode(errors='replace')).replace(password,'***').replace(newpass,'***').replace('\r','')
    (out/'qemu.log').write_text(clean)
    print(clean[-3200:])
'''
exec(src)
