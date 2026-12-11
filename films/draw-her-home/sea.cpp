#include <cmath>
#include <algorithm>
using namespace std;
static inline float sat(float a){return min(1.f,max(0.f,a));}
static inline float fade(float a){a=sat(a);return a*a*(3-2*a);}
static inline float sq(float a){return a*a;}
extern "C" void paint(unsigned char *src,int w,int h,unsigned char *out,int W,int H,int k,float T,float X,float Y,float width,float ref,float flash){
float scale=w/ref, step=width/W;
float roll=.057f*sin(3.5f*T)+.018f*sin(5*T),rise=17*sin(3.5f*T+.8f)+5*sin(6*T);
for(int j=0;j<H;j++){
float y=Y+step*(j-H*.5f);
for(int i=0;i<W;i++){
float x=X+step*(i-W*.5f),u=x,v=y,l=0,m=0;
if(k==0){
float d=x-328,f=y-520;
float body=fade((y-222)/52)*fade((690-y)/78)*fade((310-abs(d)+min(0.f,(y-440)*.57f))/48);
float sea=fade((y-80)/140);
float a=sinf(.021*x+.012*y-3.9*T),b=sinf(.032*y-.017*x+2.6*T),c=sinf(.062*y+.034*x-4.8*T);
u+=body*(roll*f-6*sin(T*3))+(1-body)*sea*(9*b+3*c);
v+=body*(rise-roll*d)+(1-body)*sea*(14*a+6*b+3*c);
l=.105*sea*(1-body)*(a+b)+flash;
for(int z=0;z<2;z++){
float dx=u-(z?367:299),dy=v-(z?334:348);
if(abs(dx)<35&&abs(dy)<29){float e=fade((33-abs(dx))/12)*fade((28-abs(dy))/9);u+=e*3*(fade((T-1.1)*6)-fade((T-2.6)*7));m+=e*.13*(1+sin(T*4));}
}
}else if(k==2){
float wet=fade((y-145)/100)*fade((y-410+(485-x)*1.1)/80);
float a=sinf(.026*x+.017*y-2*T),b=sinf(.033*y-.019*x+2.4*T);
u+=wet*(3*b+2*a);v+=wet*(3*a+1.7*b);l=.08*wet*(a+b);
float dx=609-x,dy=y-77;
if(dx>0)m+=.38*fade(1-abs(dy/dx-.43f-.49f*sin(T*1.6f))/.32f)*fade(1-dx/560);
}else if(k==4){
float wet=fade((y-407)/21),a=sinf(.3*y+.044*x-3*T),b=sinf(.56*y-.024*x+3*T);
u+=wet*(2*a+b);v+=wet*(.9*a+.7*b);l=.14*wet*(a+b);
float reach=1-fade(T/1.6f);
float arm=fade((x-146)/9)*fade((270-y)/30)*fade((y-138)/36)*fade((258-x)/45);
u-=arm*reach*12;v+=arm*reach*10;
float cat=fade((160-x)/11)*fade((390-y)/84)*fade((y-151)/34);
v+=cat*(reach*6+1.4*sin(3*T));u+=cat*reach*4;
m+=.22/(1+sq((x-276)/55)+sq((y-265)/63))*(1+.25*sin(11*T)+.14*sin(16*T));
}else if(k==1){
float body=fade((150-x)/30)*fade((380-y)/45);
v+=body*1.25*sin(T*3);u+=body*.72*sin(T*3);
float p=fade((18-abs(x-97))/10)*fade((42-abs(y-252))/16);
u-=p*4*fade((T-1.3)*1.4);v+=p*11*fade((T-1.3)*1.4);
m+=.34/(1+sq((x-20)/54)+sq((y-315)/76))*(1+.3*sin(9*T)+.12*sin(19*T));l+=flash;
}else{
float breath=fade((220-x)/45)*fade((366-y)/60)*fade((y-24)/44);
v+=breath*(1.25*sin(T*2.2)+.55*sin(T*3.1));u+=breath*.8*sin(T*2.2);
m+=.24/(1+sq((x-220)/66)+sq((y-329)/63))*(1+.26*sin(8*T)+.15*sin(15*T));
}
float sx=clamp(u*scale,0.f,w-1.01f),sy=clamp(v*scale,0.f,h-1.01f);
int ix=sx,iy=sy;
float fx=sx-ix,fy=sy-iy;
auto *p=src+(iy*w+ix)*3;
for(int c=0;c<3;c++){
float val=(1-fy)*((1-fx)*p[c]+fx*p[c+3])+fy*((1-fx)*p[c+3*w]+fx*p[c+3*w+3]);
val+=l*(val*.68f+32+c*17)+m*(255-val)*(1-c*.39f);
*out++=clamp(val+.5f,0.f,255.f);
}
}}}
