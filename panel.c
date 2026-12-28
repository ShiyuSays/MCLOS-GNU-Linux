#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <fcntl.h>
#include <unistd.h>
#include <linux/gpio.h>
#include <linux/spi/spidev.h>
#include <sys/ioctl.h>
#include <sys/sysinfo.h>
#include <ifaddrs.h>
#include <arpa/inet.h>
#include <net/if.h>
#include <time.h>
#include <errno.h>

static int pins,spi,simulate;
static void fail(const char *why){perror(why);exit(1);}
static void delayms(unsigned n){if(!simulate)usleep(n*1000);}
static void lines(int dc,int reset){
 struct gpiohandle_data v={.values={(unsigned char)dc,(unsigned char)reset}};
 if(!simulate && ioctl(pins,GPIOHANDLE_SET_LINE_VALUES_IOCTL,&v)<0)fail("GPIO set");
}
static void rst(int high){lines(1,high);}
static void sendbytes(int dc,const unsigned char *p,int n){
 if(simulate)return;
 lines(dc,1);
 if(write(spi,p,n)!=n)fail("SPI transfer");
}
#include "atom-panel.h"
static void init_hw(void){
 int fd=-1;
 for(int i=0;i<32;i++){
  struct gpiochip_info info={0};char path[64];
  snprintf(path,sizeof(path),"/dev/gpiochip%d",i);
  fd=open(path,O_RDONLY|O_CLOEXEC);
  if(fd<0)continue;
  if(ioctl(fd,GPIO_GET_CHIPINFO_IOCTL,&info)==0 && strstr(info.label,"1c20800") && info.lines>64) break;
  close(fd);fd=-1;
 }
 if(fd<0){fprintf(stderr,"H5 main GPIO not found\n");exit(1);}
 struct gpiohandle_request g={.lineoffsets={0,1},.flags=GPIOHANDLE_REQUEST_OUTPUT,.default_values={1,1},.consumer_label="atom-panel",.lines=2};
 if(ioctl(fd,GPIO_GET_LINEHANDLE_IOCTL,&g)<0)fail("PA0 PA1");
 pins=g.fd;close(fd);
 spi=open("/dev/spidev0.0",O_RDWR|O_CLOEXEC);
 if(spi<0)fail("open spidev");
 uint8_t mode=SPI_MODE_3,bits=8; uint32_t speed=12000000;
 if(ioctl(spi,SPI_IOC_WR_MODE,&mode)<0||ioctl(spi,SPI_IOC_WR_BITS_PER_WORD,&bits)<0||ioctl(spi,SPI_IOC_WR_MAX_SPEED_HZ,&speed)<0)fail("SPI config");
}
static void ipaddr(char *buf){
 struct ifaddrs *a=NULL;strcpy(buf,"NO IPV4 YET");
 if(getifaddrs(&a))return;
 for(struct ifaddrs *i=a;i;i=i->ifa_next){
  if(i->ifa_addr && i->ifa_addr->sa_family==AF_INET && (i->ifa_flags&IFF_UP) && !(i->ifa_flags&IFF_LOOPBACK)){
   if(inet_ntop(AF_INET,&((struct sockaddr_in*)i->ifa_addr)->sin_addr,buf,INET_ADDRSTRLEN))break;
  }
 }
 freeifaddrs(a);
}
static void draw(void){
 struct sysinfo sys={0};char addr[32],line[64];
 sysinfo(&sys);ipaddr(addr);heading("LINUX");
 label(12,42,2,0xffff,"GNU LINUX / H5");
 snprintf(line,sizeof(line),"UP %ld:%02ld:%02ld",sys.uptime/3600,sys.uptime/60%60,sys.uptime%60);
 label(12,66,2,0x96ff,line);
 box(12,92,216,1,0x31ea);
 label(12,105,2,0x47bb,addr);
 present();
}
int main(int argc,char **argv){
 simulate=argc==2&&!strcmp(argv[1],"--preview");
 if(!simulate)init_hw();
 screen_init();
 if(simulate){
  draw();printf("P6\n%d %d\n255\n",W,H);
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){
   unsigned c=frame[y][2*x]*256+frame[y][2*x+1];
   putchar((c>>11)*255/31);putchar((c>>5&63)*255/63);putchar((c&31)*255/31);
  }
  return 0;
 }
 puts("Quark-N SPI display started"); fflush(stdout);
 for(;;){draw();sleep(2);}
}

