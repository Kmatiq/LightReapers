"""Pictures from the painted guides in sketches.py: image to image + depth. python sketched.py <repo> <variations> <names>"""
import sys,types
from pathlib import Path
S=Path(__file__).parent; repo=Path(sys.argv[1]); sys.path[:0]=[str(S),str(repo/"tools")]; sys.dont_write_bytecode=True
import generate_assets as G
from sketches import draw
from PIL import Image,ImageFilter
G.OUT=repo/"temp_renders"/"round5"
MUR="flat ancient wall painting seen straight on, painted on stone, flat, faded pigment, flaking paint, fine cracks, "; NM=", 3d scene, room, statues, sculpture, real person standing in front of the wall, photo of a person, spears, soldiers, spacesuit, planet"
T=("m_take","m_sowing","m_flee"); V=("m_take","m_flee"); C=("m_bench","m_children")
# name: prompt, extra negative, style refs, style weight, denoise, depth strength, depth end
J={"m_harvest":(MUR+"two very tall thin robed figures at the left and right holding long curved golden sickles, a big plain round golden sun disc between them, five tiny people in a field at the bottom looking up, ochre and gold",NM+", crowd, army, (face on the sun:1.4), eyes, halo, saints, beard",T,.45,.64,.7,.8),
"m_compact":("flat carved relief in dark grey stone with gold inlay seen straight on, one long horizontal bar of glowing light across the middle, three tall thin figures in pale ivory robes on the left, three tall dark robed figures with smooth blank heads on the right, one long unrolled golden scroll with engraved lines hanging in the middle, frost, cold blue light",", 3d scene, room, wooden table, furniture, food, cups, plates, faces, eyes, (statue, statuette, buddha, saint:1.4), spears, pillars",C,.4,.62,.7,.8),
"m_visitors":(MUR+"three small people with backpacks and glowing lamps walking away to the right into a dark tunnel, one woman with long red hair sitting on the ground at the left with a small lamp, ochre, deep blue and gold",NM+", street, lantern on the wall, gods, halo, cave, comic, anime, night sky, stars",V,.45,.64,.7,.8),
"e4_rec2":("an old scuffed grey field tape recorder with two reels and a small glowing red light on a stone ledge, beside it two small clay bowls, one with ochre paint and one with blue paint, a paint brush lying across one bowl, a half-painted mural blurred behind, soft lamp light, sad and quiet",", hand, fingers, person, statues, turntable",T,.25,.66,.7,.8),
"e4_order":("a tall smooth polished ivory slab floating upright in the air, rows of glowing gold alien symbols on it, a thick vertical beam of burning light behind it, rough dug tunnel, dust and embers",", chains, rope, cracks, holes, pillar, person, wooden",T,.25,.62,.7,.8),
"e4_vega":("close-up from above of one old sheet of paper covered in twelve straight rows of small handwritten ink lines, a short thick red emergency flare tube lying flat across the bottom of the paper, red dust, one warm lamp beam",", pen, pencil, marker, brush, map, drawing, hand, book",T,.2,.58,.65,.8),
"e1_r3":("close-up of one small paper note pinned to a tent canvas by a knife stuck through it, plain clean unmarked tent fabric with a seam fills the whole background, warm lantern light from the right",", sky, landscape, moon, mountains, whole tent, hand, person, table, (graffiti, writing on the wall, scribbles on the fabric, letters on the background:1.5)",T,.2,.6,.7,.8),
"e3_cell":("close-up of a dark stone prison wall filled with rows of uneven pale scratched tally marks and crude signs cut into the stone, one open iron shackle with a chain on the floor at the bottom, cold light, frost",", window, door, bars, bricks, person, corridor",C,.25,.6,.6,.8),
"prop_ice":("a cluster of seven thick faceted ice crystals of different lengths growing out from one point, plain clear pale blue and white ice only, sharp flat facets, frosted",", gold, metal, brass, jewel, gemstone, jewellery, brooch, flower, petals, leaves, snowflake, star, several clusters, small pieces",None,.3,.62,.7,.8)}
NEG0=G.NEGATIVE["lore"].replace("text, letters, words, writing, ","")
base=G.build
def build(c,a,st,refs,tpl,n,seed,drawn=False,over=None):
    name=a["name"]; p,neg,_,ipa,den,dep,end=J[name]; exp=a["folder"]=="exp"
    g=base(c,a,st,refs,tpl,n,seed,drawn,dict(ipa=ipa)); col,depth=draw(name); w,h=g["lat"]["inputs"]["width"],g["lat"]["inputs"]["height"]
    assert col.size==(w,h),(name,col.size,w,h)
    if not exp:
        g["pos"]["inputs"]["text"]=p+", "+st["lore"].replace("no text, no letters, no watermark,",""); g["neg"]["inputs"]["text"]=NEG0+neg
        g["tpl"]=c.node("LoadImage",image=c.upload(depth,f"depth_{name}.png")); g["cnl"]=c.node("ControlNetLoader",control_net_name=G.CONTROLNET)
        g["cn"]=c.node("ControlNetApplyAdvanced",positive=["pos",0],negative=["neg",0],control_net=["cnl",0],image=["tpl",0],strength=dep,start_percent=0.0,end_percent=end,vae=["ckpt",2])
        g["ks"]["inputs"].update(positive=["cn",0],negative=["cn",1])
    else: g["neg"]["inputs"]["text"]+=neg; g["cn"]["inputs"].update(strength=dep,end_percent=end)
    g["init"]=c.node("LoadImage",image=c.upload(col,f"sketch_{name}.png")); g["enc"]=c.node("VAEEncode",pixels=["init",0],vae=["ckpt",2])
    g["lat"]=c.node("RepeatLatentBatch",samples=["enc",0],amount=n); g["ks"]["inputs"]["denoise"]=den
    return g
G.build=build
guide0=G.draw_guide; G.draw_guide=lambda n,w,h: draw(n)[1] if n in J else guide0(n,w,h)
cut0=G.cut_out
def cut(rgb,mask,ls):  # key on the green and keep only the biggest piece, so no loose bits
    import numpy as np
    from scipy import ndimage as N
    a=np.asarray(rgb.convert("RGB")).astype(int); k=a[...,1]-np.maximum(a[...,0],a[...,2]); m=np.clip((70-k)*255/45,0,255).astype("uint8")
    m=np.array(Image.fromarray(m).filter(ImageFilter.MedianFilter(5))); lab,q=N.label(m>30)
    if q: size=np.bincount(lab.ravel()); size[0]=0; m[lab!=size.argmax()]=0
    return cut0(rgb,Image.fromarray(m),ls)
G.cut_out=cut; G.background_left=lambda m:0
if __name__=="__main__":
    assets,styles=G.read_list(); by={a["name"]:a for a in assets}; c=G.Comfy("http://127.0.0.1:8188"); bad=[]
    for n in sys.argv[3].split(","):
        a=dict(by[n],prompt=J[n][0])
        if J[n][2]: G.LORE_REFS=G.LORE_REFS_COURT=list(J[n][2])
        try: G.generate(c,a,dict(styles),types.SimpleNamespace(variations=int(sys.argv[2]),seed=0,force=True,style=None,shape=None,dry_run=False))
        except (SystemExit,Exception) as e: print("    FAILED",n,str(e)[-300:]); bad.append(n)
    sys.exit("Failed: "+",".join(bad) if bad else 0)
