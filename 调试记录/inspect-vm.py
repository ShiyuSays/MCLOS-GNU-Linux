import socket,time,os,subprocess as sp
from pathlib import Path
output=Path(__file__).resolve().parent/'vm.png'
os.chdir('/var/tmp/mclos-h5')
with socket.socket(socket.AF_UNIX) as c:
    c.settimeout(8)
    c.connect('mclos-qemu.sock')
    c.recv(4096)
    c.sendall(b'screendump live.ppm\n')
    time.sleep(.7)
    c.recv(16384)
sp.run(['convert','live.ppm',str(output)],check=True)
