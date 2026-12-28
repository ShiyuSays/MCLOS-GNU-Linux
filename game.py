import os, re, subprocess as sp, time, uuid, hashlib,json,threading,shutil
from pathlib import Path
from download import BASE,DATA,CONF,marker,installed,version_dir,install
AUTH=CONF/'microsoft.json'
RUNTIME=Path(os.getenv('XDG_RUNTIME_DIR',str(CONF)))
FPS=RUNTIME/'game.fps'
HIDE=CONF/'hide'
PMC=['portablemc','--main-dir',str(DATA),'--msa-db-file',str(AUTH),'--output','machine']
RAM=[256,320,384,448,512]
def launch(ver,ram,name,online,download):
    if not re.fullmatch('[A-Za-z0-9][A-Za-z0-9. +_-]{0,94}',ver) or '..' in ver or ram not in RAM or not re.fullmatch('[a-zA-Z0-9_]{1,16}',name):
        raise ValueError('请检查版本、内存或玩家名')
    meta=json.loads((version_dir(ver)/(ver+'.json')).read_bytes())
    major=meta.get('javaVersion',{}).get('majorVersion',8)
    if major>21 and not download:raise ValueError(f'此版本需要 Java {major}，内置为 21')
    modern=any(a['name'].startswith('org.lwjgl:') for a in meta['libraries'])
    instance=DATA/'instances'/ver
    instance.mkdir(exist_ok=True,parents=True)
    opts=instance/'options.txt'
    if not opts.exists():
        opts.write_text('renderDistance:2\nsimulationDistance:5\nfancyGraphics:false\nao:0\nparticles:2\nclouds:false\nrenderClouds:false\nmaxFps:30\nenableVsync:false\nmipmapLevels:0\nuseVbo:true\nguiScale:1\nfullscreen:false\nentityShadows:false\nsoundCategory_music:0.0\n')
    args=PMC+['start',ver,'--fetch-exclude-all','--mc-dir',str(instance),'--jvm','/usr/bin/java','--resolution','432x240','--no-fix-legacy-proxy']
    jvm=['-Xms96m',f'-Xmx{ram}m','-XX:+UseSerialGC','-XX:TieredStopAtLevel=1','-XX:ReservedCodeCacheSize=48m',
         '-XX:ActiveProcessorCount=4','-XX:+ExitOnOutOfMemoryError','-Dorg.lwjgl.opengl.Window.undecorated=true',
         '-Dorg.lwjgl.opengl.Display.allowSoftwareOpenGL=true','-Dlog4j2.formatMsgNoLookups=true','-Djava.net.preferIPv4Stack=true',
         '--add-opens=java.base/java.nio=ALL-UNNAMED','--add-opens=java.base/java.lang=ALL-UNNAMED','--add-opens=java.base/java.util=ALL-UNNAMED',
         '--add-exports=java.base/jdk.internal.org.objectweb.asm=ALL-UNNAMED',
         '-Dpanel.w=480','-Dpanel.h=270',f'-javaagent:{BASE}/panel.jar={FPS}']
    if modern:
        versions=[l['name'].split(':')[2] for l in meta['libraries'] if l['name'].startswith('org.lwjgl:lwjgl:')]
        v=versions[0] if versions and re.fullmatch(r'3\.[3-9]\.\d+',versions[0]) else '3.3.3'
        args+=['--fix-lwjgl',v]
    else:
        args+=['--exclude-lib','org.lwjgl.lwjgl:lwjgl-platform:*:natives-linux','--exclude-lib','net.java.jinput:jinput-platform:*:natives-linux']
        if any(l['name']=='org.lwjgl.lwjgl:lwjgl:2.9.1' for l in meta['libraries']):
            args+=['--exclude-lib','org.lwjgl.lwjgl:lwjgl:2.9.1','--include-class',str(BASE/'lwjgl-test.jar')]
        for lib in ['liblwjgl.so','liblwjgl64.so','libjinput-linux.so','libjinput-linux64.so','libopenal.so','libopenal64.so']:
            args+=['--include-natives',str(BASE/'lib'/lib)]
        jvm+=['-Dorg.lwjgl.librarypath=/opt/mclos/lib','-Djava.library.path=/opt/mclos/lib']
    args+=['--jvm-arg='+','.join(jvm)]
    if download:args+=['--dry']
    else:
        args+=['-u',name]
        if online:args+=['--auth']
        else:args+=['--uuid',str(uuid.UUID(bytes=hashlib.md5(('OfflinePlayer:'+name).encode()).digest(),version=3))]
    return args
