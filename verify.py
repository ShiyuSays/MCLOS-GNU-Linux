import struct, pathlib as pl, subprocess as sp, hashlib
base=pl.Path(__file__).resolve().parent
work=pl.Path('/var/tmp/mclos-h5')
image=base/'MCLOS-H5-Atom.img'
assert image.stat().st_size==2147483648
def cmd(*args):return sp.check_output(args,stderr=sp.DEVNULL,text=True).strip()
with image.open('rb') as f:
    mbr=f.read(512)
    assert mbr[510:]==b'\x55\xaa'
    assert mbr[446]==128 and mbr[450]==0x83
    assert struct.unpack_from('<II',mbr,454)==(32768,4161536)
    u=(base/'u-boot-sunxi-with-spl.bin').read_bytes()
    f.seek(8192)
    assert f.read(len(u))==u and u[4:12]==b'eGON.BT0'
    crc,size=struct.unpack_from('<II',u,12)
    assert sum(struct.unpack('<%dI'%(size//4),u[:12]+struct.pack('<I',0x5f0a6c39)+u[16:size]))&0xffffffff==crc
    assert u[32768:32772]==bytes.fromhex('d00dfeed')
    print('PASS MBR, 16 MiB partition offset, eGON SPL checksum, FIT and board U-Boot')
    f.seek(16777216+1024+56)
    assert f.read(2)==b'\x53\xef'
    print('PASS ext4 magic')
fs=work/'mc.ext4'
for rel in ['/boot/boot.scr','/boot/sun50i-h5-quark-n-atom.dtb','/opt/mclos/panel.jar','/opt/mclos/lib/liblwjgl.so','/usr/local/bin/portablemc','/usr/local/sbin/atom-mirror','/usr/lib/firmware/rtw88/rtw8821c_fw.bin','/etc/ssl/certs/java/cacerts','/usr/local/bin/mclos-session','/etc/systemd/system/mclos.target','/etc/sysctl.d/90-mclos.conf','/usr/lib/aarch64-linux-gnu/dri/lima_dri.so','/opt/mclos/game.py','/opt/mclos/launcher.py']:
    assert 'Inode:' in cmd('debugfs','-R','stat '+rel,fs)
    print('PASS',rel)
for rel in ['/home/player/.minecraft','/home/player/.mclos','/root/.minecraft','/var/lib/quark-expanded','/tmp/test-home','/var/lib/dpkg/status','/usr/bin/apt','/usr/bin/xfce4-session','/etc/debian_version']:
    assert not cmd('debugfs','-R','stat '+rel,fs)
print('PASS clean player profile / no fixture / no expansion marker')
for name in ['launcher.py','game.py','download.py','hud.py','zone.py','manifest.json','components.txt']:
    assert cmd('debugfs','-R','cat /opt/mclos/'+name,fs)==(base/name).read_text().strip()
print('PASS matching launcher source')
print('SHA256', (base/(image.name+'.sha256')).read_text().strip())
