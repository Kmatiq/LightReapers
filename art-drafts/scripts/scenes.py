"""Guides for the three intro pictures. Each returns (guide, mask) in full picture size."""
import json
import numpy as np
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as N
from scipy.optimize import least_squares
from ship3d import render
S=Path(__file__).parent; A=S.parent/"ships/concept"; SP=A/"skepp/solsmeden.webp"; W,H=1600,893
pic=lambda n: Image.open(A/f"intro/{n}.webp").convert("RGB")
def poly(*ps,blur=8):
    m=Image.new("L",(W,H),0); d=ImageDraw.Draw(m); [d.polygon(p,fill=255) for p in ps]; return m.filter(ImageFilter.GaussianBlur(blur)) if blur else m
def glow(im,x,y,r,c,a):
    yy,xx=np.mgrid[0:H,0:W]; g=np.exp(-((xx-x)**2+(yy-y)**2)/(2*r*r))[...,None]*a; f=np.asarray(im).astype(float)/255; c=np.array(c)/255
    return Image.fromarray(((1-(1-f)*(1-g*c))*255).clip(0,255).astype("uint8"))
OLD6=[(262,330),(395,300),(560,318),(660,335),(880,345),(1060,425),(1200,455),(1385,545),(1385,640),(1250,680),(1165,720),(1070,715),(1030,755),(890,755),(890,660),(660,625),(370,580),(280,535)]
def plate6():
    im=pic(6); m=poly(OLD6,blur=0); a=np.asarray(im).astype(float).copy(); k=np.asarray(m)>0; g=np.random.default_rng(2)
    ground=np.array([[30,42,44]])*(.8+.4*N.gaussian_filter(g.random((H,W)),6)[...,None]/.5*.5); hor=330
    far=np.array([[44,56,58]])*(.75+.5*N.gaussian_filter(g.random((H,W)),12)[...,None])
    yy=np.mgrid[0:H,0:W][0]; t=np.clip((yy-430)/80,0,1)[...,None]; f=far*(1-t)+ground*t; a[k]=f[k]
    b=N.gaussian_filter(a,(5,5,0)); e=N.binary_dilation(k,iterations=5)&~N.binary_erosion(k,iterations=5); a[e]=b[e]
    return Image.fromarray(a.clip(0,255).astype("uint8")),m.filter(ImageFilter.MaxFilter(21)).filter(ImageFilter.GaussianBlur(6))
def ship6(bg):
    r=render(SP,24,27,0,760); bx=r.getbbox(); r=r.crop(bx); x,y=int(815-r.width/2),int(515-r.height/2); al=r.getchannel("A")
    sh=Image.new("L",(W,H),0); f=al.resize((r.width,int(r.height*.8))); sh.paste(f,(x-8,y+105)); sh=sh.filter(ImageFilter.GaussianBlur(11)).point(lambda v:int(v*.8)); im=bg.copy(); im.paste((6,9,11),(0,0),sh)
    d=ImageDraw.Draw(im)
    for gx,gy in((.80,.66),(.30,.62),(.40,.40)):  # landing legs
        X,Y=x+gx*r.width,y+gy*r.height; d.line([(X,Y),(X,Y+88)],fill=(92,98,100),width=11); d.ellipse([X-17,Y+76,X+17,Y+98],fill=(30,32,34)); d.line([(X-3,Y),(X-3,Y+80)],fill=(150,155,156),width=3)
    t=np.asarray(r).astype(float); t[...,:3]*=np.array([.93,.96,.98]); im.paste(Image.fromarray(t.astype("uint8")),(x,y),al)
    m=Image.new("L",(W,H),0); m.paste(al,(x,y)); d=ImageDraw.Draw(m); d.rectangle([x+.25*r.width,y+.5*r.height,x+.86*r.width,y+r.height+75],fill=255)
    return im,m.filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.GaussianBlur(7))
def plate8():
    im=pic(8); a=np.asarray(im).astype(float); src=np.asarray(im.crop((0,0,560,330)).transpose(Image.FLIP_TOP_BOTTOM).resize((1150,893),Image.LANCZOS)).astype(float); b=a.copy(); b[:,:1150]=src
    m=poly([(0,560),(470,440),(520,300),(820,250),(1000,420),(1020,640),(880,893),(0,893)],blur=0); k=N.gaussian_filter((np.asarray(m)>0).astype(float),28)[...,None]
    o=Image.fromarray((a*(1-k)+b*k).clip(0,255).astype("uint8")); o=glow(o,745,410,190,(255,150,60),.75); o=glow(o,745,410,75,(255,225,160),.95)
    return o,m.filter(ImageFilter.MaxFilter(41)).filter(ImageFilter.GaussianBlur(16))
