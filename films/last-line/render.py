"""The Last Line. Original procedural short. Run with Python, Pillow, NumPy and FFmpeg."""
import math, random, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
W,H=720,1280
rng=np.random.default_rng(41)
y,x=np.ogrid[:H,:W]
tone=5*np.sin(x/230+y/390)-7*((x-335)/600)**2+rng.normal(0,2,(H,W))
paper=Image.fromarray(np.uint8(np.clip(np.array([245,235,211])+tone[:,:,None],0,255)))
ink='#343835'; red='#a45337'
def font(size,italic=False):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif'+('-Italic' if italic else '')+'.ttf',size)
title=font(70,True); body=font(38,True); small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17)
def curve(p,a,b,q):
    return [tuple((1-t)**3*p[i]+3*(1-t)**2*t*a[i]+3*(1-t)*t*t*b[i]+t**3*q[i] for i in (0,1)) for t in np.linspace(0,1,61)]
def bird(t):
    flap=math.sin(t)*30
    paths=[]
    def c(p,a,b,q):paths.append(curve(p,a,b,q))
    c((-86,19),(-40,15),(-32,0),(-23,-5))
    c((-23,-5),(-58,-28),(-71,-65),(-97,-115+flap))
    c((-97,-115+flap),(-55,-86+flap),(-8,-48),(7,-16))
    c((7,-16),(26,-27),(31,-21),(40,-15))
    c((40,-15),(49,-12),(54,-12),(60,-11))
    c((60,-11),(49,-9),(42,-8),(39,-6))
    c((39,-6),(32,7),(19,13),(9,14))
    c((9,14),(-5,43),(-23,62),(-55,85-flap))
    c((-55,85-flap),(-43,56),(-38,36),(-33,22))
    c((-33,22),(-59,31),(-82,44),(-107,62))
    c((-107,62),(-88,41),(-72,28),(-64,24))
    c((-64,24),(-75,22),(-82,21),(-86,19))
    for i in range(7):
        f=i/8;c((-84+f*46,-97+f*57+flap*(1-f)),(-57+f*36,-57+f*31),(-35+f*26,-35+f*17),(-16+f*17,-13))
    for i in range(5):c((-48+i*4,72-i*7-flap*.65),(-34+i*4,52-i*5),(-21+i*4,32-i*3),(-7+i*3,18))
    c((-43,19),(-13,14),(6,-2),(22,-2))
    return paths
def smooth(a):a=max(0,min(1,a));return a*a*(3-2*a)
def pencil(d,px,py,length,ang):
    def point(a,b):return(px+a*math.cos(ang)-b*math.sin(ang),py+a*math.sin(ang)+b*math.cos(ang))
    def poly(pts,col):d.polygon([point(a,b) for a,b in pts],fill=col)
    poly([(0,0),(37,-19),(length,-19),(length,19),(37,19)],'#403d32')
    poly([(6,0),(38,-17),(45,0),(37,17)],'#d4ab76')
    for lo,hi,col in [(-17,-6,'#df9d55'),(-6,7,'#bd7340'),(7,17,'#995534')]:poly([(38,lo),(length-2,lo),(length-2,hi),(38,hi)],col)
    for a in range(48,int(length)-8,9):
        d.line([point(a,12),point(a+5,12)],fill='#ad6942')
    poly([(0,0),(9,-4),(10,4)],ink)
def draw(n):
    t=n/24; im=paper.copy();d=ImageDraw.Draw(im)
    d.text((62,75),'P E N C I L   T A L E S',font=small,fill=red)
    d.line((62,112,658,112),fill='#b7a991')
    d.text((60,146),'The Last Line',font=title,fill=ink)
    flight=smooth((t-20)/6)
    scale=2.05-1.55*flight;cx=382+225*flight;cy=672-305*flight
    paths=bird(max(0,t-19)*4)
    progress=smooth((t-5)/13)*(len(paths));tip=(205,715)
    for j,path in enumerate(paths):
        count=min(len(path),max(0,int((progress-j)*len(path))))
        if count<2:break
        pts=[(cx+a*scale,cy+b*scale) for a,b in path[:count]]
        d.line(pts,fill=ink,width=max(1,round(scale*1.7)),joint='curve');tip=pts[-1]
    if progress>19:d.ellipse((cx+30*scale,cy-15*scale,cx+32*scale,cy-13*scale),fill=ink)
    if t<5:
        frac=smooth(t/5);tip=(180+frac*(382-86*2.05-180),755+frac*(672+19*2.05-755))
    if t>18:tip=(382+22*2.05+smooth((t-18)/2)*86,672-2*2.05+smooth((t-18)/2)*154)
    pencil(d,*tip,196-60*smooth((t-5)/13),-.92+1.08*smooth((t-18)/2))
    if t>20:
        for k in range(3):
            u=smooth((t-20-k*.6)/5)
            if 0<u<1:
                a=383+172*u-k*13;b=632-180*u+k*12
                d.arc((a-20,b,a+12,b+41),185,280,fill='#ad9c80',width=2)
    lines=(['The maker kept one pencil','too short to sell.'] if t<5 else ['“One more line,” he said.'] if t<10 else ['The line bent into a wing.'] if t<15 else ['Then came another.'] if t<20 else ['The bird lifted off the page.'] if t<25 else ['The maker kept the stub.','Tomorrow, another bird.'])
    for i,line in enumerate(lines):d.text((360,972+55*i),line,font=body,anchor='mt',fill=ink)
    d.line((62,1172,658,1172),fill='#b7a991');d.ellipse((62,1195,70,1203),fill=red)
    d.line((83,1199,83+570*t/30,1199),fill=red,width=2)
    return im
out=Path(__file__).with_name('the-last-line.mp4')
p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','24','-i','-','-an','-c:v','libx264','-threads','4','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
for n in range(720):p.stdin.write(draw(n).tobytes())
p.stdin.close();assert p.wait()==0
