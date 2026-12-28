#include <X11/Xlib.h>
#include <X11/Xutil.h>
#include <X11/keysym.h>
#include <X11/extensions/Xfixes.h>
#include <signal.h>
#include "base.c"

static unsigned char previous[H][W*2];
static int zoom, flipped, dirty=1;
static int ignore_error(Display *d,XErrorEvent *e) {
 (void)d;
 if(e->error_code==BadAccess)fprintf(stderr,"Shortcut is in use\n");
 return 0;
}
static int bound(int p,int limit){return p<0?0:p>limit?limit:p;}
static unsigned rgb(XImage *im,int x,int y) {
 if(im->bits_per_pixel==32 && im->byte_order==LSBFirst)
  return *(uint32_t *)(im->data+y*im->bytes_per_line+4*x)&0xffffff;
 return XGetPixel(im,x,y)&0xffffff;
}
static void render(Display *d,Window root){
 XWindowAttributes a;
 if(!XGetWindowAttributes(d,root,&a)||a.width<W||a.height<H)return;
 Window child,r;int mx=0,my=0,xw,yw;unsigned mask;
 XQueryPointer(d,root,&r,&child,&mx,&my,&xw,&yw,&mask);
 int w=zoom?W:a.width,h=zoom?H:a.height;
 int x0=bound(mx-W/2,a.width-w),y0=bound(my-H/2,a.height-h);
 XImage *im=XGetImage(d,root,x0,y0,w,h,AllPlanes,ZPixmap);
 if(!im)return;
 XFixesCursorImage *cur=XFixesGetCursorImage(d);
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  int u=x*w/W, v=y*h/H, endx=(x+1)*w/W, endy=(y+1)*h/H;
  unsigned red=0,green=0,blue=0,count=(endx-u)*(endy-v);
  for(int j=v;j<endy;j++)for(int i=u;i<endx;i++){
   unsigned c=rgb(im,i,j);
   if(cur){
    int cx=i+x0-cur->x+cur->xhot,cy=j+y0-cur->y+cur->yhot;
    if(cx>=0 && cy>=0 && cx<cur->width && cy<cur->height){
     unsigned src=cur->pixels[cy*cur->width+cx];
     unsigned t=255-(src>>24);
     red+=((src>>16)&255)+(c>>16)*t/255;
     green+=((src>>8)&255)+((c>>8)&255)*t/255;
     blue+=(src&255)+(c&255)*t/255;
     continue;
    }
   }
   red+=c>>16; green+=(c>>8)&255; blue+=c&255;
  }
  unsigned color=((red/count>>3)<<11)|((green/count>>2)<<5)|(blue/count>>3);
  int row=flipped?H-1-y:y,col=2*(flipped?W-1-x:x);
  frame[row][col]=color>>8;frame[row][col+1]=color;
 }
 if(cur)XFree(cur);
 XDestroyImage(im);
 if(dirty||memcmp(previous,frame,sizeof frame)){
  present();memcpy(previous,frame,sizeof frame);dirty=0;
 }
}
static void save_ppm(void){
 printf("P6\n%d %d\n255\n",W,H);
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  unsigned c=frame[y][2*x]*256+frame[y][2*x+1];
  putchar((c>>11)*255/31);putchar((c>>5&63)*255/63);putchar((c&31)*255/31);
 }
}
int main(int argc,char **argv){
 simulate=argc>1 && !strcmp(argv[1],"--preview");
 zoom=simulate && argc>2;
 if(!simulate){init_hw();screen_init();draw();}
 XSetErrorHandler(ignore_error);
 Display *d;
 while(!(d=XOpenDisplay(NULL))){
  if(simulate)return 2;
  sleep(2);draw();
 }
 if(!simulate){
  FILE *fp=fopen("/sys/class/drm/card1-HDMI-A-1/status","r");
  if(!fp)fp=fopen("/sys/class/drm/card0-HDMI-A-1/status","r");
  char stat[32]={0};
  if(fp){if(fscanf(fp,"%31s",stat)==1 && !strcmp(stat,"disconnected")){
   int code=system("/usr/bin/xrandr --fb 480x270");
   if(code)fprintf(stderr,"xrandr returned %d\n",code);
  } fclose(fp);}
 }
 Window root=DefaultRootWindow(d);
 int ev,err;
 if(!XFixesQueryExtension(d,&ev,&err))return 3;
 if(simulate){render(d,root);save_ppm();return 0;}
 KeyCode z=XKeysymToKeycode(d,XK_z),r=XKeysymToKeycode(d,XK_r);
 for(int m=0;m<4;m++){
  unsigned mods=ControlMask|Mod1Mask|(m&1?LockMask:0)|(m&2?Mod2Mask:0);
  XGrabKey(d,z,mods,root,False,GrabModeAsync,GrabModeAsync);
  XGrabKey(d,r,mods,root,False,GrabModeAsync,GrabModeAsync);
 }
 puts("Atom LCD X11 connected");fflush(stdout);
 for(;;){
  while(XPending(d)){
   XEvent e; XNextEvent(d,&e);
   if(e.type==KeyPress){
    if(e.xkey.keycode==z)zoom=!zoom;
    if(e.xkey.keycode==r)flipped=!flipped;
    dirty=1;
   }
  }
  render(d,root);usleep(access("/run/user/1001/game.fps",F_OK)==0?5000:60000);
 }
}

