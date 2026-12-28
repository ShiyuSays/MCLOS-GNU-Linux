"""Send an xdotool action to our private MCLOS test serial console during test.py."""
import sys,os,time
from pathlib import Path
base=Path('/var/tmp/mclos-h5')
def ourvm(pid):
    try:
        args=(pid/'cmdline').read_bytes().split(b'\0')
        return (pid/'cwd').resolve()==base and args[0]==b'qemu-system-aarch64' and b'unix:mclos-qemu.sock,server=on,wait=off' in args and b'file=MCLOS-H5-Atom.img,if=none,format=raw,snapshot=on,id=d' in args
    except OSError:return False
pid,=[p for p in Path('/proc').glob('[0-9]*') if ourvm(p)]
assert (pid/'fd/0').readlink().as_posix().startswith('pipe:[')
cmd="sudo tail -6 /home/player/.minecraft/instances/1.8.9/logs/latest.log; free -m; sudo cat /run/user/1001/game.fps; echo Q-$(echo DONE)"
if len(sys.argv)>1:
    x,y=map(int,sys.argv[1:])
    assert 0<=x<480 and 0<=y<270
    cmd=f'game xdotool mousemove {x} {y} click 1'
with (pid/'fd/0').open('wb',buffering=0) as f:f.write((cmd+'\n').encode())