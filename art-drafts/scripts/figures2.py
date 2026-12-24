"""Figures from a painted overhead sketch (image to image + depth). python figures.py <repo> <variations> <names> [denoise] [ipa]"""
import sys,re
from pathlib import Path
S=Path(__file__).parent; src=(S/"extra_assets.py").read_text(encoding="utf-8")
argv=sys.argv; DEN=float(argv[4]) if len(argv)>4 else .72; IPA=float(argv[5]) if len(argv)>5 else .4
head,tail=src.split("assets,styles=G.read_list()"); exec(head)
import random
from PIL import ImageChops
COL={"usher":{0:"#00c000",90:"#59626e",140:"#717a86",170:"#c9a24a",240:"#191d23",200:"#c9a24a"},
"notary":{0:"#00c000",90:"#555e69",140:"#6d7682",240:"#191d23",160:"#5f6873",205:"#26404c"},
"marshal":{0:"#00c000",120:"#59626d",165:"#828b95",225:"#191d23",250:"#d2a83f"},
"archivist":{0:"#00c000",110:"#39424d",200:"#24505c",160:"#b8923d",245:"#d9d3c4"},
"tender":{0:"#00c000",90:"#e2d7bb",140:"#cfbd90",235:"#f1ebda",215:"#fff4d6",180:"#c9a24a"}}
TXT={"usher":"an alien court guard, a wide grey woven cloth cloak with soft fabric folds spreading out behind the shoulders, a gold collar ring around a small round smooth dark helmet dome, one thin arm holding a gold-tipped staff that points forward",
"notary":"an alien court scribe, very wide round grey woven cloth robes with soft fabric folds with gold trim, a small round smooth dark helmet dome in the middle, both arms reaching forward to a flat dark stone tablet covered in glowing cyan glyph lines floating in front",
"marshal":"a heavily armoured alien soldier, battle-worn grey steel plate armour with engraved gold trim, scratches and rivets, big round shoulder plates, a small round dark helmet dome in the middle, a huge curved crescent-shaped solid gold tower shield held in front, seen from its top edge",
"archivist":"a huge alien archivist, a wide hexagonal dark grey woven cloth robe with gold trim and soft fabric folds, spread out, a small smooth pale blank mask with one thin glowing gold slit in the middle, wide empty margin around the figure, four separate small heavy square ledgers with glowing cyan text floating at the four corners",
"tender":"a tall slender alien, long flowing ivory robes with worn gold embroidery trailing out behind, a smooth pale elongated egg-shaped head seen from the top, holding a long curved pale gold harvest scythe that sweeps in an arc across the front"}
sys.path.insert(0,str(S))
from model import model
def sketch(n,w,h): return model(n,w,h)[0]
G.draw_guide=lambda n,w,h: model(n,w,h)[1] if n in FIG or n=="cargo" else guide(n,w,h)
G.STYLE_REFS["people"]=["exp/top_osei","exp/top_hale","exp/top_saarinen"]
for q in FIG: G.STYLE_OF[q]="people"
base=G.build
cut0=G.cut_out
def cut(rgb,mask,ls):  # the backdrop is flat green, so key on that: the matte model drops loose parts such as ledgers
    import numpy as np
    a=np.asarray(rgb.convert("RGB")).astype(int); k=a[...,1]-np.maximum(a[...,0],a[...,2]); m=np.clip((70-k)*255/45,0,255).astype("uint8")
    m=np.array(Image.fromarray(m).filter(ImageFilter.MedianFilter(5)))
    from scipy import ndimage as N
    lab,k=N.label(m>30); size=np.bincount(lab.ravel()); keep=size>=.004*size[1:].sum(); keep[0]=False  # loose specks go, ledgers stay
    m[~keep[lab]]=0
    return cut0(rgb,Image.fromarray(m),ls)
G.cut_out=cut; G.background_left=lambda m:0
def build(c,a,st,refs,tpl,n,seed,drawn=False,over=None):
    g=base(c,a,st,refs,tpl,n,seed,drawn,over); w,h=g["lat"]["inputs"]["width"],g["lat"]["inputs"]["height"]
    im=sketch(a["name"],w,h); im.save(S/f"sketch_{a['name']}.png")
    g["init"]=c.node("LoadImage",image=c.upload(im,f"sketch_{a['name']}.png"))
    g["enc"]=c.node("VAEEncode",pixels=["init",0],vae=["ckpt",2]); g["lat"]=c.node("RepeatLatentBatch",samples=["enc",0],amount=n)
    g["ks"]["inputs"]["denoise"]=DEN; g["neg"]["inputs"]["text"]+=", (human face, lips, skin, nose, woman:1.4), breasts, plastic toy, (front view:1.4), stone, rock, slate tiles, cracks, metal plate, (face, eyes, visor:1.3), portrait, bust, tall pointed hat, hat, helmet seen from the front"
    return g
G.build=build
G.EXP_GROUP_DEPTH["figure"]=dict(ipa=IPA,ipa_end=.7,depth=.6,depth_end=.6)
tail=tail.replace("    if n in FIG:","    a['prompt']=TXT.get(n,a['prompt']); a['desc']=''\n    if n in FIG:").replace("only the crown of the helmet visible","aerial view, looking straight down on the top of the head")
exec("assets,styles=G.read_list()"+tail)
