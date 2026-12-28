import time, json, subprocess, urllib.request, re
from pathlib import Path
def zone(data):
    z=data['timezone']['id']
    if not re.fullmatch(r'[A-Za-z0-9_+-]+(?:/[A-Za-z0-9_+-]+){1,2}',z):raise ValueError()
    if not (Path('/usr/share/zoneinfo')/z).is_file():raise ValueError()
    return z
if __name__=='__main__':
    flag=Path('/run/mclos-zone')
    if flag.exists() and 0<=time.time()-flag.stat().st_mtime<600:quit()
    for delay in [2,8,16,25]:
        time.sleep(delay)
        try:
            with urllib.request.urlopen('https://ipwho.is/?fields=success,timezone',timeout=8) as r:
                z=zone(json.loads(r.read(32768)))
            subprocess.run(['timedatectl','set-timezone',z],check=True,timeout=6)
            flag.write_text(z)
            break
        except Exception:pass
    else:print('IP zone lookup unavailable. Keeping local timezone.')
