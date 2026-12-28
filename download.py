"""MCLOS content-addressed Minecraft Java installer. No account or game files in the image."""
import hashlib,json,os,re,threading,time
import concurrent.futures as cf
from pathlib import Path
from urllib.parse import urlsplit
import urllib3
os.umask(0o077)
BASE=Path(__file__).resolve().parent
DATA=Path.home()/'.minecraft'
CONF=Path.home()/'.mclos'
for d in (DATA,CONF):d.mkdir(exist_ok=True)
CACHE=CONF/'manifest.json'
URL='https://piston-meta.mojang.com/mc/game/version_manifest_v2.json'
THREADS=32
http=urllib3.PoolManager(num_pools=12,maxsize=THREADS,block=True,cert_reqs='CERT_REQUIRED',ca_certs='/etc/ssl/certs/ca-certificates.crt',timeout=urllib3.Timeout(connect=7,read=18),retries=False)
def check(url):
    u=urlsplit(url)
    if u.scheme!='https' or not u.hostname or not u.hostname.endswith(('.mojang.com','.minecraft.net')):raise ValueError('非官方资源地址')
def entries(m):
    return {v['id']:v for v in m['versions'] if re.fullmatch('[A-Za-z0-9][A-Za-z0-9. +_-]{0,94}',v['id']) and '..' not in v['id']}
def catalog():
    try:return entries(json.loads(CACHE.read_bytes()))
    except Exception:return entries(json.loads((BASE/'manifest.json').read_bytes()))
def refresh():
    r=http.request('GET',URL,redirect=False)
    if r.status!=200:raise ValueError('清单请求失败')
    versions=entries(json.loads(r.data))
    if '1.8.9' not in versions:raise ValueError('清单不完整')
    tmp=CACHE.with_suffix('.new')
    tmp.write_bytes(r.data);tmp.replace(CACHE)
    return versions
def marker(ver):return CONF/(ver+'.installed')
def version_dir(ver):return DATA/'versions'/ver
def installed(ver):
    return marker(ver).exists() and all((version_dir(ver)/(ver+e)).is_file() for e in ('.jar','.json'))
def digest(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha1').hexdigest()
def fetch(item,cancel):
    a,p=item
    sha=a['sha1']
    if not re.fullmatch('[a-f0-9]{40}',sha) or not p.resolve().is_relative_to(DATA.resolve()):raise ValueError('资源信息有误')
    if cancel.is_set():raise InterruptedError()
    if p.is_file() and digest(p)==sha:return
    p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_suffix(p.suffix+'.part')
    check(a['url'])
    for attempt in range(3):
        if cancel.is_set():raise InterruptedError()
        try:
            r=http.request('GET',a['url'],preload_content=False,redirect=False)
            try:
                if r.status!=200:raise OSError('HTTP '+str(r.status))
                h=hashlib.sha1()
                with tmp.open('wb') as f:
                    for buf in r.stream(65536):
                        if cancel.is_set():raise InterruptedError()
                        f.write(buf);h.update(buf)
                if h.hexdigest()!=sha:raise OSError('checksum')
                tmp.replace(p)
                return
            finally:
                r.close();r.release_conn()
        except InterruptedError:raise
        except (OSError,urllib3.exceptions.HTTPError) as e:
            if attempt==2:raise ValueError('下载失败 '+p.name[:18]) from e
            cancel.wait(.45*(attempt+1))
        finally:tmp.unlink(missing_ok=True)
def linux(lib):
    allow='rules' not in lib
    for rule in lib.get('rules',[]):
        osrule=rule.get('os',{})
        if osrule.get('name','linux')=='linux' and osrule.get('arch','aarch64') in ('arm64','aarch64') and not rule.get('features'):
            allow=rule['action']=='allow'
    return allow
def tasks(meta,idx):
    ver=meta['id']
    yield meta['downloads']['client'],version_dir(ver)/(ver+'.jar')
    for lib in meta['libraries']:
        if not linux(lib):continue
        d=lib.get('downloads',{})
        a=d.get('artifact')
        if a and a.get('url'):yield a,DATA/'libraries'/a['path']
    log=meta.get('logging',{}).get('client',{}).get('file')
    if log:yield log,DATA/'assets/log_configs'/log['id']
    for a in idx['objects'].values():
        h=a['hash'];name=h[:2]+'/'+h
        yield dict(url='https://resources.download.minecraft.net/'+name,sha1=h,size=a['size']),DATA/'assets/objects'/name
def batch(jobs,cancel,progress):
    # Bounded queue keeps memory stable even for large resource indices.
    todo={p:a for a,p in jobs}
    total=sum(a.get('size',0) for a in todo.values())
    size=done=0
    def submit(pool):
        p,a=todo.popitem()
        return pool.submit(fetch,(a,p),cancel),a.get('size',0)
    with cf.ThreadPoolExecutor(max_workers=THREADS) as pool:
        inflight=dict(submit(pool) for _ in range(min(THREADS,len(todo))))
        try:
            while inflight:
                finished,_=cf.wait(inflight,return_when=cf.FIRST_COMPLETED)
                for f in finished:
                    f.result()
                    done+=1;size+=inflight.pop(f)
                    if todo:
                        task,n=submit(pool);inflight[task]=n
                progress(f'{size/1048576:.1f}/{total/1048576:.1f} MB  {done}/{done+len(todo)+len(inflight)}')
        except BaseException:
            for f in inflight:f.cancel()
            raise
def install(entry,cancel,progress):
    ver=entry['id']
    if ver not in entries({'versions':[entry]}):raise ValueError('无效版本')
    vd=version_dir(ver)
    meta_path=vd/(ver+'.json')
    fetch((entry,meta_path),cancel)
    meta=json.loads(meta_path.read_bytes())
    if meta['id']!=ver:raise ValueError('版本信息不一致')
    idx=meta['assetIndex']
    path=DATA/'assets/indexes'/(idx['id']+'.json')
    fetch((idx,path),cancel)
    batch(tasks(meta,json.loads(path.read_bytes())),cancel,progress)
    return meta
