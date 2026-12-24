"""Figures, space ships and Kade, on top of tools/generate_assets.py (imported, not changed).
python extra_assets.py <repo> <variations> name,name,..."""
import sys, math, types
from pathlib import Path
repo=Path(sys.argv[1]); sys.path.insert(0,str(repo/"tools")); sys.dont_write_bytecode=True
import generate_assets as G
from PIL import Image, ImageDraw, ImageFilter
G.OUT=repo/"temp_renders"/"round3"
FIG=["usher","notary","marshal","archivist","tender"]; SHIP={"granary":1416,"lock":240,"mite":78,"cargo":66,"fighter":84}  # longest side in px, 6 px per game unit
old=G.draw_guide
def guide(n,w,h):
    im=Image.new("L",(w,h),0); d=ImageDraw.Draw(im); cx,cy,R=w/2,h/2,min(w,h)*.42
    X=lambda x:cx+x*R; Y=lambda y:cy+y*R
    def el(x,y,rx,ry,v): d.ellipse((X(x-rx),Y(y-ry),X(x+rx),Y(y+ry)),fill=v)
    def po(pts,v): d.polygon([(X(x),Y(y)) for x,y in pts],fill=v)
    def both(pts,v): po(pts,v); po([(-x,y) for x,y in pts],v)
    if n=="usher":
        po([(-.42,-.1),(.42,-.1),(.6,.95),(.2,.85),(0,1),(-.2,.85),(-.6,.95)],90); el(0,0,.55,.3,140); el(0,-.02,.33,.27,170); el(0,-.05,.2,.23,240); d.line((X(.42),Y(-.95),X(.42),Y(.45)),fill=200,width=int(R*.07))
    elif n=="notary":
        el(0,.35,.8,.62,90); el(0,.12,.62,.32,140); el(0,.05,.21,.24,240); both([(.4,.0),(.55,.05),(.38,-.45),(.25,-.42)],160); d.rectangle((X(-.42),Y(-.95),X(.42),Y(-.5)),fill=205)
    elif n=="marshal":
        el(0,.35,.62,.5,120); el(-.5,.2,.27,.27,165); el(.5,.2,.27,.27,165); el(0,.15,.21,.24,225)
        d.pieslice((X(-1),Y(-.9),X(1),Y(1.1)),200,340,fill=250); d.pieslice((X(-.8),Y(-.66),X(.8),Y(.94)),195,345,fill=0); el(0,.35,.6,.42,120); el(-.5,.2,.27,.27,165); el(.5,.2,.27,.27,165); el(0,.15,.21,.24,225)
    elif n=="archivist":
        for x,y in((-.75,-.75),(.75,-.75),(-.75,.75),(.75,.75)): d.rectangle((X(x-.2),Y(y-.17),X(x+.2),Y(y+.17)),fill=200)
        po([(.72*math.sin(i*math.tau/6),-.72*math.cos(i*math.tau/6)) for i in range(6)],110); el(0,0,.45,.3,160); el(0,-.05,.2,.25,245)
    elif n=="tender":
        po([(-.35,0),(.35,0),(.62,1),(.25,.9),(0,1.05),(-.25,.9),(-.62,1)],90); el(0,.05,.45,.25,140); el(0,-.02,.16,.3,235)
        d.arc((X(-.95),Y(-1),X(.95),Y(.7)),205,335,fill=215,width=int(R*.12)); d.line((X(.35),Y(.2),X(.8),Y(-.45)),fill=180,width=int(R*.06))
    elif n=="granary":
        for k,v in((1,90),(.9,130),(.74,100),(.7,150),(.52,115),(.48,170),(.26,130),(.2,235)): el(0,0,k,k,v)
        for i in range(3):
            a=-90+i*120; d.arc((X(-1.06),Y(-1.06),X(1.06),Y(1.06)),a-32,a+32,fill=220,width=int(R*.16))
    elif n=="lock":
        for k,v in((1,130),(.85,165)): po([(k*math.cos(i*math.tau/6),k*math.sin(i*math.tau/6)) for i in range(6)],v)
        el(0,0,.6,.6,220); el(0,0,.42,.42,90); el(0,0,.28,.28,245)
    elif n=="mite": po([(0,-1),(.65,.7),(0,.35),(-.65,.7)],140); po([(0,-.7),(.12,.2),(-.12,.2)],235)
    elif n=="cargo":
        d.rectangle((X(-.5),Y(-.8),X(.5),Y(.8)),fill=110); d.rectangle((X(-.4),Y(-.62),X(.4),Y(-.04)),fill=200); d.rectangle((X(-.4),Y(.04),X(.4),Y(.62)),fill=200)
        for x in(-.55,.55):
            for y in(-.65,.65): el(x,y,.17,.17,165)
    elif n=="fighter":
        both([(.1,-.1),(.85,.45),(.8,.65),(.1,.5)],120); po([(0,-1),(.2,-.3),(.24,.7),(-.24,.7),(-.2,-.3)],190); el(0,-.2,.1,.25,245); both([(.38,-.35),(.46,-.35),(.46,.3),(.38,.3)],170)
    else: return old(n,w,h)
    return im.filter(ImageFilter.GaussianBlur(4)).convert("RGB")
G.draw_guide=guide
G.STYLE_REFS.update(harv=["skepp/drone","skepp/crusher"],human=["skepp/solsmeden","skepp/ingenjoren","skepp/station"])
for n in FIG[:4]: G.STYLE_OF[n]="court"
G.STYLE_OF.update(tender="sower",granary="sower",lock="sower",mite="harv",cargo="human",fighter="human")
G.EXP_GROUP_DEPTH["figure"]=dict(ipa=.5,ipa_end=.8,depth=.6,depth_end=.55)
G.PORTRAIT_REFS["kade"]="osei"; G.PORTRAIT_DEFAULT_REFS=["osei"]+G.PORTRAIT_DEFAULT_REFS
G.NEGATIVE["portratt"]+=", flag, american flag, light skin, moustache"
ship=G.code_block_after(G.PROMPTS_MD.read_text(encoding="utf-8"),"## New ships in space")
assets,styles=G.read_list(); by={a["name"]:a for a in assets}
c=G.Comfy("http://127.0.0.1:8188"); bad=[]
for n in sys.argv[3].split(","):
    a=dict(by[n]); st=dict(styles)
    if n=="kade": a["prompt"]="(dark brown skin, West African features:1.3), clean-shaven, "+a["prompt"]
    if n=="cargo": a["prompt"]="(two big bright orange shipping containers filling most of the hull:1.4), "+a["prompt"]
    if n in FIG: a["prompt"]="(seen from directly overhead, only the crown of the helmet visible:1.2), "+a["prompt"]
    if n in SHIP:
        a.update(folder="exp",desc=""); G.EXP_LONG_SIDE[n]=SHIP[n]
        if n not in("granary","lock"): st["exp"]=ship
        st["exp_neg"]+=", cockpit view, planet, stars"
    try: G.generate(c,a,st,types.SimpleNamespace(variations=int(sys.argv[2]),seed=0,force=True,style=None,shape=None,dry_run=False))
    except (SystemExit,Exception) as e: print("    FAILED",n,str(e)[:400]); bad.append(n); continue
    if n in SHIP:
        o=G.OUT/"skepp"; o.mkdir(parents=True,exist_ok=True)
        for p in (G.OUT/"exp").glob(n+"_v*.webp"):  # nose up -> nose right
            Image.open(p).rotate(-90,expand=True).save(o/p.name,"WEBP",quality=92,method=6); p.unlink()
sys.exit("Failed: "+",".join(bad) if bad else 0)
