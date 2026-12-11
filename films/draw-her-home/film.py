from PIL import Image,ImageFont,ImageDraw,ImageFilter,ImageChops
import ctypes as ct,numpy as np,random,sys,subprocess,multiprocessing as mp
from math import *
W=int(sys.argv[1]);H=W*16//9;S=W/720
def ease(x):
 x=max(0,min(x,1));return x*x*(3-2*x)
def box(x,y,r):return (x-r,y-r,x+r,y+r)
def glow(im,x,y,r,strength=1):
 r=int(r)
 if r<=0 or x<-r or x>W+r or y<-r or y>H+r:return
 patch=gl.resize((2*r,2*r))
 im.paste((255,184,67),(round(x)-r,round(y)-r,round(x)+r,round(y)+r),patch.point(lambda v:v*strength))
gl=Image.fromarray(np.uint8(255*(1-np.minimum(1,np.hypot(*np.mgrid[-1:1:181j,-1:1:181j])))**3))
art=[Image.open(f's{i}.png').convert('RGB') for i in range(5)]
a=art[2];K=a.width/800
crop=lambda im,x,y,w,h:im.crop(tuple(round(v*K) for v in (x,y,x+w,y+h)))
boat=crop(a,90,800,150,110)
mask=Image.new('L',boat.size);ImageDraw.Draw(mask).polygon([(x*K,y*K) for x,y in [(17,59),(51,56),(55,47),(59,46),(56,53),(57,62),(63,56),(63,45),(74,39),(68,28),(68,22),(76,22),(77,13),(86,18),(91,17),(93,12),(94,19),(100,24),(98,35),(94,40),(95,47),(131,34),(110,78),(94,86),(44,98)]],255)
boat.putalpha(mask.filter(ImageFilter.GaussianBlur(.85)))
patch=crop(a,70,565,190,160);mask=Image.new('L',patch.size);ImageDraw.Draw(mask).ellipse((4,4,patch.width-4,patch.height-4),255)
a.paste(patch,(round(70*K),round(775*K)),mask.filter(ImageFilter.GaussianBlur(13)))
data=[np.array(im) for im in art]
z=np.array(Image.open('../lantern-keeper/hand.png').convert('RGB')).astype(float);g=z[:,:,1]-np.maximum(z[:,:,0],z[:,:,2]);alpha=np.uint8(255*np.clip((70-g)/58,0,1));z[:,:,1]=np.minimum(z[:,:,1],np.maximum(z[:,:,0],z[:,:,2])+8);hand=Image.fromarray(np.uint8(z));hand.putalpha(Image.fromarray(alpha));hand=hand.resize((int(810*S),int(540*S)),3)
lib=ct.CDLL('./sea.so');paint=lib.paint;paint.argtypes=[ct.c_void_p,ct.c_int,ct.c_int,ct.c_void_p,ct.c_int,ct.c_int,ct.c_int]+[ct.c_float]*6
def curve(q):
 return (200+270*q+84*sin(2*pi*q)-20*sin(4*pi*q),848-448*q+25*sin(2*pi*q))
uv=np.linspace(0,1,1500)
dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.array([curve(u) for u in uv]),axis=0),axis=1))]
def route(q):return curve(np.interp(q,dist/dist[-1],uv))
def title(im,y,lines,alpha):
 if alpha<=0:return
 layer=Image.new('RGBA',(W,int(205*S)));d=ImageDraw.Draw(layer)
 for txt,size,ty,face in lines:
  f=ImageFont.truetype(__import__('os').environ.get('FONT_ROOT','/usr/share/fonts/truetype/artifacts')+'/'+face+'.ttf',int(size*S))
  d.text((W*.49,ty*S),txt,font=f,anchor='mm',fill=(255,245,218) if 'playfair' in face else (255,209,115),stroke_width=round(S),stroke_fill=(61,35,12))
 mask=layer.getchannel('A').point(lambda x:x*alpha)
 pos=(0,int(y*S));im.paste((7,17,31),(0,pos[1],W,pos[1]+layer.height),mask.filter(ImageFilter.GaussianBlur(7*S)).point(lambda x:x*5));im.paste(layer,pos,mask)
