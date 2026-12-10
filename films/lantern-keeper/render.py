from PIL import Image,ImageDraw,ImageFilter,ImageOps
import numpy as np, math, subprocess
from pathlib import Path
from scipy.ndimage import gaussian_filter
root=Path(__file__).resolve().parent
W,H=960,540
art=Image.open(root/'harbor.jpg').convert('RGB').resize((W,H),Image.Resampling.LANCZOS)
def key(name,width):
    src=Image.open(root/name).convert('RGB')
    src.thumbnail((width,width),Image.Resampling.LANCZOS)
    z=np.asarray(src).astype(float)
    excess=z[:,:,1]-np.maximum(z[:,:,0],z[:,:,2])
    alpha=np.clip((60-excess)/45,0,1)
    z[:,:,1]=np.minimum(z[:,:,1],np.maximum(z[:,:,0],z[:,:,2])+9)
    src=Image.fromarray(z.astype('uint8'));src.putalpha(Image.fromarray((255*alpha).astype('uint8')))
    return src
hand=key('hand.png',660)
actor=key('keeper.png',220);actor=actor.crop(actor.getbbox())
rng=np.random.default_rng(18)
Y,X=np.mgrid[:H,:W]
grain=rng.normal(0,3.2,(H,W)); fibers=gaussian_filter(grain,(.4,3))
texture=grain+fibers*1.4+4*np.sin(X/427)-7*((Y-230)/360)**2
paper=Image.fromarray(np.uint8(np.clip(np.array([242,226,195])+texture[:,:,None],0,255)))
graphite=ImageOps.colorize(ImageOps.invert(ImageOps.grayscale(art).filter(ImageFilter.FIND_EDGES)),black='#6c5945',white='#f0e1c6')
def smooth(x):
    x=min(1,max(0,x));return x*x*(3-2*x)
def field(a):return Image.fromarray(np.uint8(255*np.clip(a,0,1)))
noise=gaussian_filter(rng.normal(0,1,(H,W)),5)*95+grain
def follow(t):
    if t<5:
        u=smooth(t/5);return 100+730*u,440+5*math.sin(30*u)
    if t<15:
        u=(t-5)/10;return -45+1050*u,250-185*math.cos(8*math.pi*u)
    u=smooth((t-15)/2);return 1008+250*u,65-190*u
def frame(t):
    bx,by=follow(t)
    foundation=np.exp(-((Y-440)/23)**4)*np.clip((bx-X+noise)/12,0,1) if t<5 else np.exp(-((Y-440)/23)**4)
    advance=-45+1050*min(1,max(0,(t-5)/10))
    edge=advance-X+16*np.sin(Y/46+X/83)+noise
    sketch=field(np.maximum(foundation,np.clip((edge+35)/32,0,1)))
    color=field(np.maximum(.8*foundation,np.clip(edge/38,0,1)))
    im=Image.composite(art,Image.composite(graphite,paper,sketch),color).convert('RGBA')
    walk=smooth((t-4)/17);x=110+639*walk
    rise=smooth((t-20.5)/2.8);x+=10*rise
    feet=439-5*abs(math.sin(2*math.pi*t*1.5))*math.sin(math.pi*walk)-213*rise
    h=int(119-47*walk-51*rise)
    if t<23.2:
        sprite=actor.resize((round(actor.width*h/actor.height),h),Image.Resampling.LANCZOS)
        sprite=sprite.rotate(math.sin(t*9)*3*math.sin(math.pi*walk),Image.Resampling.BICUBIC,expand=True)
        shadow=Image.new('RGBA',im.size);dr=ImageDraw.Draw(shadow);dr.ellipse((x-h*.22,feet-2,x+h*.22,feet+4),fill=(61,46,39,65));im.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(2)))
        im.alpha_composite(sprite,(int(x-sprite.width*.5),int(feet-sprite.height)))
    if t<17:
        hx,hy=int(bx-660*.09),int(by-hand.height*.925)
        shadow=Image.new('RGBA',hand.size,(40,25,12));shadow.putalpha(hand.getchannel('A').point(lambda a:int(a*.17)).filter(ImageFilter.GaussianBlur(6)))
        im.alpha_composite(shadow,(hx+6,hy+9));im.alpha_composite(hand,(hx,hy))
    if t>22.5:
        u=smooth((t-22.5)/2);light=Image.new('RGBA',im.size);d=ImageDraw.Draw(light)
        ly=204;cy=ly+125*math.sin((t-23)*.86)
        d.polygon([(762,ly-4),(-15,cy-60),(-15,cy+60),(762,ly+4)],fill=(255,224,145,int(105*u)))
        d.ellipse((747,ly-12,777,ly+12),fill=(255,214,104,int(235*u)))
        im.alpha_composite(light.filter(ImageFilter.GaussianBlur(7)))
    zoom=1+.11*smooth((t-14)/10)-.11*smooth((t-26)/4)
    w=W/zoom;h=H/zoom;l=(W-w)*.8;top=(H-h)*.55
    return im.convert('RGB').crop((round(l),round(top),round(l+w),round(top+h))).resize((W,H),Image.Resampling.BICUBIC)
if __name__=='__main__':
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','960x540','-r','24','-i','-','-an','-c:v','libx264','-threads','4','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(root/'lantern-keeper.mp4')],stdin=subprocess.PIPE)
    for i in range(720):p.stdin.write(frame(i/24).tobytes())
    p.stdin.close();assert p.wait()==0
