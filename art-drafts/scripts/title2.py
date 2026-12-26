"""Title picture with stronger light: sunburst, flames with sparks, warm rim light, smooth ship edges."""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as N
import scenes as C
from ship3d import render
W,H=C.W,C.H; SUN=(770,375); yy,xx=np.mgrid[0:H,0:W].astype(float)
scr=lambda a,b:1-(1-a)*(1-np.clip(b,0,1))
def ship():
    r=render(C.SP,-33,42,-16,1040); r=r.crop(r.getbbox()); a=np.asarray(r).astype(float)/255; a[...,:3]*=a[...,3:]; p=Image.fromarray((a*255).astype("uint8")).resize((r.width//2,r.height//2),Image.LANCZOS); a=np.asarray(p).astype(float)/255; a[...,:3]/=np.maximum(a[...,3:],1e-3); return a.clip(0,1)
def layout():
    s=ship(); h,w=s.shape[:2]; x,y=int(745-w/2),int(500-h/2); return s,x,y,w,h,[(x+.04*w,y+.365*h),(x+.15*w,y+.645*h)]
U=np.array([-.905,.425]); U/=np.hypot(*U); V=np.array([-U[1],U[0]])
def back(plate):
    f=np.asarray(plate).astype(float)/255; g=np.random.default_rng(11); dx,dy=xx-SUN[0],yy-SUN[1]; d=np.hypot(dx,dy); th=(np.degrees(np.arctan2(dy,dx))%360)
    ray=N.gaussian_filter1d(g.random(720),3.2,mode="wrap")**1; ray=(ray-ray.min())/np.ptp(ray); ray=np.interp(th*2,np.arange(720),ray)**2.2
    far=np.clip(1-np.hypot(xx-1120,yy-300)/300,0,1)*.8; fall=np.exp(-d/250)*(1-far)
    f=f*(.72+.28*np.exp(-d/420))[...,None]; f=scr(f,(ray*fall*.85)[...,None]*np.array([1,.62,.25])); f=scr(f,(np.exp(-(d/170)**2)*.8)[...,None]*np.array([1,.66,.3])); f=scr(f,np.exp(-(d/75)**2)[...,None]*np.array([1,.95,.8]))
    f=scr(f,(np.exp(-(dy/5)**2)*np.exp(-np.abs(dx)/330)*.75*(1-far))[...,None]*np.array([1,.7,.4]))
    s,x,y,w,h,E=layout(); n=N.gaussian_filter(g.random((H,W)),(3,3)); n=(n-n.mean())/n.std(); 
    for X,Y in E:
        a=(xx-X)*U[0]+(yy-Y)*U[1]; b=(xx-X)*V[0]+(yy-Y)*V[1]; t=np.clip(a/760,0,1); on=1/(1+np.exp(-np.clip((a+2)/5,-40,40)))
        sx=N.gaussian_filter(g.random((260,60)),(3,1.2)); sx=(sx-sx.mean())/sx.std(); st=N.map_coordinates(sx,[np.clip(b*1.5+130,0,259),np.clip(a/26,0,59)],order=1)
        wd=15+62*t**.75; b2=b+st*(2+13*t); q=np.exp(-(b2/wd)**2); fl=np.clip(q*(1+.38*st),0,1.3)*on*(1-t)**.8
        f=scr(f,(np.exp(-(b/(wd*2.1))**2)*on*(1-t)*.42)[...,None]*np.array([1,.3,.06])); f=scr(f,fl[...,None]*np.array([1,.45,.1])); f=scr(f,(np.exp(-(b2/(wd*.45))**2)*on*np.clip(1-t*1.9,0,1))[...,None]*np.array([1,.86,.5]))
        f=scr(f,(np.exp(-(b/8)**2)*on*np.clip(1-a/190,0,1))[...,None]*np.array([1,1,.95]))
    im=Image.new("RGB",(W*2,H*2)); D=ImageDraw.Draw(im)
    for X,Y in E:
        for _ in range(230):
            a=g.uniform(40,900); b=g.normal(0,14+a*.12); p=np.array([X,Y])+U*a+V*b; L=g.uniform(3,20)*(.4+a/700); k=g.uniform(.45,1); D.line([tuple(p*2),tuple((p+U*L)*2)],fill=(int(255*k),int(g.uniform(130,215)*k),int(70*k)),width=int(g.integers(2,5)))
    sp=np.asarray(im.resize((W,H),Image.LANCZOS).filter(ImageFilter.GaussianBlur(.6))).astype(float)/255; f=scr(f,sp)
    m=Image.new("L",(W,H),0); D=ImageDraw.Draw(m)
    for X,Y in E: p=np.array([X,Y]); q=p+U*900; D.polygon([tuple(p+V*30),tuple(q+V*170),tuple(q-V*170),tuple(p-V*30)],fill=255)
    D.ellipse([SUN[0]-330,SUN[1]-250,SUN[0]+215,SUN[1]+300],fill=255)
    return Image.fromarray((f*255).clip(0,255).astype("uint8")),m.filter(ImageFilter.GaussianBlur(22))
def front(bg):
    s,x,y,w,h,E=layout(); f=np.asarray(bg).astype(float)/255; c,al=s[...,:3].copy(),s[...,3]; Y,X=np.mgrid[y:y+h,x:x+w].astype(float); dx,dy=SUN[0]-X,SUN[1]-Y; d=np.hypot(dx,dy)+1; ux,uy=dx/d,dy/d
    A=np.pad(al,12); sm=N.gaussian_filter(A,1); rim=np.zeros_like(al)
    for q in(3,6,9): rim+=np.clip(al-N.map_coordinates(sm,[Y-y+12+uy*q,X-x+12+ux*q],order=1),0,1)/3
    near=np.exp(-d/330); lum=c.mean(-1,keepdims=True); c=c*np.array([.76,.76,.80])+.08*c**2; c=c+(near*.42)[...,None]*np.array([1,.55,.2])*lum
    for ex,ey in E: c=c+(np.exp(-np.hypot(X-ex,Y-ey)/45)*.8)[...,None]*np.array([1,.5,.15])*(lum+.12)
    cx,cy=x+.445*w,y+.36*h; c=scr(c.clip(0,1),rim[...,None]*np.array([1,.8,.5])*1.15)
    f[y:y+h,x:x+w]=f[y:y+h,x:x+w]*(1-al[...,None])+c.clip(0,1)*al[...,None]
    for ex,ey in E: r=np.hypot(xx-ex+3,yy-ey-2); f=scr(f,(np.exp(-(r/30)**2)*.85)[...,None]*np.array([1,.6,.2])); f=scr(f,np.exp(-(r/11)**2)[...,None]*np.array([1,.97,.88]))
    r=np.hypot(xx-SUN[0],yy-SUN[1]); f=scr(f,(np.exp(-(r/120)**2)*.35)[...,None]*np.array([1,.75,.4]))  # light spills over the edge of the ship
    m=np.zeros((H,W)); m[y:y+h,x:x+w]=al; m=N.gaussian_filter((N.binary_dilation(m>.1,iterations=9)).astype(float),6)
    return Image.fromarray((f*255).clip(0,255).astype("uint8")),Image.fromarray((m*255).astype("uint8"))
if __name__=="__main__":
    b,_=back(C.plate8()[0]); front(b)[0].save("title2.png")
