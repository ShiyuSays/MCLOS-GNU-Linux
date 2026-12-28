#!/usr/bin/python3
import curses as c,os,time,threading,queue,re,sys,unicodedata,json,subprocess as sp,traceback
from pathlib import Path
import game as g,download as dl
from game import CONF,HIDE,AUTH,RUNTIME,RAM
PREF=CONF/'preferences.json'
ENTER=('\n','\r',c.KEY_ENTER)
ESC='\x1b'
def width(s):return sum(2 if unicodedata.east_asian_width(a) in ('W','F') else 1 for a in s)
def clip(s,n):
    s=''.join(a for a in s if a.isprintable())
    while s and width(s)>n:s=s[:-1]
    return s
class UI:
    def __init__(self,w):
        self.w=w;w.keypad(True);w.timeout(120)
        c.curs_set(0);c.set_escdelay(35)
        c.mousemask(c.BUTTON1_PRESSED|c.BUTTON4_PRESSED|c.BUTTON5_PRESSED)
        for i,(fg,bg) in enumerate([(254,233),(80,234),(116,235),(233,80),(220,233),(210,235),(253,235),(233,220),(244,233),(80,233)],1):
            c.init_pair(i,fg,bg)
        w.bkgd(' ',c.color_pair(1))
        self.versions=dl.catalog()
        try:p=json.loads(PREF.read_text())
        except Exception:p={}
        self.v=p.get('v') if p.get('v') in self.versions else '1.8.9'
        self.ram=p.get('ram') if p.get('ram') in RAM else 384
        self.name=p.get('name','Player')
        self.user=p.get('user','') if AUTH.exists() else ''
        self.online=bool(self.user and p.get('online'))
        self.monitor=g.Monitor();self.last=0;self.focus='p';self.page='home'
        self.q=queue.Queue();self.job='';self.buttons=[];self.redraw=True
        self.cat=0;self.query='';self.net=[];self.wifistate='';self.ticks=0
        while True:
            try:
                while not self.q.empty():
                    fn,result,err=self.q.get()
                    self.job=''
                    if self.cancel.is_set():self.home()
                    elif err:self.message('操作未完成',err)
                    else:fn(result)
                if time.monotonic()-self.last>=1:
                    self.last=time.monotonic();time.tzset()
                    self.meter=self.monitor.read();self.redraw=True
                    if self.ticks%5==0:
                        self.wifistate='已连' if any((a/'wireless').exists() and (a/'operstate').read_text().strip()=='up' for a in Path('/sys/class/net').glob('*')) else '连接'
                    self.ticks+=1
                if self.redraw:
                    self.redraw=False;self.draw()
                try:k=w.get_wch()
                except c.error:continue
                self.handle(k);self.redraw=True
            except Exception:
                traceback.print_exc()
                self.message('无法完成','请检查可用空间和输入')
    def save(self):
        t=PREF.with_suffix('.tmp')
        t.write_text(json.dumps({k:getattr(self,k) for k in ('v','ram','name','user','online')}))
        t.replace(PREF)
    def home(self,*_):self.page='home';self.redraw=True
    def message(self,title,detail):
        self.page='notice';self.title=title;self.detail=detail;self.redraw=True
    def start(self,job,title,fn,ok):
        self.page='busy';self.title=title;self.detail='请稍候…';self.job=job
        self.cancel=threading.Event()
        def worker():
            try:r=fn();err=''
            except ValueError as e:r=None;err=str(e)
            except Exception as e:r=None;err='请检查网络、时间和空间 '+type(e).__name__
            self.q.put((ok,r,err));self.redraw=True
        threading.Thread(target=worker,daemon=True).start()
    def progress(self,s):self.detail=s;self.redraw=True
    def box(self,y,x,n,s='',col=1,center=False):
        n=min(n,self.W-x)
        if n<=0:return
        s=clip(s,n)
        if center:s=' '*((n-width(s))//2)+s
        try:self.w.addstr(y,x,s+' '*(n-width(s)),c.color_pair(col))
        except c.error:pass
    def btn(self,y,x,n,s,key,col=6):
        self.buttons.append((y,x,n,key))
        self.box(y,x,n,s,4 if self.page=='home' and self.focus==key else col,True)
    def line(self,y,s,col=1):self.box(y,0,self.W,s,col,True)
    def draw(self):
        self.H,self.W=self.w.getmaxyx();W=self.W;H=self.H
        self.buttons=[];self.w.erase()
        if H<11 or W<38:
            self.line(1,'MCLOS / 需至少 38x11 字符',5);self.w.refresh();return
        if not HIDE.exists():self.line(0,self.meter,2)
        else:self.line(0,'MCLOS    /    QUARK-N    +    ATOM',2)
        if self.page=='home':
            L=max(14,W*35//100);x=L+2;r=W-x-1
            self.box(1,0,L,'MCLOS  1.0',4,True)
            self.box(1,L,W-L,'  Minecraft'+time.strftime('%H:%M:%S').rjust(W-L-12),3)
            for y in range(2,H-1):self.box(y,L,1,'│',9)
            pad=int(H>=13)
            for y,label,key in [(2+pad,'W '+self.wifistate+' Wi-Fi','w'),(3+pad,'D 下载 / 修复','d'),(4+pad,'M 微软账户','m'),(5+pad,'O 离线登录','o'),(H-4,'S 关机','s'),(H-3,'R 重启','r')]:
                self.btn(y,0,L,label,key,6 if key in 'sr' else 7)
            self.btn(2+pad,x,r,'V 版本  '+self.v,'v',7)
            self.box(3+pad,x,r,('已安装' if dl.installed(self.v) else '待下载')+('  ·  推荐' if self.v=='1.8.9' else '  ·  兼容性未知'),10,True)
            self.btn(4+pad,x,4,' - ','-',3);self.box(4+pad,x+4,r-8,f'内存 {self.ram} MB',1,True);self.btn(4+pad,W-5,4,' + ','+',3)
            self.box(5+pad,x,r,('微软  '+self.user if self.online else '离线  '+self.name),1,True)
            self.btn(H-4,x,r,'P   启动游戏','p',7)
            self.box(H-3,x,r,'F11 全屏  F10 释放鼠标',3,True)
            if H>=13:
                try:
                    gpu=(RUNTIME/'renderer').read_text().lower()
                    info='Lima' if 'lima' in gpu or 'mali' in gpu else '软件渲染' if 'llvmpipe' in gpu else '自动'
                except OSError:info='检测中'
                self.box(7,x,r,'GPU  '+info,9,True)
            self.line(H-1,'方向键 选择   Enter 确认   F12 监控',2)
        elif self.page in ('list','wifi'):
            wifi=self.page=='wifi'
            heading='Wi-Fi 选择热点' if wifi else ['全部','正式版','快照','Beta','Alpha','已安装'][self.cat]+' '+self.query
            self.line(1,heading+f'   {min(len(self.items),self.pos+1)} / {len(self.items)}',4)
            self.rows=H-3
            top=self.pos//self.rows*self.rows
            for i,v in enumerate(self.items[top:top+self.rows],top):
                if wifi:
                    ssid,(signal,lock)=v
                    s=clip(ssid,W-15)+'  '+signal+'% '+('加密' if lock else '开放')
                else:
                    kind={'release':'正式','snapshot':'快照','old_alpha':'Alpha','old_beta':'Beta'}.get(self.versions[v]['type'],'其它')
                    s=kind.ljust(6)+'  '+v+('  *' if dl.installed(v) else '')
                self.btn(i-top+2,0,W,s,i,4 if i==self.pos else (7 if i%2 else 1))
            if not self.items:self.line(4,'没有匹配项',5)
            self.line(H-1,'Enter 连接   R 重扫   Esc 返回' if wifi else 'Tab 分类  / 搜索  F5 更新  Esc 返回',2)
        elif self.page=='entry':
            self.line(2,self.title,4)
            display='*'*len(self.value) if self.secret else self.value
            while width(display)>W-5:display=display[1:]
            self.line(H//2,display+'_',3)
            self.line(H-3,'Ctrl+U 清空   Enter 确认',10)
            self.line(H-1,'Esc 返回',2)
        else:
            self.line(2,self.title,4 if self.page!='notice' else 3)
            lines=[]
            for ln in self.detail.splitlines():
                ln=''.join(a for a in ln if a.isprintable())
                while ln:
                    part=clip(ln,W-2);lines.append(part);ln=ln[len(part):]
            for i,t in enumerate(lines[:H-6]):self.line(4+i,t,5 if i==0 else 10)
            if self.page=='confirm':
                self.btn(H-2,1,W//2-2,'Esc 取消','back',7)
                self.btn(H-2,W//2,W//2-1,'Enter 确定','yes',4)
            elif self.page=='account':
                self.line(H-2,'Enter 使用   Del 删除本机登录',3)
                self.line(H-1,'Esc 返回',2)
            elif self.page=='notice':self.btn(H-2,0,W,'Enter 返回','back',3)
            elif self.job in ('download','auth'):self.btn(H-2,0,W,'Esc 取消','back',3)
            else:self.line(H-2,'F11 全屏   F10 释放鼠标' if self.job=='play' else '正在处理',2)
        self.w.refresh()
    def ask(self,title,detail,fn):self.page='confirm';self.title=title;self.detail=detail;self.yes=fn
    def field(self,title,fn,val='',secret=False):
        self.page='entry';self.title=title;self.value=val;self.submit=fn;self.secret=secret
    def list(self,reset=False):
        self.page='list'
        if reset:self.cat=0;self.query=''
        kind=['','release','snapshot','old_beta','old_alpha','local'][self.cat]
        self.items=[v for v,item in self.versions.items() if (not kind or kind==item['type'] or (kind=='local' and dl.installed(v))) and self.query.lower() in v.lower()]
        self.pos=self.items.index(self.v) if self.v in self.items else 0
    def search(self,q):self.query=q.strip();self.cat=0;self.list()
    def refresh(self,versions):self.versions=versions;self.list(True)
    def choose(self):
        if not self.items:return
        if self.page=='list':
            self.v=self.items[self.pos];self.save();self.home()
        else:
            s,(_,locked)=self.items[self.pos]
            def join(pw):self.start('wifi','连接 Wi-Fi',lambda:g.connect(s,pw),lambda msg:self.message(msg,'已请求校时和时区更新'))
            if locked:self.field(s+' 密码',join,secret=True)
            else:self.ask('连接开放网络？',s,lambda:join(''))
    def wifi(self,net):self.page='wifi';self.items=net;self.pos=0
    def login(self,name):
        if not re.fullmatch('[A-Za-z0-9_]{1,16}',name):return self.message('玩家名无效','限 1–16 位英文、数字或下划线')
        self.name=name;self.online=False;self.save();self.home()
    def use(self,user):self.user=user;self.online=True;self.save();self.home()
    def forget(self):
        AUTH.unlink(missing_ok=True);self.user='';self.online=False;self.save();self.home()
    def play(self,dry):
        self.start('download' if dry else 'play',('32 线程下载  ' if dry else '启动  ')+self.v,
          lambda:g.run(self.versions[self.v],self.ram,self.user if self.online else self.name,self.online,dry,self.cancel,self.progress),
          (lambda _:self.ask('下载完成','现在启动 '+self.v+'？',lambda:self.play(False))) if dry else self.home)
    def action(self,k):
        if k=='v':self.list(True)
        elif k=='w':self.start('wifi','扫描 Wi-Fi',g.networks,self.wifi)
        elif k in ('s','r'):
            self.ask(('确认关机？' if k=='s' else '确认重启？'),'请确认游戏已经保存',lambda:self.start('power','正在执行',lambda:sp.run(['systemctl','poweroff' if k=='s' else 'reboot'],check=True),self.home))
        elif k=='o':self.field('离线玩家名',self.login,self.name)
        elif k=='m':
            if AUTH.exists() and self.user:self.page='account';self.title='微软账户';self.detail=self.user
            else:self.start('auth','手机打开授权页并输入代码',lambda:g.execute(g.PMC+['auth','login','--no-browser'],self.cancel,self.progress),self.use)
        elif k in ('+','-','='):
            self.ram=RAM[max(0,min(len(RAM)-1,RAM.index(self.ram)+(-1 if k=='-' else 1)))];self.save()
        elif k in ('p','d'):
            if k=='d' or not dl.installed(self.v):
                self.ask('下载或修复 '+self.v+'？','官方源 · 请使用正版授权\n1 GB 建议 1.8.9，其他版本可能无法运行',lambda:self.play(True))
            else:self.play(False)
    def handle(self,k):
        if k==c.KEY_RESIZE:return
        if k==c.KEY_F12:
            if self.job!='play':g.toggle()
            return
        if k==c.KEY_MOUSE:
            _,x,y,_,b=c.getmouse()
            if b&c.BUTTON4_PRESSED:k=c.KEY_UP
            elif b&c.BUTTON5_PRESSED:k=c.KEY_DOWN
            else:
                for row,left,n,key in self.buttons:
                    if y==row and left<=x<left+n:
                        if isinstance(key,int):self.pos=key;return self.choose()
                        if key=='yes':return self.yes()
                        if key=='back':k=ESC;break
                        return self.action(key)
                else:return
        if self.job:
            if k==ESC and self.job in ('download','auth'):self.cancel.set();self.detail='正在取消'
            return
        if k==ESC:return self.home()
        if self.page=='entry':
            if k in ENTER:return self.submit(self.value)
            if k=='\x15':self.value=''
            elif k in (c.KEY_BACKSPACE,'\b','\x7f'):self.value=self.value[:-1]
            elif isinstance(k,str) and k.isprintable() and len(self.value)<96:self.value+=k
        elif self.page in ('wifi','list'):
            if k in ENTER:return self.choose()
            if k in (c.KEY_UP,c.KEY_DOWN,c.KEY_PPAGE,c.KEY_NPAGE,c.KEY_LEFT,c.KEY_RIGHT):
                n=1 if k in (c.KEY_UP,c.KEY_DOWN) else self.rows
                self.pos=max(0,min(len(self.items)-1,self.pos+(-n if k in (c.KEY_UP,c.KEY_PPAGE,c.KEY_LEFT) else n)))
            elif k==c.KEY_HOME:self.pos=0
            elif k==c.KEY_END:self.pos=max(0,len(self.items)-1)
            elif self.page=='wifi':
                if k=='r':self.action('w')
            elif k=='\t':self.cat=(self.cat+1)%6;self.query='';self.list()
            elif k=='/':self.field('搜索版本号',self.search)
            elif k==c.KEY_F5:self.start('manifest','更新官方清单',dl.refresh,self.refresh)
        elif self.page=='confirm':
            if k in ENTER:self.yes()
        elif self.page=='account':
            if k in ENTER:self.use(self.user)
            elif k==c.KEY_DC:self.ask('清除本机登录？',self.user,self.forget)
        elif self.page=='notice':self.home()
        elif self.page=='home':
            left='wdmosr';right='v-+p'
            side=left if self.focus in left else right
            if k in (c.KEY_UP,c.KEY_DOWN):self.focus=side[(side.index(self.focus)+(1 if k==c.KEY_DOWN else -1))%len(side)]
            elif k in (c.KEY_LEFT,c.KEY_RIGHT,'\t'):
                self.focus=(right if side==left else left)[min(side.index(self.focus),3)]
            elif k in ENTER:self.action(self.focus)
            elif isinstance(k,str):self.action(k.lower())
if __name__=='__main__':c.wrapper(UI)