def ship8(bg):
    r=render(SP,-33,42,-16,520); r=r.crop(r.getbbox()); cx,cy=745,500; x,y=int(cx-r.width/2),int(cy-r.height/2); w,h=r.size
    eng=[(x+.025*w,y+.435*h),(x+.15*w,y+.70*h)]; tr=Image.new("RGB",(W,H)); d=ImageDraw.Draw(tr); u=np.array([-np.cos(np.radians(33)),np.sin(np.radians(33))*.75]); u/=np.hypot(*u); g=np.random.default_rng(4)
    for X,Y in eng:
        for wd,c in((44,(150,55,10)),(26,(235,120,30)),(12,(255,225,160))):
            L=620*(1 if wd>20 else .55); n=np.array([-u[1],u[0]]); p=np.array([X,Y]); q=p+u*L; d.polygon([tuple(p+n*wd/2),tuple(q+n*wd*.12),tuple(q-n*wd*.12),tuple(p-n*wd/2)],fill=c)
        for _ in range(60): p=np.array([X,Y])+u*g.uniform(60,700)+np.array([-u[1],u[0]])*g.normal(0,26); d.ellipse([p[0]-1.6,p[1]-1.6,p[0]+1.6,p[1]+1.6],fill=(255,170,80))
    tr=tr.filter(ImageFilter.GaussianBlur(7)); f=np.asarray(bg).astype(float)/255; t=np.asarray(tr).astype(float)/255; im=Image.fromarray(((1-(1-f)*(1-t))*255).astype("uint8")); im.paste(r,(x,y),r.getchannel("A"))
    for X,Y in eng: im=glow(im,X-4,Y+3,15,(255,190,90),1.); im=glow(im,X-4,Y+3,7,(255,250,230),1.)
    m=Image.new("L",(W,H),0); m.paste(r.getchannel("A"),(x,y)); d=ImageDraw.Draw(m)
    for X,Y in eng: q=np.array([X,Y])+u*640; d.line([(X,Y),tuple(q)],fill=255,width=70)
    return im,m.filter(ImageFilter.MaxFilter(21)).filter(ImageFilter.GaussianBlur(9))
# ---- Earth
LIMB=np.array([(370,98),(720,190),(890,350),(985,540),(1022,700)],float)
CP=[(25.1,-80.9,415,525),(22.9,-109.9,110,552),(21.5,-87,345,575),(-7,-34.8,872,820),(18.2,-66.5,572,597),(9,-79.5,430,712),(41.7,-70.2,497,345)]
def globe():
    c=least_squares(lambda p:np.hypot(LIMB[:,0]-p[0],LIMB[:,1]-p[1])-p[2],[430,750,620]).x
    def proj(la,lo,p):
        la,lo=np.radians(la),np.radians(np.asarray(lo)-p[1]); l0=np.radians(p[0]); D=p[3]
        X=np.cos(la)*np.sin(lo); Y=np.cos(l0)*np.sin(la)-np.sin(l0)*np.cos(la)*np.cos(lo); Z=np.sin(l0)*np.sin(la)+np.cos(l0)*np.cos(la)*np.cos(lo)
        k=np.sqrt(D*D-1)/(D-Z); r=np.radians(p[2]); X,Y=X*k,Y*k; return c[0]+c[2]*(X*np.cos(r)-Y*np.sin(r)),c[1]-c[2]*(X*np.sin(r)+Y*np.cos(r)),Z-1/D
    q=np.array(CP); f=lambda p:np.concatenate([proj(q[:,0],q[:,1],p)[0]-q[:,2],proj(q[:,0],q[:,1],p)[1]-q[:,3]])
    p=least_squares(f,[20,-80,0,4],bounds=([-60,-140,-60,1.3],[70,-20,60,60])).x; return c,p,lambda la,lo:proj(la,lo,p),np.abs(f(p)).max()
