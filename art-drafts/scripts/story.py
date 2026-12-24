"""Story pictures and portraits: subject first, less weight on the mural references. python story.py <repo> <variations> <names>"""
import sys,types
from pathlib import Path
repo=Path(sys.argv[1]); sys.path.insert(0,str(repo/"tools")); sys.dont_write_bytecode=True
import generate_assets as G
G.OUT=repo/"temp_renders"/"round2"
L={ # clearer wording of the same scenes
"m_visitors":"(three small explorers in space suits with big backpacks, seen from behind, walking into darkness, each holding up a glowing lamp:1.3), (a red-haired woman sitting alone on the ground at the right with a small lamp in her lap, watching them leave:1.2), an old painted mural on a cracked red stone wall, flat paint, visible stone texture, fresh tender brushwork, ochre, deep blue and gold paint",
"e4_vega":"close-up of (one folded handwritten paper note:1.4) lying on top of a dusty grey military supply crate, a red signal flare stick lying across the paper holding it down, thick red dust, a single beam of lamp light on the paper, dark Martian temple room behind",
"e4_rec1":"close-up of (a small scuffed handheld audio field recorder with a tiny glowing red light:1.4) on a stone ledge, a dented tin cup and a folded blanket beside it, behind it an ancient alien stone machine giving off soft cyan light, lonely and warm",
"e4_rec2":"close-up of (a human hand with blue and ochre paint on the fingers resting on a small handheld audio recorder:1.4), small clay bowls of ochre and blue paint beside it, a half-finished wall painting out of focus behind, soft lamp light, intimate and sad",
"e4_order":"(a tall thin slab of polished ivory hanging in the air:1.3) in a rough dug-out rock tunnel, the slab covered in flowing golden light symbols, a colossal bright digging beam burning down through the rock behind it, dust and glowing embers",
"e1_r1":"close-up of (a cracked rugged handheld datapad with a faint cyan screen:1.3) lying in red dust beside (the outstretched gloved hand of an astronaut:1.2), a helmet lamp still burning nearby, dark temple floor",
"e1_r2":"close-up of (a torn page from a paper notebook:1.4) on a dark stone floor, reddish-brown fingerprints on the paper, scattered small batteries, a broken crate in the background, harsh torch light",
"e1_r3":"(a paper note pinned with a knife to the canvas of a battered expedition tent:1.4), a lantern hanging from the tent pole, field camp in a dark Martian temple hall behind",
"e2_r1":"(a rugged datapad and a shotgun lying on the floor:1.3) of a dark alien tunnel lined with ribbed organic walls, two spent shotgun shells beside them, faint pink glow from deeper in the tunnel",
"e2_r2":"close-up of (an ancient stone coffin lid:1.3) in a burial chamber, old carved signs along its edge and rough fresh scratches cut into it with a knife, a dead torch beside it, dust and silence"}
IPA={"e4":.3,"e1":.3,"e2":.3,"e3":.3,"m_":.5}
styles0=G.read_list; assets,styles=G.read_list(); by={a["name"]:a for a in assets}
neg0=dict(G.NEGATIVE); c=G.Comfy("http://127.0.0.1:8188"); bad=[]
for n in sys.argv[3].split(","):
    a=dict(by[n]); st=dict(styles); G.NEGATIVE.update(neg0); ipa=IPA.get(n[:2],.7)
    if a["folder"]=="lore":
        a["prompt"]=L.get(n,a["prompt"])+", "+st["lore"]; st["lore"]=""
        G.NEGATIVE["lore"]+=", gods, deity, buddha, halo, crown, throne" if n=="m_visitors" else ""
        if n[0]=="e": G.NEGATIVE["lore"]+=", mural, record player, turntable, statues"
    if n=="mimer":
        ipa=.05; st["portratt"]=""; G.NEGATIVE["portratt"]="human, person, man, woman, head, skin, hair, text, letters, watermark"; a["prompt"]="(one large glowing cyan circular eye made of thin concentric rings of light on a dark cockpit screen:1.3), abstract hologram interface of a friendly ship AI, fine light particles, the lower rings curve like a gentle smile, dark blue background, cinematic"
    elif a["folder"]=="portratt": G.NEGATIVE["portratt"]+=", flag"
    try: G.generate(c,a,st,types.SimpleNamespace(variations=int(sys.argv[2]),seed=0,force=True,style=ipa,shape=None,dry_run=False))
    except (SystemExit,Exception) as e: print("    FAILED",n,str(e)[-300:]); bad.append(n)
sys.exit("Failed: "+",".join(bad) if bad else 0)