def env():
    j='/usr/lib/jvm/java-21-openjdk-arm64/lib'
    return dict(os.environ,LD_LIBRARY_PATH=j+':'+j+'/server',LP_NUM_THREADS='2',LC_ALL='C.UTF-8')
def execute(cmd,cancel,progress):
    account='';error='';started=False
    with sp.Popen(cmd,stdin=sp.DEVNULL,stdout=sp.PIPE,stderr=sp.STDOUT,text=True,errors='replace',env=env()) as p:
        def abort():
            while p.poll() is None:
                if cancel.wait(.2):
                    p.terminate();return
        threading.Thread(target=abort,daemon=True).start()
        for line in p.stdout:
            key,*v=line.rstrip('\n').split('\t')
            if key=='auth_device_code' and len(v)>=2:progress(v[0]+'\n'+v[1])
            elif key=='auth_account_authenticated' and len(v)>=2:account=v[1]
            elif key=='download' and len(v)>=2:progress('补齐依赖 '+v[1])
            elif key=='launched':started=True;progress('正在初始化游戏窗口')
            elif key=='terminated' and v and v[0]!='0':error='游戏退出，错误码 '+v[0][:5]
            elif key.startswith('error_'):
                error=error or '请检查网络、时间和账户授权'
                print('PortableMC:',key[:60],file=__import__('sys').stderr,flush=True)
        rc=p.wait()
    if cancel.is_set():raise InterruptedError()
    if rc or error:raise ValueError(error or '启动器异常退出')
    if 'auth' in cmd and not account:raise ValueError('未取得玩家资料')
    if 'start' in cmd and '--dry' not in cmd and not started:raise ValueError('启动失败，请修复版本')
    return account
def run(entry,ram,name,online,dry,cancel,progress):
    v=entry['id']
    if dry:
        if shutil.disk_usage(DATA).free<128*2**20:raise ValueError('请先释放磁盘空间')
        install(entry,cancel,progress)
        progress('检查 ARM64 依赖')
    cmd=launch(v,ram,name,online,dry)
    if dry:
        execute(cmd,cancel,progress)
        marker(v).touch()
        return
    FPS.unlink(missing_ok=True)
    with sp.Popen(['python3','-B',str(BASE/'hud.py')],stdin=sp.DEVNULL,stdout=sp.DEVNULL) as hud:
        try:execute(cmd,cancel,progress)
        finally:
            hud.terminate()
            FPS.unlink(missing_ok=True)
def toggle():
    if HIDE.exists():HIDE.unlink(missing_ok=True)
    else:HIDE.touch()
class Monitor:
    def __init__(self):self.last=self.cpu()
    def cpu(self):
        v=list(map(int,Path('/proc/stat').read_text().splitlines()[0].split()[1:9]))
        return sum(v),v[3]+v[4]
    def read(self):
        t,i=self.cpu()
        cpu=round(max(0,100-100*(i-self.last[1])/max(1,t-self.last[0])))
        self.last=t,i
        m=[int(l.split()[1]) for l in Path('/proc/meminfo').read_text().splitlines()[:3]]
        fps='--'
        try:
            f=FPS.read_text().strip()
            if f.isdigit() and time.time()-FPS.stat().st_mtime<4:fps=f
        except OSError:pass
        return f'CPU {cpu}%  RAM {(m[0]-m[2])//1024}M  FREE {shutil.disk_usage(DATA).free/2**30:.1f}G  FPS {fps}'
def networks():
    def nm(*args):
        return sp.run(['nmcli','-w','15',*args],text=True,capture_output=True,timeout=22,env=env())
    nm('radio','wifi','on')
    dev=nm('-t','-f','TYPE','device')
    if 'wifi' not in dev.stdout.splitlines(): raise ValueError('未检测到无线网卡，请检查 USB 和供电')
    res=nm('-t','-e','yes','-f','SIGNAL,SECURITY,SSID','device','wifi','list','--rescan','yes')
    choices={}
    for line in res.stdout.splitlines():
        signal,security,ssid=line.split(':',2)
        ssid=re.sub(r'\\(.)',r'\1',ssid)
        if ssid and ssid not in choices: choices[ssid]=(signal,security not in ('','--'))
    if not choices: raise ValueError('没有发现热点，请重试')
    return list(choices.items())
def connect(ssid,password):
    # Send the secret over stdin. Avoid shell parsing and command-line secrets.
    cmd=['nmcli','-w','32','--ask','device','wifi','connect',ssid,'private','yes']
    p=sp.run(cmd,input=password+'\n',text=True,capture_output=True,timeout=40,env=env())
    if p.returncode: raise ValueError('连接失败，请核对密码或检查网卡')
    return '已连接 '+ssid

