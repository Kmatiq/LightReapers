# Small height-field "clay models" of the figures seen from above: gives a lit colour sketch and a depth map.
import numpy as np
from PIL import Image
def model(n,w,h):
    s=min(w,h)*.42; yy,xx=np.mgrid[0:h,0:w]; x=(xx-w/2)/s; y=(yy-h/2)/s
    Z=np.zeros((h,w)); C=np.zeros((h,w,3)); C[:]=(0,190,0)
    def put(z,m,c,var=None):
        c=np.array([int(c[i:i+2],16) for i in(1,3,5)],float); k=m&(z>Z); Z[k]=z[k]; C[k]=c
    def ell(cx,cy,rx,ry,z,t,c,a=0):
        a=np.radians(a); u=(x-cx)*np.cos(a)+(y-cy)*np.sin(a); v=-(x-cx)*np.sin(a)+(y-cy)*np.cos(a); q=1-(u/rx)**2-(v/ry)**2
        put(z+t*np.sqrt(np.clip(q,0,1)),q>0,c)
    def cap(x0,y0,x1,y1,r,z,c,r1=None):
        r1=r1 or r; dx,dy=x1-x0,y1-y0; t=np.clip(((x-x0)*dx+(y-y0)*dy)/(dx*dx+dy*dy),0,1); d=np.hypot(x-x0-t*dx,y-y0-t*dy); R=r+(r1-r)*t
        put(z+np.sqrt(np.clip(R*R-d*d,0,None)),d<R,c)
    def robe(cx,cy,rx,ry,z,c,trim,k=11,back=0.,amp=.045,cut=None):
        a=np.arctan2(y-cy,x-cx); q=np.hypot((x-cx)/rx,(y-cy)/ry)
        edge=1+.05*np.cos(a*k+1)+back*np.clip(np.sin(a),0,1)**2
        if cut: edge=edge/np.maximum(np.cos((a+np.pi/2)%(2*np.pi/cut)-np.pi/cut),.5)*np.cos(np.pi/cut)
        r=q/edge; f=amp*np.cos(a*k+np.sin(a*3)+r*1.5)*np.clip(r*1.5,0,1)
        zz=z+.42*np.sqrt(np.clip(1-r*r*.96,0,1))+f
        put(zz,r<1,c); C[(r<1)&(r>.92)&(np.abs(Z-zz)<1e-9)]=[int(trim[i:i+2],16) for i in(1,3,5)]
    G="#c79c3e"; H="#23282f"
    if n=="usher":
        robe(0,.3,.5,.52,.05,"#66707c",G,9,.35); ell(-.33,.02,.25,.2,.42,.2,"#7b8591",-15); ell(.33,.02,.25,.2,.42,.2,"#7b8591",15)
        cap(-.42,-.05,-.2,-.42,.085,.42,"#66707c",.06); cap(.45,-.05,.3,-.45,.085,.42,"#66707c",.06); cap(.02,-.95,-.02,.0,.03,.5,G); cap(.3,-.45,.03,-.5,.05,.45,H); cap(-.2,-.42,.02,-.32,.05,.45,H)
        ell(0,-.95,.06,.09,.5,.1,"#ffd98a"); ell(0,.05,.27,.24,.6,.1,G); ell(0,.02,.185,.2,.7,.22,H); cap(-.08,-.12,.08,-.12,.022,.86,"#ffe2a0")
    elif n=="notary":
        robe(0,.32,.78,.6,.05,"#5f6975",G,13,.08); ell(-.42,.08,.32,.24,.42,.2,"#757f8b",-12); ell(.42,.08,.32,.24,.42,.2,"#757f8b",12)
        cap(-.52,.0,-.3,-.42,.13,.42,"#5f6975",.1); cap(.52,.0,.3,-.42,.13,.42,"#5f6975",.1); ell(-.29,-.47,.065,.07,.5,.08,H); ell(.29,-.47,.065,.07,.5,.08,H)
        cap(-.3,.5,.35,.75,.05,.42,G)
        m=(np.abs(x)<.46)&(np.abs(y+.76)<.2); put(np.full_like(Z,.75),m,"#3b444f")
        for i in range(4): put(np.full_like(Z,.76),(np.abs(x+.02*i)<.36-.04*(i%2))&(np.abs(y+.88-.08*i)<.013)&(np.sin(x*60+i*2)>-.5),"#7ff0ff")
        ell(0,.1,.2,.22,.72,.22,H); cap(-.08,-.06,.08,-.06,.022,.88,"#ffe2a0")
    elif n=="marshal":
        ell(0,.38,.52,.42,.1,.35,"#525b66"); ell(0,.55,.36,.22,.35,.2,"#69737f"); [cap(-.3+.04*i,.42+.1*i,.3-.04*i,.42+.1*i,.035,.68,"#7f8994" if i%2 else G) for i in range(4)]; 
        for q in(-1,1): ell(q*.48,.18,.32,.29,.4,.28,"#7f8994",q*12); ell(q*.48,.18,.2,.18,.6,.13,G); ell(q*.48,.18,.165,.15,.64,.12,"#7f8994"); cap(q*.6,.0,q*.4,-.4,.12,.4,"#6b7580",.09)
        r=np.hypot(x,y-.45); a=np.degrees(np.arctan2(y-.45,x)); m=(r<1.27)&(r>1.02)&(a>-152)&(a<-28); put(.75+.2*np.sqrt(np.clip(1-((r-1.145)/.125)**2,0,1)),m,"#d3a63c"); m2=(np.abs(r-1.145)<.025)&(a>-146)&(a<-34); put(np.full_like(Z,.99),m2,"#8a6a22")
        ell(0,-.7,.12,.12,.9,.14,"#f0cf78"); ell(0,.14,.2,.215,.72,.2,H); cap(-.09,-.02,.09,-.02,.022,.88,"#ffe2a0")
    elif n=="archivist":
        x=x/.84; y=y/.84
        for q in(-1,1):
            for t in(-1,1):
                m=(np.abs(x-q*.76)<.2)&(np.abs(y-t*.76)<.16); put(np.full_like(Z,.5),m,"#4a3a2a"); m=(np.abs(x-q*.76)<.17)&(np.abs(y-t*.76)<.135); put(np.full_like(Z,.53),m,"#39434e")
                for i in range(3): put(np.full_like(Z,.54),(np.abs(x-q*.76)<.12)&(np.abs(y-t*.76+.07-.07*i)<.014),"#7ff0ff")
        robe(0,0,.74,.74,.05,"#434c58",G,12,0,.05,6); r=np.hypot(x,y); put(.62-0*r,np.abs(r-.6)<.018,G)
        robe(0,.04,.5,.32,.3,"#5a6470",G,16,0,.03); ell(0,.05,.29,.26,.62,.1,G); ell(0,.0,.17,.23,.72,.24,"#ddd6c6"); cap(-.07,-.15,.07,-.15,.02,.9,"#ffcf6a")
    elif n=="cargo":
        m=(np.abs(x)<.5)&(np.abs(y)<.85); put(np.full_like(Z,.2),m,"#c9d0d6"); m=(np.abs(x)<.44)&(np.abs(y)<.78); put(np.full_like(Z,.25),m,"#6d757d")
        for t in(-1,1):
            m=(np.abs(x)<.45)&(np.abs(y-t*.39)<.37); put(np.full_like(Z,.6),m,"#f07818")
            for i in range(-4,5): put(np.full_like(Z,.66),m&(np.abs(x-i*.1)<.018),"#ffa04a")
            for q in(-1,1): ell(q*.6,t*.62,.17,.2,.3,.2,"#dfe4e8"); ell(q*.6,t*.62,.09,.11,.5,.05,"#343b42")
        ell(0,-.86,.14,.1,.4,.1,"#46e3c8")
    else:
        robe(0,.38,.44,.5,.05,"#ddd2b6",G,10,.55); robe(0,.06,.44,.25,.3,"#efe6cf",G,14,0,.025)
        cap(-.38,.0,-.05,-.42,.08,.42,"#ddd2b6",.05); cap(.38,.0,.28,-.32,.08,.42,"#ddd2b6",.05); cap(-.35,-.52,.72,-.2,.03,.5,"#a9853a")
        r=np.hypot((x-.0),(y+.05)); a=np.degrees(np.arctan2(y+.05,x)); th=.15*np.clip((a+170)/135,0,1); m=(a>-170)&(a<-14)&(r<.9)&(r>.9-th-.01); put(.6+.1*(r-.7),m,"#e9d9a6"); m=m&(r>.875); put(np.full_like(Z,.75),m,"#ffffff")
        ell(0,.0,.13,.25,.66,.26,"#f4eedf"); ell(0,-.13,.035,.05,.9,.05,"#2a241c")
    gy,gx=np.gradient(Z*s); nz=1/np.sqrt((gx*.8)**2+(gy*.8)**2+1); L=np.clip((gx*.8*.35+gy*.8*.5+.8)*nz,0,1.15)
    rng=np.random.default_rng(3); im=C*np.where(Z>0,.35+.75*L,1)[...,None]; im+=np.where(Z>0,1,0)[...,None]*rng.normal(0,9,(h,w,1))
    return Image.fromarray(np.clip(im,0,255).astype("uint8")),Image.fromarray(np.clip(np.where(Z>0,60+190*Z,0),0,255).astype("uint8")).convert("RGB")
