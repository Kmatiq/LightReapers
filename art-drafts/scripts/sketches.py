"""Simple painted guides: draw(name) -> (colour sketch, depth map). Few, big shapes."""
import math,random
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
def draw(n):
    W,H=(1024,1024) if n=="prop_ice" else (1344,768); R=random.Random(n); K=2
    bg={"m_harvest":"#8a4a30","m_compact":"#3a434e","m_visitors":"#8a4a30","e4_rec2":"#4a3022","e4_order":"#2c1c14","e4_vega":"#4a2a1e","e1_r3":"#a08a64","e3_cell":"#2e343b","prop_ice":"#00c000"}[n]
    im=Image.new("RGB",(W*K,H*K),bg); dp=Image.new("L",(W*K,H*K),0 if n=="prop_ice" else 70); I=ImageDraw.Draw(im); D=ImageDraw.Draw(dp)
    S=lambda pts:[(x*K,y*K) for x,y in pts]
    def po(pts,c,z): I.polygon(S(pts),fill=c); D.polygon(S(pts),fill=z)
    def el(x,y,rx,ry,c,z): b=[(x-rx)*K,(y-ry)*K,(x+rx)*K,(y+ry)*K]; I.ellipse(b,fill=c); D.ellipse(b,fill=z)
    def re(x0,y0,x1,y1,c,z): po([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],c,z)
    def ln(pts,w,c,z=None):
        I.line(S(pts),fill=c,width=int(w*K),joint="curve")
        if z is not None: D.line(S(pts),fill=z,width=int(w*K),joint="curve")
    def glow(x,y,rx,ry,c,a,blur):
        nonlocal im,I
        m=Image.new("L",im.size,0); ImageDraw.Draw(m).ellipse([(x-rx)*K,(y-ry)*K,(x+rx)*K,(y+ry)*K],fill=int(a*255)); m=m.resize((W//2,H//2)).filter(ImageFilter.GaussianBlur(blur/2)).resize(im.size)
        im.paste(Image.new("RGB",im.size,c),(0,0),m); I=ImageDraw.Draw(im)
    def robed(x,top,bot,w,c,z,head="#d9c9a0",trim="#d2a83f",hz=None):
        h=bot-top; po([(x-w*.3,top+h*.16),(x+w*.3,top+h*.16),(x+w*.5,bot),(x-w*.5,bot)],c,z); ln([(x,top+h*.2),(x,bot)],4,trim); ln([(x-w*.5,bot-4),(x+w*.5,bot-4)],7,trim)
        el(x,top+h*.08,w*.17,h*.085,head,hz or z+25)
    def person(x,y,s,c,skin="#7a4a30",pack=None):
        po([(x-.22*s,y-.72*s),(x+.22*s,y-.72*s),(x+.26*s,y-.3*s),(x+.2*s,y),(x+.04*s,y),(x,y-.28*s),(x-.04*s,y),(x-.2*s,y),(x-.26*s,y-.3*s)],c,150); el(x,y-.86*s,.12*s,.14*s,skin,165)
        if pack: re(x-.19*s,y-.7*s,x+.19*s,y-.34*s,pack,185)
    if n=="m_harvest":
        re(0,0,W,430,"#2a2a30",70); re(0,600,W,H,"#7d3f26",85)
        for i in range(24):
            a=i*math.tau/24; r=235 if i%2 else 205; po([(672+130*math.cos(a-.07),250+130*math.sin(a-.07)),(672+r*math.cos(a),250+r*math.sin(a)),(672+130*math.cos(a+.07),250+130*math.sin(a+.07))],"#d9a02c",110)
        el(672,250,138,138,"#e8b53c",150); el(672,250,112,112,"#f3cc62",160)
        for q in(-1,1):
            x=672+q*430; robed(x,60,690,190,"#23262e",175)
            arc=[(672+q*(470-330*math.sin(t)),330-215*math.cos(t)-40*math.sin(t)) for t in[i*.1 for i in range(1,16)]]
            hand=(672+q*360,330); ln([(x-q*30,200),hand],34,"#4c5260",185); ln([(672+q*350,120),(672+q*365,520)],12,"#c9973a",190)
            blade=[(672+q*(350-u*230),120-60*math.sin(u*2.6)+u*u*70) for u in[i/14 for i in range(15)]]
            for i in range(14): ln(blade[i:i+2],26*(1-i/15)+3,"#f0dc9a",210)
        for i in range(5): person(432+i*120,735,120,"#d8a468",skin="#edc08c")
    elif n=="m_compact":
        for y in(20,H-34): re(0,y,W,y+14,"#b98a34",95)
        for i in range(3):
            robed(140+i*160,95,690,140,"#b3a684",150,head="#e2d6b4"); robed(884+i*160,95,690,140,"#4a5560",150,head="#aeb9c2")
        re(50,420,W-50,462,"#ffe9a8",215); glow(672,441,640,34,"#ffe9a8",.45,26); re(50,428,W-50,454,"#fff6d6",220)
        re(612,250,732,650,"#d9b96a",200); el(672,250,78,20,"#b98a34",225); el(672,650,78,20,"#b98a34",225)
        for i in range(11): ln([(632,288+i*32),(712,288+i*32)],6,"#7a5a20")
    elif n=="m_visitors":
        re(0,610,W,H,"#6f3a24",80); po([(980,130),(1344,60),(1344,610),(980,610)],"#22232b",60)
        for i,(x,y,s) in enumerate([(700,680,330),(900,655,275),(1085,632,225)]):
            person(x,y,s,("#33506e","#a8792e","#5a3a2c")[i],skin="#1c1512",pack="#c69a4c"); hx,hy=x+.42*s,y-.95*s; ln([(x+.18*s,y-.66*s),(hx,hy+.1*s)],.09*s,"#33506e",165); glow(hx,hy,.24*s,.24*s,"#ffd674",.6,24); el(hx,hy,.08*s,.1*s,"#fff0b0",200)
        x,y=250,690; po([(x-75,y),(x-60,y-150),(x-10,y-185),(x+35,y-150),(x+45,y-60),(x+20,y)],"#d8c49a",165); po([(x,y),(x+15,y-70),(x+110,y-130),(x+140,y-110),(x+165,y-8),(x+185,y),(x+120,y),(x+105,y-70),(x+55,y)],"#40566e",175)
        el(x-5,y-225,42,48,"#d9a37c",180); po([(x-60,y-120),(x-58,y-235),(x-20,y-285),(x+30,y-262),(x+20,y-240),(x-14,y-225),(x-18,y-130)],"#c8401c",195)
        glow(x+75,y-155,42,42,"#ffd674",.6,20); el(x+75,y-150,16,20,"#fff0b0",205)
    elif n=="e4_rec2":
        im=Image.new("RGB",im.size,"#7a4a34"); I=ImageDraw.Draw(im)
        po([(700,0),(1344,0),(1344,430),(820,430)],"#2f5080",40); el(420,170,150,120,"#c98a34",40); im=im.filter(ImageFilter.GaussianBlur(50)); I=ImageDraw.Draw(im); re(0,455,W,H,"#8a7462",120); re(0,455,W,470,"#b09a84",135)
        re(300,265,640,620,"#474b4e",190); re(318,283,622,602,"#5c6164",200)
        for x in(395,545): el(x,370,58,58,"#24272a",212); el(x,370,20,20,"#a9adae",222)
        re(340,470,600,515,"#2b2e30",208); [re(345+i*52,540,385+i*52,585,"#c4bfae",218) for i in range(5)]
        glow(590,305,26,26,"#ff2a1c",.8,12); el(590,305,10,10,"#ff5a48",225)
        for x,c in((830,"#c88628"),(1100,"#2450a8")): po([(x-120,560),(x+120,560),(x+75,665),(x-75,665)],"#8f5638",195); el(x,560,120,34,"#a5684a",205); el(x,562,100,25,c,185)
        ln([(985,500),(1255,580)],13,"#6a4526",228); ln([(985,500),(940,487)],22,"#2450a8",230)
    elif n=="e4_order":
        el(672,384,640,470,"#51301e",90); el(672,384,440,400,"#3b2217",50); el(672,384,300,330,"#24140e",25)
        for i in range(26): x=R.randrange(0,W); po([(x-60,H),(x-30,H-R.randrange(40,110)),(x+30,H-R.randrange(40,110)),(x+70,H)],"#3a2418",150)
        glow(672,384,190,470,"#ff8a2a",.7,70); re(585,0,759,H,"#ffc868",45); glow(672,384,70,440,"#fff2c4",.9,20)
        po([(565,120),(779,120),(779,640),(565,640)],"#ece2ca",215); po([(779,120),(800,132),(800,628),(779,640)],"#b5a582",195)
        for r in range(9):
            for c in range(4):
                x,y=598+c*49,160+r*54; k=R.randrange(4)
                if k==0: ln([(x-14,y),(x+14,y)],6,"#e09a1c"); ln([(x,y),(x,y+18)],6,"#e09a1c")
                elif k==1: I.ellipse([(x-13)*K,(y-8)*K,(x+13)*K,(y+18)*K],outline="#e09a1c",width=6*K)
                elif k==2: ln([(x-13,y+16),(x,y-8),(x+13,y+16)],6,"#e09a1c")
                else: ln([(x-12,y-6),(x-12,y+16),(x+12,y+16)],6,"#e09a1c")
    elif n=="e4_vega":
        re(0,0,W,H,"#5a3324",70); po([(190,40),(1150,28),(1175,735),(165,742)],"#e4d6b4",130)
        for r in range(12):
            y=88+r*42; x=250; end=1090-(R.randrange(0,260) if r in(4,11) else R.randrange(0,50))
            while x<end:
                w=R.randrange(35,95); ln([(x+t,y+7*math.sin(t*.55+R.random()*.6)-(12 if R.random()<.08 else 0)) for t in range(0,w,3)],3.2,"#2a221e"); x+=w+16
        re(330,612,1030,692,"#c4261c",215); re(330,622,1030,640,"#e8564a",225); re(285,606,345,698,"#2c2a2a",220); re(1000,606,1040,698,"#d8d2c4",220); re(560,612,580,692,"#e8d8b8",217); re(780,612,800,692,"#e8d8b8",217)
    elif n=="e1_r3":
        for i in range(9): x=i*170+R.randrange(-30,30); po([(x,0),(x+70,0),(x+30,H),(x-60,H)],"#94805c",78)
        ln([(1240,0),(1210,H)],8,"#6d5c40",90)
        for i in range(26): ln([(1240-i*1.1,i*30),(1239-i*1.1,i*30+16)],5,"#d8c8a0")
        glow(1400,384,420,520,"#ffae4a",.75,120); po([(470,215),(850,195),(872,630),(488,648)],"#e8dcc0",140)
        for r in range(8): x0=530; ln([(x0+t,330+r*36+5*math.sin(t*.5+r)) for t in range(0,(280 if r not in(3,7) else 170),3)],3.2,"#3a2c22")
        po([(640,280),(672,276),(662,130),(630,140)],"#c4ccd2",195); re(606,118,690,138,"#5a5a5a",215); po([(626,120),(668,116),(650,0),(606,0)],"#4a2c1a",225); el(656,282,16,8,"#4a3c30",120)
    elif n=="e3_cell":
        for y in(210,430): ln([(0,y+R.randrange(-8,8)),(W,y+R.randrange(-8,8))],7,"#1c2126",45)
        for r in range(4):
            x=90; y=60+r*135
            while x<1240:
                k=R.randrange(6)
                if k<4:
                    for i in range(4): ln([(x+i*20+R.randrange(-4,4),y+R.randrange(-8,10)),(x+i*20+R.randrange(-6,6),y+88+R.randrange(-14,12))],R.choice((5,7,8)),"#c4c9c8",35)
                    ln([(x-14,y+70+R.randrange(-8,8)),(x+78,y+18+R.randrange(-8,8))],6,"#c4c9c8",35); x+=122
                elif k==4: I.ellipse([(x)*K,(y+8)*K,(x+74)*K,(y+82)*K],outline="#c4c9c8",width=7*K); ln([(x+37,y+20),(x+37,y+70)],6,"#c4c9c8",35); x+=110
                else: ln([(x,y+85),(x+36,y+5),(x+72,y+85),(x,y+85)],7,"#c4c9c8",35); x+=106
        re(0,622,W,H,"#454b50",130); I.arc([560*K,610*K,780*K,740*K],20,320,fill="#8b8f92",width=26*K); D.arc([560*K,610*K,780*K,740*K],20,320,fill=220,width=26*K); el(772,650,17,17,"#a4a8aa",228)
        for i in range(4): I.ellipse([(500-i*52)*K,(668+i%2*8)*K,(562-i*52)*K,(698+i%2*8)*K],outline="#7a7e82",width=10*K); D.ellipse([(500-i*52)*K,(668+i%2*8)*K,(562-i*52)*K,(698+i%2*8)*K],outline=200,width=10*K)
    else:
        for a,l,w,z in((18,300,70,120),(200,330,74,125),(75,400,84,150),(255,280,80,150),(140,385,88,175),(318,415,92,185),(100,205,72,215)):  # uneven angles and lengths, so it is not a flower
            t=math.radians(a); u,v=(math.cos(t),math.sin(t)),(-math.sin(t),math.cos(t)); p=lambda f,g:(500+u[0]*l*f+v[0]*w*g,520+u[1]*l*f+v[1]*w*g)
            po([p(-.12,-.75),p(.76,-1),p(1,-.3),p(1,.3),p(.76,1),p(-.12,.75)],"#a9cfe0",z); po([p(-.12,-.75),p(.76,-1),p(1,-.3),p(.8,-.35),p(-.12,-.25)],"#7fb0c8",z-12); po([p(-.12,-.25),p(.8,-.35),p(.8,.35),p(-.12,.25)],"#dff1f7",z+15); ln([p(-.12,-.25),p(.8,-.35),p(1,-.3)],3,"#ffffff"); ln([p(-.12,.25),p(.8,.35),p(1,.3)],3,"#ffffff"); ln([p(.8,-.35),p(.8,.35)],3,"#ffffff")
    im=im.resize((W,H),Image.LANCZOS); a=np.asarray(im).astype(float)
    if n!="prop_ice":
        g=np.random.default_rng(3); c=Image.fromarray((g.random((H//24,W//24))*255).astype("uint8")).resize((W,H),Image.BICUBIC); a=a*(.93+.14*np.asarray(c)[...,None]/255)+g.normal(0,7,(H,W,1))
        yy,xx=np.mgrid[-1:1:H*1j,-1:1:W*1j]; a*=(1.05-.3*(xx**2+yy**2)/2)[...,None]
    return Image.fromarray(np.clip(a,0,255).astype("uint8")),dp.resize((W,H),Image.LANCZOS).filter(ImageFilter.GaussianBlur(2)).convert("RGB")
if __name__=="__main__":
    N=["m_harvest","m_compact","m_visitors","e4_rec2","e4_order","e4_vega","e1_r3","e3_cell","prop_ice"]; s=Image.new("RGB",(1680,3*340))
    for i,n in enumerate(N):
        a,b=draw(n); a.save(f"sketch_{n}.png"); t=a.copy(); t.thumbnail((556,330)); s.paste(t,(i%3*560,i//3*340))
    s.save("sheet_sketches.png")
