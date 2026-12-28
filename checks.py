"""Host-only checks. Uses temporary directories. No client, game assets, or credentials downloaded."""
import tempfile,os,threading,json,hashlib,sys
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
tmp=tempfile.TemporaryDirectory()
os.environ['HOME']=tmp.name
import game as g,download as d,zone
v=d.catalog()
assert len(v)==len(json.loads((d.BASE/'manifest.json').read_bytes())['versions'])
print('Catalog IDs',len(v),sorted(set(entry['type'] for entry in v.values())))
assert zone.zone({'timezone':{'id':'Asia/Shanghai'}})=='Asia/Shanghai'
for s in ['../../etc/shadow','/etc/timezone','Foo/Bar']:
    try:zone.zone({'timezone':{'id':s}})
    except ValueError:continue
    raise AssertionError(s)
print('Timezone validation OK')
barrier=threading.Barrier(32,timeout=12)
tids=set()
cancel=threading.Event()
class Response:
    status=200
    def stream(self,n):
        tids.add(threading.get_ident())
        barrier.wait()
        yield b'abc'
    def close(self):pass
    def release_conn(self):pass
file={'size':3,'url':'https://resources.download.minecraft.net/test','sha1':hashlib.sha1(b'abc').hexdigest()}
jobs=[(file,d.DATA/f'chunk{i}') for i in range(64)]
with patch.object(d.http,'request',return_value=Response()) as fake:
    d.batch(jobs,cancel,lambda x:None)
    d.batch(jobs,cancel,lambda x:None)
    assert fake.call_count==64 and len(tids)==32 and all(p.read_bytes()==b'abc' for a,p in jobs)
print('32 concurrent worker threads, SHA-1, 64 files, warm cache OK')
with patch.object(g.sp,'run',return_value=SimpleNamespace(returncode=0)) as cmd:
    g.connect('Hotspot','not-a-real-key')
    assert 'not-a-real-key' not in cmd.call_args.args[0]
    assert cmd.call_args.kwargs['input']=='not-a-real-key\n'
print('Wi-Fi stdin OK')
with patch.object(g.sp,'run',side_effect=[None,SimpleNamespace(stdout='wifi\n'),SimpleNamespace(stdout='85:WPA2:MC\\:A\n60:--:free\n')]):
    assert g.networks()==[('MC:A',('85',True)),('free',('60',False))]
print('Wi-Fi scan parsing OK')
with patch.object(g.sp,'Popen') as run:
    p=run.return_value.__enter__.return_value
    p.stdout=['auth_device_code\thttps://example.invalid\tTEST\n','auth_account_authenticated\tid\tMockUser\n']
    p.wait.return_value=0
    codes=[]
    assert g.execute(['auth','login'],cancel,codes.append)=='MockUser' and codes==['https://example.invalid\nTEST']
print('Mock Microsoft device flow OK')
if '--network' in sys.argv:
    v=d.refresh()
    print('HTTPS catalog',len(v))
    for ver in ['1.8.9','1.7.10','1.12.2','1.16.5','1.21.1',next(iter(v)),list(v)[-1]]:
        entry=v[ver]
        p=d.version_dir(ver)/(ver+'.json')
        d.fetch((entry,p),cancel)
        meta=json.loads(p.read_bytes())
        libs=list(d.tasks(meta,{'objects':{}}))
        for a,path in libs:d.check(a['url'])
        args=g.launch(ver,384,'Test',False,True)
        assert '--dry' in args and any('-Xmx384m' in i for i in args)
        print('HTTPS metadata',ver,len(libs),'Java',meta.get('javaVersion',{}).get('majorVersion'),'LWJGL3','--fix-lwjgl' in args)
