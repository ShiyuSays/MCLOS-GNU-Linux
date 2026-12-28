"""Assemble the MCLOS runtime from selected preconfigured ARM64 components."""
from pathlib import Path
import re,os,subprocess as sp
here=Path(__file__).resolve().parent
src=Path('/var/tmp/quark13/mc/root')
dst=Path('/var/tmp/mclos-h5/root')
dst.mkdir(exist_ok=False)
os.chdir(src)
exclude=r'apt|libapt-pkg.*|dpkg|debian-archive-keyring|debconf|openssh-.*|xfce4.*|xfdesktop.*|thunar.*|tigervnc.*|mousepad|neofetch|network-manager-applet|nm-connection-editor|gvfs.*|lxsession-data|lxpolkit|exo-utils|gnupg.*|dirmngr|gpg.*|initramfs-tools.*|u-boot-tools'
drop=set()
records=[]
for line in sp.check_output(['chroot','.', 'dpkg-query','-W'],text=True).splitlines():
    name=line.split()[0]
    if re.fullmatch(exclude,name.split(':')[0]):
        listing=Path('var/lib/dpkg/info/'+name+'.list')
        if listing.exists(): drop.update(x.lstrip('/') for x in listing.read_text().splitlines())
    else: records.append(line)
omit=re.compile(r'^(?:root|run|home|tmp|repo|opt|dev|etc/(?:apt|dpkg|ssh|debian_version|lightdm/lightdm.conf.d|os-release|motd)|var/(?:lib/(?:apt|dpkg|ucf)|cache/(?:debconf|apt))|usr/(?:local|share/xsessions)|etc/systemd/system/(?:ssh.*|quark-keys.service))(?:/|$)')
paths=[]
for parent,ds,files in os.walk('.',topdown=True):
    for name in ds.copy()+files:
        p=Path(parent)/name
        directory=name in ds and not p.is_symlink()
        if omit.search(str(p)) or (not directory and str(p) in drop):
            if directory: ds.remove(name)
            continue
        paths.append(os.fsencode(p)+b'\0')
sp.run(['tar','--no-recursion','-cf','/var/tmp/mclos-h5/components.tar','--null','-T','-'],input=b''.join(paths),check=True)
sp.run(['tar','-xf','/var/tmp/mclos-h5/components.tar','-C',dst],check=True)
Path('/var/tmp/mclos-h5/components.tar').unlink()
(here/'components.txt').write_text('\n'.join(records)+'\n')
for d in ['run','tmp','root','home','etc/lightdm/lightdm.conf.d','usr/local/bin','usr/local/sbin','usr/share/xsessions','opt/mclos','var/lib/mclos']:
    (dst/d).mkdir(exist_ok=True,parents=True)
(dst/'root').chmod(0o700)
(dst/'tmp').chmod(0o1777)
for u in ('quark','player'):
    d=dst/'home'/u
    sp.run(['cp','-a','etc/skel',d],check=True)
    sp.run(['chroot',dst,'chown','-R',u+':'+u,'/home/'+u],check=True)
    d.chmod(0o700)
for file in ['dev','usr/local/bin/portablemc','usr/local/sbin/atom-mirror-start','usr/local/sbin/quark-grow-root','opt/quarkmc/lib','opt/quarkmc/lwjgl-test.jar']:
    sp.run(['cp','-a',file,dst/file.replace('quarkmc','mclos')],check=True)
print('MCLOS',len(records),'components',len(paths),'paths')

