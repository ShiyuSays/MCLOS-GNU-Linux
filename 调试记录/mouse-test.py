"""Send tablet clicks exclusively to the MCLOS virtual machine via HMP."""
import socket,time,os,sys
os.chdir('/var/tmp/mclos-h5')
def request(s):
    with socket.socket(socket.AF_UNIX) as c:
        c.settimeout(8)
        c.connect('mclos-qemu.sock')
        c.recv(4096)
        c.sendall((s+'\n').encode())
        time.sleep(.2)
        out=c.recv(16384)
        print(out[-110:])
if len(sys.argv)==1:request('info mice')
else:
    for arg in sys.argv[1:]:
        if ',' in arg:
            x,y=map(int,arg.split(','))
            request('mouse_move %d %d'%(x*32767/479,y*32767/269))
            time.sleep(2)
            request('mouse_button 1')
            time.sleep(1.7)
            request('mouse_button 0')
        elif arg=='p':request('sendkey p 200')
        else:time.sleep(float(arg))
