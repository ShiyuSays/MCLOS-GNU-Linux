/* Atom-N 240x135 ST7789, SPI mode 3. Each RGB565 row is sent MSB first. */
#define W 240
#define H 135
static unsigned char frame[H][W*2];
static const unsigned char chars[][5]={
{62,81,73,69,62},{0,66,127,64,0},{66,97,81,73,70},{33,65,69,75,49},{24,20,18,127,16},
{39,69,69,69,57},{60,74,73,73,48},{1,113,9,5,3},{54,73,73,73,54},{6,73,73,41,30},
{126,9,9,9,126},{127,73,73,73,54},{62,65,65,65,34},{127,65,65,34,28},{127,73,73,73,65},
{127,9,9,9,1},{62,65,73,73,122},{127,8,8,8,127},{0,65,127,65,0},{32,64,65,63,1},
{127,8,20,34,65},{127,64,64,64,64},{127,2,12,2,127},{127,4,8,16,127},{62,65,65,65,62},
{127,9,9,9,6},{62,65,81,33,94},{127,9,25,41,70},{38,73,73,73,50},{1,1,127,1,1},
{63,64,64,64,63},{31,32,64,32,31},{63,64,56,64,63},{99,20,8,20,99},{7,8,112,8,7},
{97,81,73,69,67},{0,96,96,0,0},{8,8,8,8,8},{0,54,54,0,0},{32,16,8,4,2},{0,0,0,0,0}};
static void box(int x,int y,int w,int h,unsigned int c){
 for(int j=y;j<y+h && j<H;j++)for(int i=x;i<x+w && i<W;i++){
  frame[j][2*i]=c>>8; frame[j][2*i+1]=c;
 }
}
static void label(int x,int y,int z,unsigned c,const char *s){
 while(*s && x<W){
  char b=*s++; int n=b>='0'&&b<='9'?b-'0':b>='A'&&b<='Z'?b-'A'+10:b=='.'?36:b=='-'?37:b==':'?38:b=='/'?39:40;
  for(int i=0;i<5;i++)for(int j=0;j<7;j++)if(chars[n][i]&(1<<j))box(x+i*z,y+j*z,z,z,c);
  x+=6*z;
 }
}
static void command(unsigned char c){sendbytes(0,&c,1);}
static void param(unsigned char c,unsigned char d){command(c);sendbytes(1,&d,1);}
static void screen_init(void){
 rst(1);delayms(10);rst(0);delayms(30);rst(1);delayms(150);
 command(1);delayms(150);command(0x11);delayms(130);
 param(0x3a,0x55);param(0x36,0x60);command(0x21);command(0x13);delayms(15);
}
static void present(void){
 const unsigned char col[]={0,40,1,23}, row[]={0,53,0,187};
 command(0x2a);sendbytes(1,col,4);command(0x2b);sendbytes(1,row,4);
 command(0x2c);
 for(int i=0;i<H;i+=5)sendbytes(1,&frame[i][0],5*W*2);
 command(0x29);
}
static void heading(const char *phase){
 box(0,0,W,H,0x0884);box(0,0,W,31,0x124b);box(0,0,5,31,0x47bb);
 label(13,9,2,0xffff,"MCLOS");label(139,9,2,0x7ffd,phase);
}

