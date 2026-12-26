"""Lind with a screen instead of the old photo, and the seal as it opens."""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as N
import scenes as C
from ship3d import render
W,H=C.W,C.H; yy,xx=np.mgrid[0:H,0:W].astype(float); scr=lambda a,b:1-(1-a)*(1-np.clip(b,0,1))
F=lambda im:np.asarray(im.convert("RGB")).astype(float)/255; I=lambda a:Image.fromarray((a*255).clip(0,255).astype("uint8"))
def warp(src,quad):
    w,h=src.size; A=[];B=[]
    for (x,y),(u,v) in zip(quad,((0,0),(w,0),(w,h),(0,h))): A+=[[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]]; B+=[u,v]
    return src.transform((W,H),Image.PERSPECTIVE,np.linalg.solve(np.array(A,float),np.array(B,float)),Image.BICUBIC)
HAND=[(640,590),(712,611),(766,613),(786,619),(801,623),(811,629),(814,637),(812,645),(816,651),(818,657),(815,664),(806,668),(790,669),(790,740),(640,740)]
def lind():
    im=C.pic(7); q=[(793,541),(925,558),(873,674),(752,645)]; w,h=560,440; s=Image.new("RGBA",(w,h),(16,20,24,255)); d=ImageDraw.Draw(s); d.rounded_rectangle([6,6,w-7,h-7],24,fill=(38,44,50),outline=(96,106,112),width=5); d.rectangle([34,34,w-35,h-35],fill=(5,44,50))
    for k in range(60,w-40,50): d.line([(k,34),(k,h-35)],fill=(10,66,72),width=2)
    for k in range(60,h-40,50): d.line([(34,k),(w-35,k)],fill=(10,66,72),width=2)
    r=render(C.SP,-22,60,0,330); r=r.crop(r.getbbox()); s.paste(r,((w-r.width)//2,(h-r.height)//2),r); d.rectangle([34,34,w-35,h-35],outline=(90,235,225),width=5); d.line([(50,h-55),(210,h-55)],fill=(90,235,225),width=8); d.ellipse([w-80,50,w-56,74],fill=(255,150,50))
    L=warp(s,q); keep=Image.new("L",(W,H),255); ImageDraw.Draw(keep).polygon(HAND,fill=0); keep=keep.filter(ImageFilter.GaussianBlur(.8))
    old=C.poly([(790,540),(925,556),(870,675),(800,672),(765,612)],blur=0); a=np.asarray(im).astype(float).copy(); k=(np.asarray(old)>0)&(np.asarray(keep)>128); a[k]=np.array([24,22,25]); im=I(N.gaussian_filter(a,(1,1,0))/255*k[...,None]+F(im)*(~k)[...,None]) # jacket behind the photo
    al=Image.fromarray((np.asarray(L.getchannel("A")).astype(float)*np.asarray(keep)/255).astype("uint8")); im.paste(L.convert("RGB"),(0,0),al)
    f=F(im); g=np.exp(-(((xx-835)/120)**2+((yy-600)/95)**2)); f=scr(f,(g*.16)[...,None]*np.array([.2,1,.95])); m=C.poly([(745,585),(785,525),(940,545),(885,690),(745,690)],blur=9); hm=N.gaussian_filter((np.asarray(keep)>128).astype(float),3); return I(f),Image.fromarray((np.asarray(m)*np.clip(hm*2-1,0,1)).astype('uint8'))
R=dict(A=(789,476,461,154),B=(789,437,314,103),C=(789,425,253,80),D=(790,399,124,42))
inside=lambda k,dy=0,s=1.:((xx-R[k][0])/(R[k][2]*s))**2+((yy-R[k][1]+dy)/(R[k][3]*s))**2<1
def seal():
    src=F(C.pic(4)); g=np.random.default_rng(6); P=np.array([1,.22,.72]); f=src.copy(); f*=np.array([.86,.74,.94]); d=np.hypot((xx-790)/1.25,yy-330); lum=src.mean(-1,keepdims=True); f=scr(f,np.exp(-d/300)[...,None]*(.05+1.7*lum)*P)
    cx,cy,rx,ry=R["A"]; u,v=(xx-cx)/rx,(yy-cy)/ry; r=np.hypot(u,v); th=np.arctan2(v,u); hole=N.gaussian_filter((r<1).astype(float),1.2)[...,None]
    sw=.5+.5*np.sin(3*th+9*np.log(r+.08)); sw2=.5+.5*np.sin(5*th+13*np.log(r+.1)+1); b=np.clip(1.15-r,0,1)**.7*(.35+.5*sw**2+.35*sw2**3); pit=np.array([.20,.02,.13])+b[...,None]*np.array([1,.25,.75])+(np.exp(-(r/.33)**2))[...,None]*np.array([1,.85,.95]); f=f*(1-hole)+pit.clip(0,1)*hole
    def ring(o,i,up):  # lift the stone between two grooves, with a dark side under it lit from below
        nonlocal f
        m=(inside(o,0,.985)&~inside(i,0,1.03)).astype(float); sh=lambda a,dy:N.shift(a,(-dy,0)+((0,) if a.ndim==3 else ()),order=1)
        for t in range(26,0,-2): e=N.gaussian_filter(sh(m,up-t),.7)[...,None]; f=f*(1-e)+np.array([.10+.02*t,.04+.004*t,.08+.013*t])*e
        e=N.gaussian_filter(sh(m,up),.7)[...,None]; top=sh(src*m[...,None],up)*np.array([1.15,.8,1.05]); f=f*(1-e)+np.where(e>.02,top/np.maximum(e,.05)*1.,0).clip(0,1)*e
    def halo(k,up,a): q=np.sqrt(((xx-R[k][0])/R[k][2])**2+((yy-R[k][1]+up)/R[k][3])**2); return a*np.exp(-((q-1)/.05)**2)
    ring("A","B",34); f=scr(f,halo("B",20,.75)[...,None]*P); ring("B","C",92); f=scr(f,halo("C",80,.6)[...,None]*P); ring("C","D",158)
    top=240; bw=70+np.clip(cy-yy,0,None)*.17; n=N.gaussian_filter(g.random((H,W)),(40,5)); n=(n-n.mean())/n.std(); on=1/(1+np.exp((yy-(R["D"][1]-150))/9)); bx=xx-790-16*np.sin(yy/47)
    f=scr(f,(np.exp(-(bx/(bw*2.1))**2)*.42*on)[...,None]*P); f=scr(f,(np.exp(-(bx/bw)**2)*(.75+.2*n)*on)[...,None]*np.array([1,.45,.85])); f=scr(f,(np.exp(-(bx/(bw*.35))**2)*on)[...,None]*np.array([1,.93,.98]))
    for i,(y0,a) in enumerate(((205,.8),(140,.6),(80,.45),(28,.3))):  # the song: rings of light travelling up the beam
        q=np.sqrt(((xx-790)/(190+75*i))**2+((yy-y0)/(38+11*i))**2); f=scr(f,(a*np.exp(-((q-1)/.028)**2))[...,None]*np.array([1,.55,.9]))
    im=I(f); D=ImageDraw.Draw(im)
    for _ in range(26):  # broken pieces of the middle stone
        a,rr=g.uniform(0,6.28),g.uniform(60,330); X,Y=790+rr*np.cos(a),215+rr*.55*np.sin(a)-g.uniform(0,60); s=g.uniform(5,20)*(1 if rr>120 else .7); pts=[(X+s*np.cos(t)*g.uniform(.6,1.1),Y+s*.75*np.sin(t)*g.uniform(.6,1.1)) for t in np.linspace(0,6.28,7)[:-1]]; D.polygon(pts,fill=(44,26,38)); D.line(pts[:3],fill=(255,120,205),width=2)
    # Saarinen stays as painted, only with pink light on the side that faces the seal
    pr=C.poly([(1050,600),(1110,592),(1135,640),(1135,705),(1105,730),(1070,725),(1078,665),(1050,650)],blur=5); k=F(pr); e=F(im); e=e*(1-k)+scr(src,(np.clip((1100-xx)/50,0,1)*.35)[...,None]*lum*P)*k; m=Image.new("L",(W,H),255); m=Image.fromarray((255-np.asarray(pr)).astype("uint8")); return I(e),m
if __name__=="__main__":
    a,_=lind(); a.crop((560,440,1080,760)).resize((1040,640),Image.LANCZOS).save("lind_guide.png"); seal()[0].save("seal_guide.png")