def land(proj):
    t=json.load(open(S/"geo/land.json")); s,o=np.array(t["transform"]["scale"]),np.array(t["transform"]["translate"]); arcs=[np.cumsum(np.array(a),0)*s+o for a in t["arcs"]]; out=[]
    for g in t["objects"]["land"]["geometries"]:
        for pg in g["arcs"]:
            L=np.concatenate([arcs[i] if i>=0 else arcs[~i][::-1] for i in pg[0]]); L=np.concatenate([np.linspace(a,b,max(2,int(np.hypot(*(b-a))/1.5)),endpoint=False) for a,b in zip(L[:-1],L[1:])]) if len(L)>1 else L
            x,y,z=proj(L[:,1],L[:,0]); out.append((L,x,y,z))
    return out
def earth():
    im=pic(1); G,p,pr,err=globe(); a=np.asarray(im).astype(float); yy,xx=np.mgrid[0:H,0:W]; dx,dy=xx-G[0],yy-G[1]; rho=np.hypot(dx,dy); th=np.degrees(np.arctan2(dy,dx))
    prof=np.zeros((900,3))
    for r in range(505,660): k=(np.abs(rho-r)<1)&(th>-1)&(th<6); prof[r]=np.median(a[k],0)
    prof[:505]=np.array([3,7,18])+(prof[505]-np.array([3,7,18]))*(np.clip((np.arange(505)-380)/125,0,1)[:,None]**2); prof=N.gaussian_filter1d(prof,3,axis=0)
    g=np.random.default_rng(5); cl=N.zoom(g.random((H//40+2,W//70+2)),(H/(H//40+2),W/(W//70+2)),order=3)[:H,:W]; f=prof[np.clip(rho,0,899).astype(int)]*(.85+.3*cl)[...,None]
    m=poly([(655,420),(740,425),(890,455),(905,560),(840,730),(780,705),(660,560)],[(585,330),(690,300),(760,330),(770,440),(600,420)],[(860,370),(915,370),(1000,560),(1018,740),(1016,830),(975,830),(930,640),(880,520)],blur=0); k=N.gaussian_filter((np.asarray(m)>0).astype(float),20)[...,None]*(rho<G[2]-4)[...,None]
    a=a*(1-k)+f*k; L=Image.new("L",(W,H),0); d=ImageDraw.Draw(L)
    for q,x,y,z in land(pr):
        v=(z>0)&(q[:,0]>-19)&(q[:,1]<62)
        if v.sum()>2: d.polygon(list(zip(x[v],y[v])),fill=255)
    l=N.gaussian_filter(np.asarray(L).astype(float)/255,1.5)[...,None]*.5; a=a*(1-l)+np.array([52,62,60])*l
    for la,lo,s in((14.7,-17.4,5),(33.6,-7.6,5),(38.7,-9.1,5),(40.4,-3.7,4),(5.3,-4,4),(8.5,-13.2,3),(6.3,-10.8,3),(28.1,-15.4,3),(53.3,-6.3,4),(51.5,-.5,5),(12.6,-8,3)):
        x,y,z=pr(np.array([la]),np.array([lo]))
        if z[0]>0: e=np.exp(-((xx-x[0])**2+(yy-y[0])**2)/(2*(s*.55)**2))[...,None]; a=a+e*np.array([255,165,60])*.8
    return Image.fromarray(a.clip(0,255).astype("uint8")),m.filter(ImageFilter.MaxFilter(41)).filter(ImageFilter.GaussianBlur(14))
if __name__=="__main__":
    a,_=plate6(); b,_=ship6(a); c,_=plate8(); d,_=ship8(c)
    s=Image.new("RGB",(1600,1340)); [s.paste(q.resize((800,446)),(i%2*800,i//2*446)) for i,q in enumerate((a,b,c,d))]
    s.paste(earth()[0].resize((800,446)),(800,892)); G,p,pr,err=globe(); print("limb",G,"view",p,"worst control point px",err); e=pic(1); D=ImageDraw.Draw(e)
    for L,x,y,z in land(pr):
        for i in range(len(x)-1):
            if z[i]>0 and z[i+1]>0: D.line([(x[i],y[i]),(x[i+1],y[i+1])],fill=(0,255,120),width=2)
    D.ellipse([G[0]-G[2],G[1]-G[2],G[0]+G[2],G[1]+G[2]],outline=(255,0,0)); s.paste(e.resize((800,446)),(0,892)); s.save("scenes.png")
