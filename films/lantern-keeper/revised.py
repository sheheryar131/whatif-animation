"""Render the contact-and-gait revision alongside the original. Requires Pillow, numpy, scipy and ffmpeg."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter,ImageEnhance
import numpy as np, math, subprocess
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
R=Path(__file__).parent
W,H=1440,810
art=Image.open(R/'harbor.jpg').convert('RGB').resize((W,H))
def keyed(file):
    im=Image.open(R/file).convert('RGB');z=np.array(im).astype(float)
    g=z[:,:,1]-np.maximum(z[:,:,0],z[:,:,2]);a=np.uint8(255*np.clip((70-g)/58,0,1))
    z[:,:,1]=np.minimum(z[:,:,1],np.maximum(z[:,:,0],z[:,:,2])+8)
    im=Image.fromarray(z.astype('uint8'));im.putalpha(Image.fromarray(a));return im
hand=keyed('hand.png');kid=keyed('keeper.png').resize((240,240))
def piece(poly):
    mask=Image.new('L',kid.size);ImageDraw.Draw(mask).polygon(poly,fill=255)
    out=kid.copy();out.putalpha(Image.fromarray(np.minimum(np.asarray(mask),np.asarray(kid.getchannel('A')))));return out
left=piece([(0,153),(89,164),(115,177),(100,239),(0,239)])
right=piece([(109,174),(146,153),(239,166),(239,239),(106,239)])
body=kid.copy();b=np.array(body);b[(np.array(left)[:,:,3]>0)|(np.array(right)[:,:,3]>0),3]=0;body=Image.fromarray(b)
def ease(x):
    x=max(0,min(1,x));return x*x*(3-2*x)
def pos(t):
    # World units are 960 x 540. Gaps between strokes are pencil lifts.
    routes=[(0,2.8,[(88,442),(194,442),(322,441),(433,443),(570,441),(750,441)]),
        (3.15,4.9,[(746,426),(592,425),(460,426),(320,424),(158,426),(94,425)]),
        (5.35,8.0,[(93,426),(95,366),(52,330),(73,306),(45,270),(42,221),(13,204),(63,161),(135,148),(200,175),(233,202)]),
        (8.45,11.1,[(234,202),(321,177),(394,150),(486,121),(564,105),(613,106),(625,79),(655,68),(680,81),(688,104),(674,128),(649,134),(622,121)]),
        (11.55,14.7,[(704,398),(724,380),(733,317),(739,235),(735,221),(737,195),(761,174),(785,197),(787,223),(779,235),(786,310),(798,390)])]
    prev=routes[0][2][0];end=0
    for st,en,points in routes:
        if t<st:
            u=ease((t-end)/(st-end));return np.array(prev)*(1-u)+np.array(points[0])*u,math.sin(math.pi*u)
        if t<=en:
            pts=np.array(points);length=np.linalg.norm(np.diff(pts,axis=0),axis=1);s=ease((t-st)/(en-st))*sum(length);k=min(len(length)-1,np.searchsorted(np.cumsum(length),s))
            return pts[k]+(pts[k+1]-pts[k])*((s-sum(length[:k]))/length[k]),0
        prev=points[-1];end=en
    u=ease((t-end)/1.1);return np.array(prev)+[360*u,-150*u],u
# Travel time for pigment spreading away from each actual point of contact.
Y,X=np.mgrid[:H,:W].astype('float32')/1.5
noise=np.random.default_rng(4).normal(0,1,(H,W)).astype('float32')
arrival=np.full((H,W),40,dtype='float32')
for t in np.arange(0,14.71,.065):
    pt,lift=pos(t)
    if lift:continue
    speed=25 if t<5 else 121
    dist=np.hypot(X-pt[0],Y-pt[1])
    arrival=np.minimum(arrival,t+dist/speed)
arrival+=.045*noise+.15*np.sin(X/19+np.sin(Y/32))
paper=Image.fromarray(np.uint8(np.clip(np.array([242,228,200])+((noise*2.6+3*np.sin(X/210))[:,:,None]),0,255)))
# Static lantern window is dark until the keeper gets inside.
dark=art.copy();d=ImageDraw.Draw(dark);d.rounded_rectangle((1120,299,1163,330),radius=7,fill='#655240')
dark=Image.blend(art,dark,.72)
def frame(t):
    m=Image.fromarray(np.uint8(255*np.clip((t-arrival)*2.7,0,1)))
    im=Image.composite(dark,paper,m).convert('RGBA');d=ImageDraw.Draw(im)
    # Accumulating fine graphite marks trace the two hand-drawn rails.
    for start,stop in [(0,2.8),(3.15,4.9)]:
        if t>start:
            pts=[tuple(pos(q)[0]*1.5) for q in np.linspace(start,min(t,stop),75)]
            d.line(pts,fill=(87,66,43),width=2)
    # Pose follows distance, keeping the feet at rest during pauses.
    walk=ease((t-4)/16.6);x=104+635*walk;approach=ease((t-20.5)/2.0)
    x+=14*approach;feet=443-49*approach
    ht=126-39*walk-41*approach;phase=(x-104)/21*math.pi
    motion=min(1,walk*40,(1-walk)*40)+.65*math.sin(approach*math.pi)
    a=math.sin(phase)*motion
    if t<22.6:
        # The rear and near legs swing on opposite phases under the coat.
        layer=Image.new('RGBA',kid.size)
        for leg,pivot,angle in [(right,(134,163),14-30*a),(left,(76,162),-17+29*a)]:
            layer.alpha_composite(leg.rotate(angle,Image.Resampling.BICUBIC,center=pivot))
        layer.alpha_composite(body)
        w=int(ht*1.5);spr=layer.resize((w,w),Image.Resampling.LANCZOS)
        if approach>.65:spr.putalpha(spr.getchannel('A').point(lambda v:int(v*(1-ease((approach-.65)/.35)))))
        bob=3*motion*math.cos(phase*2);xx=int(x*1.5-w/2);yy=int((feet+bob)*1.5-w)
        d.ellipse((x*1.5-w*.22,feet*1.5-1,x*1.5+w*.22,feet*1.5+3),fill='#907856')
        im.alpha_composite(spr,(xx,yy))
    if t<15.9:
        pt,l=pos(t);ang=3*math.sin(t*2.1)+6*l
        # Rotate the photographed grip around the nib, including its shadow.
        sz=(int(hand.width*1.32),int(hand.height*1.32));h=hand.resize(sz,Image.Resampling.BICUBIC)
        nib=(round(sz[0]*.09),round(sz[1]*.925));h=h.rotate(ang,Image.Resampling.BICUBIC,center=nib)
        at=(round(pt[0]*1.5)-nib[0],round((pt[1]-18*l)*1.5)-nib[1])
        sh=Image.new('RGBA',sz,(51,35,21));sh.putalpha(h.getchannel('A').filter(ImageFilter.GaussianBlur(4+6*l)).point(lambda v:int(v*.16)))
        im.alpha_composite(sh,(at[0]+6,at[1]+9+int(15*l)));im.alpha_composite(h,at)
    if t>22.4:
        night=ease((t-22.4)/3)
        im=Image.blend(im,Image.new('RGBA',im.size,(30,46,79,255)),.29*night)
        glow=Image.new('RGBA',im.size);g=ImageDraw.Draw(glow);p=(1142,312)
        sweep=math.cos((t-24.2)*1.55);reach=1250*sweep
        g.polygon([p,(p[0]+reach,305-38*abs(sweep)),(p[0]+reach,320+39*abs(sweep))],fill=(255,228,156,int(92*night*abs(sweep))))
        g.ellipse((1126,296,1158,328),fill=(255,234,145,int(249*night)))
        for j in range(15):
            xx=1142+reach*.40+16*math.sin(t*3+j);yy=725+j*4
            g.line((xx-12-j,yy,xx+12+j,yy),fill=(255,215,133,int(55*night)),width=2)
        im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(4)))
    # Cut to the walking feet and follow at their pace, then cut wide for the beacon.
    if t<5:z=1.38;cx=min(510,310+30*t);cy=348
    elif t<15.7:z=1.06;cx=480;cy=270
    elif t<22.6:z=1.64;cx=min(760,max(300,x+34));cy=356
    else:z=1.08-.08*ease((t-24)/5);cx=480;cy=270
    cw=W/z;ch=H/z;lx=np.clip(cx*1.5-cw/2,0,W-cw);ty=np.clip(cy*1.5-ch/2,0,H-ch)
    return im.convert('RGB').resize((W,H),Image.Resampling.BICUBIC,box=(lx,ty,lx+cw,ty+ch))
if __name__=='__main__':
    p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1440x810','-r','24','-i','-','-an','-c:v','libx264','-threads','4','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(R/'keeper-revised.mp4')],stdin=subprocess.PIPE)
    for i in range(720):p.stdin.write(frame(i/24).tobytes())
    p.stdin.close();assert p.wait()==0