pfont='playfair-display/PlayfairDisplay_700Bold';script='caveat/Caveat_700Bold'
def frame(n):
 t=n/30;flash=0
 if t<3.6:
  k=0;T=t;ref=650;width=344+123*ease(t/2.9);X=326;Y=407+14*ease(t/3);flash=.52*exp(-((t-2.95)/.075)**2)+.24*exp(-((t-3.14)/.04)**2)
 elif t<6.4:
  k=1;T=t-3.6;ref=240;width=226-44*ease(T/3);X=120-9*ease(T/3);Y=207-9*ease(T/3);flash=.4*exp(-(T/.2)**2)
 elif t<19.6:
  k=2;T=t-6.4;ref=800
  q=ease((T-.82)/5.02);b=ease((T-5.74)/6.98);bx,by=route(b);bx-=35*(1-ease(b*5));by+=7*(1-ease(b*5))
  Z=ease((T-6)/1.62);width=572-292*Z+74*ease((T-10)/3)
  X=355+(bx+18-355)*Z;Y=564+(by-90-564)*Z
 elif t<23.6:
  k=4;T=t-19.6;ref=300;width=290-109*ease(T/4);X=150;Y=264-33*ease(T/4)
 else:
  k=3;T=t-23.6;ref=240;width=154+82*ease(T/5.6);X=122;Y=194+19*ease(T/5.6)
 out=np.empty((H,W,3),np.uint8);a=data[k];paint(a.ctypes.data,a.shape[1],a.shape[0],out.ctypes.data,W,H,k,T,X,Y,width,ref,flash);im=Image.fromarray(out)
 F=W/width
 def pt(x,y):return (round((x-X)*F+W/2),round((y-Y)*F+H/2))
 rng=random.Random(17)
 if k==2:
  glow(im,*pt(609,76),135*F,.45+.15*sin(5*T))
  path=[pt(*route(v)) for v in np.linspace(0,q,200)]
  layer=Image.new('L',(W//3,H//3));ImageDraw.Draw(layer).line([(x/3,y/3) for x,y in path],235,width=max(2,round(10*F/3)))
  im.paste((255,154,31),(0,0,W,H),layer.filter(ImageFilter.GaussianBlur(6*F)).point(lambda x:x*1.35).resize((W,H)))
  d=ImageDraw.Draw(im,'RGBA')
  if q>0:
   for w,c in [(5,(255,165,30,170)),(2,(255,246,158,248)),(.9,(255,255,240,255))]:d.line(path,c,width=max(1,round(w*F)))
   for i in range(270):
    u=rng.random();v=rng.random()*2*pi
    if u>q:continue
    x,y=route(u);x,y=pt(x+sin(v+T)*14,y+cos(2*v+T)*10);r=F*(.9+.8*sin(v+T*5));d.ellipse(box(x,y,r),(255,228,123,190))
  for i in range(220):
   age=(rng.random()+T*.79)%1;side=rng.choice([-1,1]);xx,yy=route(ease((T-age*1.26-5.74)/6.98));x,y=pt(xx-35*(1-ease(b*5))+side*(26+age*45)*rng.uniform(.6,1.1),yy+26+age*22+rng.uniform(-6,6));d.ellipse(box(x,y,F*rng.uniform(.5,2)),(235,255,240,int(204*(1-age))))
  x,y=pt(bx+2*sin(T*3),by+3.6*sin(T*3.7));glow(im,x,y,F*114,.31)
  h=boat.resize((round(150*F),round(110*F)),3).rotate(4*sin(T*3.1)+8*sin(b*3*pi),3,expand=True);im.paste(h,(x-h.width//2,y-h.height//2),h)
  if T<6.62:
   x,y=path[-1];enter=1-ease(T/.82);leave=ease((T-5.84)/.78)
   x+=round((enter*650+leave*370)*S);y-=round((enter*330+leave*80)*S)
   glow(im,x,y,104*S,.91)
   A=4*sin(5*q)-6*enter+4*leave
   nib=(int(73*S),int(499*S));h=hand.rotate(A,3,center=nib)
   im.paste(h,(x-nib[0],y-nib[1]),h)
 if k==4:glow(im,*pt(153,230),F*61,.7*exp(-((T-1.68)/.5)**2)+.18*ease(T/2))
 d=ImageDraw.Draw(im,'RGBA')
 if k in [0,1,2,4]:
  for i in range([410,240,170,0,270][k]):
   z=rng.uniform(.35,1.2);speed=900*z*(.31 if k==1 else 1);y=(rng.random()*1400+t*speed)%1400-60;x=(rng.random()*850-t*speed*(.28 if k==0 else .14))%850-65
   if k==1 and (x<380 or y>1000):continue
   l=z*(37 if k==0 else 18);d.line((x*S,y*S,(x-l*.2)*S,(y+l)*S),(198,236,255,int(z*(83 if k!=2 else 40))),max(1,int(S*z)))
 if k==0:
  for i in range(125):
   a=(rng.random()+t*.97)%1;v=rng.uniform(90,325);x,y=pt(325+rng.choice([-1,1])*(rng.uniform(126,236)+65*a),600-v*a+355*a*a+22*sin(t*4+i));d.ellipse(box(x,y,S*rng.uniform(.4,3)),(205,244,255,int(220*(1-a))))
  title(im,105,[('Can you draw',57,50,pfont),('her home?',85,130,script)],1-ease((t-2.72)/.5))
 if k in [3,4]:
  for i in range(72):
   r=rng.uniform(1,4);x=(rng.random()*820+28*sin(T+r+i))%820;y=(rng.random()*1450-T*r*13)%1450;d.ellipse(box(x*S,y*S,r*S),(255,212,121,int(75+70*sin(T*3+i))))
 if k==3:
  title(im,845,[('Pencil Rescues',77,55,script),('Follow for the next page',36,132,pfont)],ease((T-2.1)/.64))
 return im
def segment(j):
 proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','2','-crf','16','-preset','veryfast',f'/tmp/t{j}.mp4'],stdin=subprocess.PIPE)
 for n in range(j*75,j*75+75):proc.stdin.write(frame(n).tobytes())
 proc.stdin.close();assert proc.wait()==0
if len(sys.argv)>2:
 for i,n in enumerate([0,80,146,196,249,324,373,427,478,533,581,598,690,766,870]):frame(n).save(f'/tmp/v{i:02}.jpg',quality=92)
else:
 with mp.Pool(6) as pool:pool.map(segment,range(12))
