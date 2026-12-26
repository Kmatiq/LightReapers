"""Intro pictures with the game's own Sunsmith: guide from scenes.py, painted over only inside the mask. python repaint.py <repo> <variations> <names>"""
import sys
from pathlib import Path
S=Path(__file__).parent; repo=Path(sys.argv[1]); sys.path[:0]=[str(S),str(repo/"tools")]; sys.dont_write_bytecode=True
import generate_assets as G, scenes as C
from PIL import Image
OUT=repo/"temp_renders/round6"; STY=", semi-realistic digital painting, cinematic, rich detail, sharp focus"; NEG="text, letters, watermark, signature, blurry, lowres, cartoon, toy, plastic, frame"
SHIP="one small single-seat starfighter, white hull panels, swept wings with bright orange stripes, teal glass cockpit canopy, two dark metal engines, glowing gold round core on its back"
def paint(c,im,mask,box,prompt,neg,den,seed,tag):
    x0,y0,x1,y1=box; w,h=1344,752; a=im.crop(box).resize((w,h),Image.LANCZOS); m=mask.crop(box).resize((w,h),Image.LANCZOS); g={}
    g["ckpt"]=c.node("CheckpointLoaderSimple",ckpt_name=G.CHECKPOINT); g["im"]=c.node("LoadImage",image=c.upload(a,f"{tag}_im.png")); g["mi"]=c.node("LoadImage",image=c.upload(m.convert("RGB"),f"{tag}_mask.png")); g["mask"]=c.node("ImageToMask",image=["mi",0],channel="red")
    g["enc"]=c.node("VAEEncode",pixels=["im",0],vae=["ckpt",2]); g["lat"]=c.node("SetLatentNoiseMask",samples=["enc",0],mask=["mask",0])
    g["pos"]=c.node("CLIPTextEncode",clip=["ckpt",1],text=prompt+STY); g["neg"]=c.node("CLIPTextEncode",clip=["ckpt",1],text=NEG+neg)
    g["ks"]=c.node("KSampler",model=["ckpt",0],positive=["pos",0],negative=["neg",0],latent_image=["lat",0],seed=seed,steps=32,cfg=5.0,sampler_name="dpmpp_2m_sde",scheduler="karras",denoise=den)
    g["dec"]=c.node("VAEDecode",samples=["ks",0],vae=["ckpt",2]); g["save"]=c.node("SaveImage",images=["dec",0],filename_prefix="lightreapers/"+tag)
    r=c.fetch(c.run(g)["save"]["images"][0]).convert("RGB").resize((x1-x0,y1-y0),Image.LANCZOS); o=im.copy(); o.paste(r,(x0,y0),mask.crop(box)); return o  # outside the mask the old picture stays as it was
def make(c,n,i):
    s=G.seed_for(n,i); full=(0,0,1600,893)
    if n=="intro6":
        p,m=C.plate6(); p=paint(c,p,m,full,"an empty wide flat landing pad in a lunar shipyard at night, dusty grey concrete deck with faint painted lines, moon rocks and craters behind, steel scaffolding at the left, cold floodlight, nobody",", ship, spacecraft, aircraft, vehicle, building, person",.88,s,n+"_a")
        im,m=C.ship6(p); return paint(c,im,m,(230,203,1465,893),SHIP+", parked on three landing legs on a lunar landing pad, soft shadow under it, cold floodlight",", people, tail fin, gun turret, solar panels, extra engines",.36,s+1,n+"_b")
    if n=="intro8":
        p,m=C.plate8(); p=paint(c,p,m,full,"bright warm sun glare in deep space, dark teal and rust orange nebula, soft light rays, stars",", ship, planet, trails",.5,s,n+"_a")
        im,m=C.ship8(p); return paint(c,im,m,(100,170,1300,840),SHIP+", flying through space towards a planet, seen from behind and above, two bright orange engine flames, warm rim light",", tail fins, extra engines, gun turret, writing on the wing",.31,s+1,n+"_b")
    if n=="intro8b":
        import title2 as T
        p,m=C.plate8(); p=paint(c,p,m,full,"bright warm sun glare in deep space, dark teal and rust orange nebula, stars",", ship, planet, trails, rain, drops",.5,G.seed_for("intro8",i),n+"_a")
        p,m=T.back(p); p=paint(c,p,m,full,"two roaring turbulent rocket exhaust flames with white hot cores and flying glowing sparks, streaking to the lower left, blazing sun burst with soft volumetric light rays in deep space",", ship, planet, comic, rain, smoke",.42,s+1,n+"_b")
        im,m=T.front(p); return paint(c,im,m,(170,130,1290,757),SHIP+", flying towards a planet, seen from behind and above, dramatic backlight, warm golden rim light along the edges, high contrast",", tail fins, extra engines, gun turret, writing on the wing",.29,s+2,n+"_c")
    if n=="intro7b":
        import scenes2 as Q
        p,m=Q.lind(); return paint(c,p,m,(560,440,1080,731),"close-up of a hand holding a small rugged military tablet, dark metal frame, glowing teal screen showing a small white starfighter with orange stripes, black leather uniform behind",", photograph, portrait, face, person on the screen, paper",.3,s,n)
    if n=="intro4b":
        import scenes2 as Q
        p,m=Q.seal(); return paint(c,p,m,full,"a colossal ancient carved stone seal opening in a dark underground cavern on Mars, heavy concentric stone rings lifting into the air above each other, blinding pink and magenta energy bursting up from the hole below, a column of pink light with rings of light travelling up it, broken stones floating, fog, tall pillars, dramatic",", person, people, spaceship, cartoon, flat",.42,s,n)
    p,m=C.earth(); return paint(c,p,m,full,"planet earth from space at night, dark Atlantic ocean, thin soft clouds, blue glowing atmosphere at the edge",", land, city lights, islands, ship",.48,s,n)
if __name__=="__main__":
    c=G.Comfy("http://127.0.0.1:8188"); d=OUT/"intro"; d.mkdir(parents=True,exist_ok=True); bad=[]
    for n in sys.argv[3].split(","):
        try:
            for i in range(int(sys.argv[2])): make(c,n,i).save(d/f"{n}_v{i+1}.webp","WEBP",quality=92,method=6); print("   ",n,i+1,"done",flush=True)
        except (SystemExit,Exception) as e: print("    FAILED",n,repr(e)[-300:]); bad.append(n)
    sys.exit("Failed: "+",".join(bad) if bad else 0)
