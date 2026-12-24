#!/usr/bin/env python3
"""Generate draft art for Lightreapers with a local ComfyUI.

Reads the missing list and prompts from concept/expedition-art-prompts.md and
renders 4 variations per missing image into temp_renders/<folder>/ (git-ignored).
Nothing is written to concept/: pick a variation, polish it, and move it in by hand.

  exp/       SDXL + IP-Adapter Plus (style from sprites of the same people)
             + ControlNet depth from a simple drawn shape (props and items)
               or from a top-down template sprite (figures)
             + RMBG background removal, trim, resize, transparent .webp
  portratt/  SDXL + IP-Adapter Plus, full background, 480x576 .webp
  lore/      SDXL + IP-Adapter Plus, full background, 1600x900 .webp

Space sprites for skepp/ (granary, lock, mite, cargo, fighter) are listed but skipped.

Needs ComfyUI running (default http://127.0.0.1:8188) with ComfyUI_IPAdapter_plus,
ComfyUI-RMBG, comfyui_controlnet_aux and the models named below. Needs Pillow.

Start ComfyUI headless on 8188 (from Git Bash):
  cd "$LOCALAPPDATA/Comfy-Desktop/ComfyUI-Installs/Comfy/ComfyUI"
  .venv/Scripts/python.exe main.py --listen 127.0.0.1 --port 8188 --disable-auto-launch \
      --extra-model-paths-config "$APPDATA/Comfy Desktop/shared_model_paths.yaml"
or open the Comfy Desktop app and pass its address with --server.

Memory: SDXL needs about 10 GB of free commit memory (RAM + page file). With many browser
tabs and Office open on a 16 GB machine, Windows fails with "paging file too small"
(os error 1455) or ComfyUI dies with an access violation. Close apps first.
About 1 to 2 minutes per image on an RTX 5070.

  python tools/generate_assets.py --list
  python tools/generate_assets.py                      # every missing exp/portratt/lore image
  python tools/generate_assets.py --only usher,kade    # just these
  python tools/generate_assets.py --folders lore --force
"""
import argparse
import hashlib
import json
import math
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

REPO = Path(__file__).resolve().parents[1]
CONCEPT = REPO / "concept"
OUT = REPO / "temp_renders"
PROMPTS_MD = CONCEPT / "expedition-art-prompts.md"

CHECKPOINT = "Juggernaut-XL_v9_RunDiffusionPhoto_v2.safetensors"
CONTROLNET = "control-lora-depth-rank256.safetensors"
IPADAPTER_PRESET = "PLUS (high strength)"  # loads ip-adapter-plus_sdxl_vit-h + CLIP-ViT-H-14-laion2B-s32B-b79K
DEPTH_NODES = ["DepthAnythingV2Preprocessor", "MiDaS-DepthMapPreprocessor", "Zoe-DepthMapPreprocessor"]
RMBG_MODELS = ["RMBG-2.0", "BEN2", "INSPYRENET"]  # RMBG-2.0 is BiRefNet-based

GREY = (128, 128, 128)  # behind style references: a green one leaks into the picture as olive
FOLDERS = ("exp", "portratt", "lore")
# Drawn as SPR in the main game, so they belong in skepp/ (nose right, 6 px per unit).
SKEPP = {"granary", "lock", "mite", "cargo", "fighter"}

# Fallbacks if a style block can't be found in the markdown.
STYLE_FALLBACK = {
    "exp": "Top-down game sprite, seen exactly from directly above (bird's-eye view, camera pointing straight down), "
           "facing toward the top of the image, centered with margin, semi-realistic digital painting, detailed, "
           "soft overhead lighting, isolated on a perfectly flat solid pure green background (#00FF00), no shadow, no glow, no text,",
    "exp_neg": "side view, front view, perspective, isometric, tilted, cropped, background scenery, floor, "
               "shadow on background, glow, text, watermark, multiple figures",
    "lore": "Wide cinematic illustration, painterly semi-realistic digital painting, moody dramatic lighting, rich detail, "
            "no text, no letters, no watermark,",
    "portratt": "Head-and-shoulders portrait, semi-realistic digital painting, sci-fi game character art, highly detailed face, "
                "cinematic key light from the left, strong orange rim light from the right, dark deep-space background "
                "with soft nebula glow, centered, looking slightly toward the viewer, sharp focus,",
}
NEGATIVE = {
    "lore": "text, letters, words, writing, watermark, signature, frame, border, lowres, blurry, jpeg artifacts, modern photo",
    "portratt": "text, watermark, signature, lowres, blurry, deformed face, extra fingers, cartoon, anime, 3d render, helmet covering face",
}

# Sprite groups for exp/: the first sprite gives the long side of the output. Figures also use it as
# depth template and take their style from the refs. Props and items get their shape from draw_guide()
# and their style from STYLE_REFS: with one sprite as both shape and style, every prop came out as a
# copy of it (the pod was the ship cradle, the record stack was the console).
EXP_GROUPS = {
    # A true overhead human (head and shoulders from above). The reaper's insect outline
    # reads as a standing figure, and SDXL then paints a front view.
    "figure":  ("top_osei",     ["top_saarinen", "top_osei", "reaper"]),
    "round":   ("prop_well",    ["prop_well", "item_relic", "turret_base"]),
    "cluster": ("prop_rubble",  ["prop_rubble", "prop_pillar", "hive"]),
    "tall":    ("prop_cradle",  ["prop_cradle", "prop_column", "prop_body"]),
    "wide":    ("prop_console", ["prop_console", "prop_crates", "door"]),
    "item":    ("item_relic",   ["item_relic", "item_cell", "item_glyph"]),
    "long":    ("item_lance",   ["item_lance", "item_flamer", "item_shotgun"]),
    "hatch":   ("vent",         ["vent", "door", "prop_well"]),
    "paper":   ("item_glyph",   ["item_glyph", "item_med", "item_cell"]),
}
EXP_GROUP_OF = {
    "usher": "figure", "notary": "figure", "marshal": "figure", "archivist": "figure", "tender": "figure",
    "beacon": "round", "anchor": "round", "prop_prism": "round",
    "prop_ice": "cluster", "prop_shard": "cluster",
    "prop_pod": "tall", "prop_stack": "wide",
    "item_core": "item", "item_seal": "item", "item_cryo": "long", "item_note": "paper",
    "vent_court": "hatch",
}
# Style by who made the thing, not by its shape. "folder/name" under concept/.
STYLE_REFS = {
    "court": ["skepp/docket", "skepp/bailiff", "skepp/enforcer"],  # dark slate, gold, cyan
    "sower": ["exp/lantern", "exp/sower"],                         # bronze, ivory, pale gold
    "ice":   ["lore/m_bench", "skepp/witness"],                    # blue ice
    "paper": ["exp/prop_tent", "exp/item_med"],                    # human things
}
STYLE_OF = {
    "beacon": "court", "prop_stack": "court", "item_seal": "court", "item_cryo": "court", "vent_court": "court",
    "anchor": "sower", "prop_pod": "sower",
    "prop_prism": "ice", "prop_ice": "ice", "prop_shard": "ice", "item_core": "ice",
    "item_note": "paper",
}
STYLE_IPA = {"ice": 0.45, "paper": 0.35, "sower": 0.5}  # refs that only partly fit get less say than the prompt
# Figures: the depth map only fixes the overhead view in the first steps. At full strength every
# enemy came out as a copy of Osei (no shield, tablet or ledgers).
EXP_GROUP_DEPTH = {"figure": dict(ipa=0.75, ipa_end=1.0, depth=0.5, depth_end=0.35)}
EXP_LONG_SIDE = {"archivist": 512, "tender": 512}  # bosses and tall ones get more pixels than the template

# Portraits: the chapter 2 crew are great-grandchildren, so lead with the ancestor's portrait.
PORTRAIT_REFS = {"kade": "osei", "mira": "sato", "ruth": "hale", "ivo": "volkova"}
PORTRAIT_DEFAULT_REFS = ["novak", "mendez", "vael"]
LORE_REFS_COURT = ["m_bench", "m_children", "m_flee"]   # Triton reliefs: ice, dark stone, gold
LORE_REFS = ["m_take", "m_sowing", "m_flee"]

SDXL_BUCKETS = [(1024, 1024), (1152, 896), (896, 1152), (1216, 832), (832, 1216), (1344, 768), (768, 1344),
                (1536, 640), (640, 1536), (1408, 704), (704, 1408)]

SETTINGS = {
    #            ipa weight, depth strength, depth end, cfg, steps
    "exp":      dict(ipa=0.6, ipa_end=0.8, depth=0.55, depth_end=0.5, cfg=5.0, steps=30),
    "portratt": dict(ipa=0.85, cfg=4.5, steps=32),
    "lore":     dict(ipa=0.85, cfg=4.5, steps=32),
}


# ----------------------------------------------------------------------------- markdown

def code_block_after(text, marker):
    i = text.find(marker)
    if i < 0:
        return None
    m = re.compile(r"```\n(.*?)\n```", re.S).search(text, i)
    return m.group(1).strip() if m else None


def read_list():
    text = PROMPTS_MD.read_text(encoding="utf-8")
    sec = re.search(r"^## What is still missing.*?(?=^## )", text, re.S | re.M)
    if not sec:
        sys.exit(f"No 'What is still missing' section in {PROMPTS_MD}")
    names = []
    for row in sec.group(0).splitlines():
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        if len(cells) >= 3 and cells[0].isdigit():
            names += re.findall(r"`([\w-]+)`", cells[2])

    styles = {
        "exp": code_block_after(text, "### Shared style") or STYLE_FALLBACK["exp"],
        "exp_neg": code_block_after(text, "### Avoid") or STYLE_FALLBACK["exp_neg"],
        "lore": code_block_after(text, "Use this style first in every prompt") or STYLE_FALLBACK["lore"],
        "portratt": code_block_after(text, "## Portraits (same style") or STYLE_FALLBACK["portratt"],
    }

    headings = [(m.start(), m.group(1)) for m in re.finditer(r"^#{2,4} (.+)$", text, re.M)]
    assets = []
    for name in names:
        # A prompt is a line that starts with **Title** (`name.png`) or `name.png`, then a code block.
        m = re.search(r"^(?:\*\*[^*\n]+\*\*\s*\(`%s\.png`\)|`%s\.png`)([^\n]*)\n```\n(.*?)\n```"
                      % (re.escape(name), re.escape(name)), text, re.M | re.S)
        if not m:
            assets.append(dict(name=name, folder="?", prompt=None, desc="", heading=""))
            continue
        heading = next((h for pos, h in reversed(headings) if pos < m.start()), "")
        desc = m.group(1)
        assets.append(dict(name=name, folder=classify(name, heading, desc), prompt=m.group(2).strip(),
                           desc=desc, heading=heading))
    return assets, styles


def classify(name, heading, desc):
    if re.match(r"(m_|e\d+_)", name):
        return "lore"
    if "5:6" in desc or "portrait" in heading.lower():
        return "portratt"
    if name in SKEPP or ("ships in space" in heading.lower() and not name.startswith("item_")):
        return "skepp"
    return "exp"


def aspect_from(desc, folder):
    if folder == "lore":
        return 16 / 9
    if folder == "portratt":
        return 5 / 6
    m = re.search(r"(tall|wide).{0,20}?about (\d+(?:\.\d+)?):(\d+(?:\.\d+)?)", desc)
    if m:
        a, b = float(m.group(2)), float(m.group(3))
        r = min(a, b) / max(a, b)
        return r if m.group(1) == "tall" else 1 / r
    if "tall" in desc:
        return 0.6
    return 1.0


def bucket(aspect):
    return min(SDXL_BUCKETS, key=lambda wh: abs(wh[0] / wh[1] - aspect))


# ----------------------------------------------------------------------------- ComfyUI client

class Comfy:
    def __init__(self, server):
        self.server = server.rstrip("/")
        self.client_id = uuid.uuid4().hex
        self.info = self.get_json("/object_info")

    def get(self, path):
        with urllib.request.urlopen(self.server + path, timeout=60) as r:
            return r.read()

    def get_json(self, path):
        return json.loads(self.get(path))

    def post_json(self, path, data):
        req = urllib.request.Request(self.server + path, data=json.dumps(data).encode(),
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            sys.exit(f"ComfyUI refused the workflow ({e.code}):\n{e.read().decode(errors='replace')[:3000]}")

    def upload(self, img, filename):
        import io
        buf = io.BytesIO()
        img.save(buf, "PNG")
        boundary = uuid.uuid4().hex
        body = b"".join([
            f'--{boundary}\r\nContent-Disposition: form-data; name="image"; filename="{filename}"\r\n'
            f"Content-Type: image/png\r\n\r\n".encode(), buf.getvalue(), b"\r\n",
            f'--{boundary}\r\nContent-Disposition: form-data; name="subfolder"\r\n\r\nlightreapers\r\n'.encode(),
            f'--{boundary}\r\nContent-Disposition: form-data; name="overwrite"\r\n\r\ntrue\r\n'.encode(),
            f"--{boundary}--\r\n".encode(),
        ])
        req = urllib.request.Request(self.server + "/upload/image", data=body,
                                     headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
        with urllib.request.urlopen(req, timeout=60) as r:
            res = json.loads(r.read())
        return f"{res['subfolder']}/{res['name']}" if res.get("subfolder") else res["name"]

    def has(self, cls):
        return cls in self.info

    def options(self, cls, key):
        spec = self.info[cls]["input"].get("required", {}).get(key) or self.info[cls]["input"].get("optional", {}).get(key)
        if not spec:
            return []
        t = spec[0]
        if isinstance(t, list):
            return t
        if t == "COMBO" and len(spec) > 1:
            return spec[1].get("options", [])
        return []

    def node(self, cls, **inputs):
        """API node with every required input not given filled from the node's defaults."""
        if cls not in self.info:
            sys.exit(f"ComfyUI has no node '{cls}'. Is the custom node installed and loaded?")
        req = self.info[cls]["input"].get("required", {})
        opt = self.info[cls]["input"].get("optional", {})
        for k in inputs:
            if k not in req and k not in opt:
                sys.exit(f"Node {cls} has no input '{k}'. It has: {', '.join(list(req) + list(opt))}")
        out = {}
        for k, spec in req.items():
            if k in inputs:
                continue
            t, cfg = spec[0], (spec[1] if len(spec) > 1 and isinstance(spec[1], dict) else {})
            if isinstance(t, list):
                out[k] = cfg.get("default", t[0] if t else None)
            elif t == "COMBO":
                out[k] = cfg.get("default", (cfg.get("options") or [None])[0])
            elif "default" in cfg:
                out[k] = cfg["default"]
        # Some nodes (RMBG) read their optional settings without checking, so send those defaults too.
        for k, spec in opt.items():
            cfg = spec[1] if len(spec) > 1 and isinstance(spec[1], dict) else {}
            if k not in inputs and "default" in cfg:
                out[k] = cfg["default"]
        out.update(inputs)
        return {"class_type": cls, "inputs": out}

    def require_model(self, cls, key, name):
        opts = self.options(cls, key)
        if name not in opts:
            sys.exit(f"Model '{name}' not found by ComfyUI ({cls}.{key}). Found: {opts[:10]}")

    def run(self, graph):
        pid = self.post_json("/prompt", {"prompt": graph, "client_id": self.client_id})["prompt_id"]
        t0 = time.time()
        while True:
            h = self.get_json(f"/history/{pid}")
            if pid in h:
                st = h[pid].get("status", {})
                if st.get("status_str") == "error":
                    msgs = [m for m in st.get("messages", []) if m[0] == "execution_error"]
                    sys.exit(f"ComfyUI error: {json.dumps(msgs, indent=1)[:3000]}")
                return h[pid]["outputs"]
            if time.time() - t0 > 1800:
                sys.exit("Timed out after 30 minutes waiting for ComfyUI")
            time.sleep(1.5)

    def fetch(self, imgref):
        q = urllib.parse.urlencode({"filename": imgref["filename"], "subfolder": imgref["subfolder"],
                                    "type": imgref["type"]})
        import io
        return Image.open(io.BytesIO(self.get("/view?" + q))).copy()


# ----------------------------------------------------------------------------- images

def load_art(folder, name):
    p = CONCEPT / folder / f"{name}.webp"
    if not p.exists():
        sys.exit(f"Reference image missing: {p}")
    return Image.open(p)


def on_background(img, bg, size=1024, margin=0.0):
    """Fit an image (alpha composited onto bg) into a size x size square."""
    img = img.convert("RGBA")
    inner = int(size * (1 - 2 * margin))
    img = ImageOps.contain(img, (inner, inner), Image.LANCZOS)
    canvas = Image.new("RGBA", (size, size), bg + (255,))
    canvas.alpha_composite(img, ((size - img.width) // 2, (size - img.height) // 2))
    return canvas.convert("RGB")


def template_canvas(img, w, h):
    """Template sprite centered on black at the generation size, with margin, for the depth map."""
    img = img.convert("RGBA")
    img = ImageOps.contain(img, (int(w * 0.8), int(h * 0.8)), Image.LANCZOS)
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 255))
    canvas.alpha_composite(img, ((w - img.width) // 2, (h - img.height) // 2))
    return canvas.convert("RGB")


def draw_guide(name, w, h):
    """Hand-made depth map (white is near) with the outline the prompt asks for. None if there is no drawing."""
    im = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(im)
    cx, cy, R = w / 2, h / 2, min(w, h) * 0.4

    def ring(n, rad, turn=0.0, x=cx, y=cy):
        return [(x + rad * math.cos(turn + i * math.tau / n), y + rad * math.sin(turn + i * math.tau / n)) for i in range(n)]

    def disc(rad, v, x=cx, y=cy):
        d.ellipse((x - rad, y - rad, x + rad, y + rad), fill=v)

    def spike(ang, start, end, half, v, x=cx, y=cy):  # long crystal or fin pointing outwards
        c, s_ = math.cos(ang), math.sin(ang)
        pts = [(start, -half), (end - half * 1.6, -half), (end, 0), (end - half * 1.6, half), (start, half)]
        d.polygon([(x + a * c - b * s_, y + a * s_ + b * c) for a, b in pts], fill=v)

    if name == "beacon":
        for i in range(4):
            spike(math.pi / 4 + i * math.pi / 2, R * 0.6, R * 1.05, R * 0.13, 110)
        d.polygon(ring(8, R * 0.86, math.pi / 8), fill=140)
        d.polygon(ring(8, R * 0.7, math.pi / 8), fill=115)
        disc(R * 0.45, 170); disc(R * 0.28, 240)
    elif name == "anchor":
        for i in range(3):
            spike(-math.pi / 2 + i * math.tau / 3, R * 0.3, R * 1.05, R * 0.2, 150)
        disc(R * 0.55, 180); disc(R * 0.28, 235)
    elif name == "prop_prism":
        for rad, v in ((1, 90), (0.75, 140), (0.45, 200), (0.2, 245)):
            d.polygon(ring(8, R * rad, math.pi / 8), fill=v)
    elif name == "prop_ice":
        for i, (n, v) in enumerate(((1.05, 110), (0.8, 140), (1.0, 125), (0.75, 160), (1.05, 135), (0.85, 175))):
            spike(i * math.tau / 6 + 0.25 * (i % 2), 0, R * n, R * 0.2, v)
        disc(R * 0.22, 220)
    elif name == "prop_shard":
        for ang, x, y, v in ((-1.2, -0.45, 0.3, 150), (0.4, 0.05, -0.45, 180), (2.0, 0.5, 0.2, 130)):
            spike(ang, -R * 0.3, R * 0.45, R * 0.14, v, cx + x * R, cy + y * R)
    elif name == "prop_pod":
        for i in range(40):  # one smooth hull: a few hard steps came out as a seed with a gold kernel
            k = 1 - i / 40
            d.ellipse((cx - w * 0.3 * k, cy - h * 0.42 * (0.4 + 0.6 * k), cx + w * 0.3 * k, cy + h * 0.42 * (0.4 + 0.6 * k)),
                      fill=int(90 + 110 * math.sqrt(1 - k * k)))
        for y in (0.27, 0.73):
            half = w * 0.3 * math.sqrt(1 - ((y - 0.5) / 0.42) ** 2)
            d.rectangle((cx - half, h * (y - 0.012), cx + half, h * (y + 0.012)), fill=215)
        d.polygon([(w * x, h * y) for x, y in ((0.42, 0.33), (0.52, 0.40), (0.50, 0.46), (0.64, 0.53), (0.58, 0.58), (0.68, 0.68),
                                               (0.52, 0.61), (0.53, 0.56), (0.41, 0.49), (0.45, 0.43))], fill=15)
    elif name == "prop_stack":
        x0, y0, x1, y1 = w * 0.1, h * 0.16, w * 0.9, h * 0.84
        d.rectangle((x0, y0, x1, y1), fill=190)
        d.rectangle((x0 + w * 0.03, y0 + w * 0.03, x1 - w * 0.03, y1 - w * 0.03), fill=165)
        for i in range(6):
            for j in range(3):
                x, y = x0 + (x1 - x0) * (i + 0.75) / 6.5, y0 + (y1 - y0) * (j + 0.75) / 3.5
                d.rectangle((x - w * 0.035, y - w * 0.035, x + w * 0.035, y + w * 0.035), fill=120)
    elif name == "item_core":
        for k, v in ((0.85, 150), (0.65, 210)):
            d.rectangle((cx - R * k, cy - R * k, cx + R * k, cy + R * k), fill=v)
    elif name == "item_seal":
        for k, v in ((1, 150), (0.86, 120), (0.8, 160), (0.55, 130), (0.5, 175)):
            disc(R * k, v)
    elif name == "item_cryo":  # nozzle up, barrel, a tank on each side, grip at the bottom
        d.rectangle((cx - w * 0.1, h * 0.1, cx + w * 0.1, h * 0.55), fill=190)
        for sx in (-1, 1):
            x = cx + sx * w * 0.24
            d.rounded_rectangle((x - w * 0.11, h * 0.42, x + w * 0.11, h * 0.74), int(w * 0.1), fill=170)
        d.rectangle((cx - w * 0.15, h * 0.5, cx + w * 0.15, h * 0.78), fill=205)
        d.rectangle((cx - w * 0.07, h * 0.78, cx + w * 0.07, h * 0.9), fill=140)
    elif name == "item_note":
        d.polygon([(w * 0.2, h * 0.12), (w * 0.7, h * 0.12), (w * 0.82, h * 0.24), (w * 0.8, h * 0.88), (w * 0.18, h * 0.86)], fill=150)
    elif name == "vent_court":
        for kx, ky, v in ((1.05, 0.8, 190), (0.85, 0.6, 40)):
            d.ellipse((cx - R * kx, cy - R * ky, cx + R * kx, cy + R * ky), fill=v)
        for i in (-1, 0, 1):
            d.rectangle((cx + i * R * 0.42 - R * 0.06, cy - R * 0.62, cx + i * R * 0.42 + R * 0.06, cy + R * 0.62), fill=170)
    else:
        return None
    return im.filter(ImageFilter.GaussianBlur(3)).convert("RGB")


def background_left(mask):
    """Share of the picture's outer edge that is still solid. Sprites have a margin, so it should be about 0."""
    m = mask.convert("L")
    w, h = m.size
    b = max(4, w // 100)
    strips = [m.crop(q).histogram() for q in ((0, 0, w, b), (0, h - b, w, h), (0, 0, b, h), (w - b, 0, w, h))]
    return sum(sum(q[128:]) for q in strips) / sum(sum(q) for q in strips)


def cut_out(rgb, mask, long_side):
    """RGB + matte -> trimmed, despilled, resized RGBA."""
    r, g, b = rgb.convert("RGB").split()
    # Remove green spill: green may not exceed the brighter of red and blue.
    g = ImageChops.darker(g, ImageChops.lighter(r, b))
    a = mask.convert("L").resize(rgb.size, Image.LANCZOS)
    a = a.point(lambda v: 0 if v < 10 else 255 if v > 244 else v)  # the matte stops at 250 to 254: make it solid
    rgba = Image.merge("RGBA", (r, g, b, a))
    box = a.point(lambda v: 255 if v > 24 else 0).getbbox()
    if not box:
        return None
    pad = 4
    box = (max(0, box[0] - pad), max(0, box[1] - pad), min(rgba.width, box[2] + pad), min(rgba.height, box[3] + pad))
    rgba = rgba.crop(box)
    s = long_side / max(rgba.size)
    return rgba.resize((max(1, round(rgba.width * s)), max(1, round(rgba.height * s))), Image.LANCZOS)


def seed_for(name, offset):
    return (int(hashlib.sha1(name.encode()).hexdigest()[:8], 16) + offset) % (2 ** 32)


# ----------------------------------------------------------------------------- workflow

def build(c, asset, styles, refs, template, n, seed, drawn=False, over=None):
    folder = asset["folder"]
    s = dict(SETTINGS[folder])
    if folder == "exp":
        s.update(EXP_GROUP_DEPTH.get(EXP_GROUP_OF.get(asset["name"]), {}))
        if STYLE_OF.get(asset["name"]) in STYLE_IPA:
            s["ipa"] = STYLE_IPA[STYLE_OF[asset["name"]]]
    s.update({k: v for k, v in (over or {}).items() if v is not None})
    w, h = bucket(aspect_from(asset["desc"], folder))
    if folder == "exp":
        pos = f"{styles['exp']} {asset['prompt']}"
        neg = styles["exp_neg"]
        if EXP_GROUP_OF.get(asset["name"]) == "figure":
            pos += ", strict overhead view, camera pointing straight down, top of the head and shoulders seen from above, like a top-down shooter game sprite"
            neg += ", standing, full body, legs, feet, face, character turnaround, front view of a person, rifle, gun, ground, grass, terrain"
    else:
        pos = f"{styles[folder]} {asset['prompt']}"
        neg = NEGATIVE[folder]
        if asset["name"].startswith("m_"):
            # Without this SDXL paints a 3D room with statues instead of the wall itself.
            pos = ("flat ancient mural filling the entire frame edge to edge, a painted wall surface seen straight on, "
                   "2D painting on stone, " + pos)
            neg += ", 3d scene, room, cave interior, floor, ground, perspective, statues, sculptures, people standing, archway"

    g = {}
    g["ckpt"] = c.node("CheckpointLoaderSimple", ckpt_name=CHECKPOINT)
    g["ipl"] = c.node("IPAdapterUnifiedLoader", model=["ckpt", 0], preset=IPADAPTER_PRESET)
    for i, r in enumerate(refs):
        g[f"ref{i}"] = c.node("LoadImage", image=r)
    last = "ref0"
    for i in range(1, len(refs)):
        g[f"batch{i}"] = c.node("ImageBatch", image1=[last, 0], image2=[f"ref{i}", 0])
        last = f"batch{i}"
    g["ipa"] = c.node("IPAdapterAdvanced", model=["ipl", 0], ipadapter=["ipl", 1], image=[last, 0],
                      weight=s["ipa"], weight_type="style transfer", combine_embeds="average",
                      start_at=0.0, end_at=s.get("ipa_end", 1.0), embeds_scaling="V only")
    g["pos"] = c.node("CLIPTextEncode", clip=["ckpt", 1], text=pos)
    g["neg"] = c.node("CLIPTextEncode", clip=["ckpt", 1], text=neg)
    cond_p, cond_n = ["pos", 0], ["neg", 0]

    if folder == "exp":
        g["tpl"] = c.node("LoadImage", image=template)
        depth = "tpl"  # a drawn guide already is a depth map
        if not drawn:
            depth_cls = next((d for d in DEPTH_NODES if c.has(d)), None)
            if not depth_cls:
                sys.exit("No depth preprocessor found. Is comfyui_controlnet_aux loaded?")
            g["depth"] = c.node(depth_cls, image=["tpl", 0], resolution=1024)
            depth = "depth"
        g["cnl"] = c.node("ControlNetLoader", control_net_name=CONTROLNET)
        g["cn"] = c.node("ControlNetApplyAdvanced", positive=cond_p, negative=cond_n, control_net=["cnl", 0],
                         image=[depth, 0], strength=s["depth"], start_percent=0.0, end_percent=s["depth_end"],
                         vae=["ckpt", 2])
        cond_p, cond_n = ["cn", 0], ["cn", 1]

    g["lat"] = c.node("EmptyLatentImage", width=w, height=h, batch_size=n)
    g["ks"] = c.node("KSampler", model=["ipa", 0], positive=cond_p, negative=cond_n, latent_image=["lat", 0],
                     seed=seed, steps=s["steps"], cfg=s["cfg"], sampler_name="dpmpp_2m_sde",
                     scheduler="karras", denoise=1.0)
    g["dec"] = c.node("VAEDecode", samples=["ks", 0], vae=["ckpt", 2])
    g["save"] = c.node("SaveImage", images=["dec", 0], filename_prefix=f"lightreapers/{asset['name']}")

    if folder == "exp":
        rmbg_model = next((m for m in RMBG_MODELS if m in c.options("RMBG", "model")), None)
        if not rmbg_model:
            sys.exit(f"RMBG node has none of {RMBG_MODELS}: {c.options('RMBG', 'model')}")
        g["rmbg"] = c.node("RMBG", image=["dec", 0], model=rmbg_model, refine_foreground=True)
        # RMBG output 1 is the matte (foreground = 1). Save it as a grey image and join in Python.
        g["m2i"] = c.node("MaskToImage", mask=["rmbg", 1])
        g["savem"] = c.node("SaveImage", images=["m2i", 0], filename_prefix=f"lightreapers/{asset['name']}_mask")
    return g


def folder_size(folder):
    sizes = [Image.open(p).size for p in (CONCEPT / folder).glob("*.webp")]
    return max(set(sizes), key=sizes.count)


def generate(c, asset, styles, args):
    name, folder = asset["name"], asset["folder"]
    out_dir = OUT / folder
    out_dir.mkdir(parents=True, exist_ok=True)
    targets = [out_dir / f"{name}_v{i + 1}.webp" for i in range(args.variations)]
    if not args.force and all(t.exists() for t in targets):
        print(f"  {name}: already rendered, skipping (use --force)")
        return

    template, long_side, drawn = None, None, False
    if folder == "exp":
        tpl_name, ref_names = EXP_GROUPS[EXP_GROUP_OF.get(name, "item")]
        w, h = bucket(aspect_from(asset["desc"], folder))
        tpl_img = load_art("exp", tpl_name)
        long_side = EXP_LONG_SIDE.get(name, max(tpl_img.size))
        guide = draw_guide(name, w, h)
        drawn = guide is not None
        template = c.upload(guide or template_canvas(tpl_img, w, h), f"guide_{name}_{w}x{h}.png")
        ref_paths = STYLE_REFS[STYLE_OF[name]] if name in STYLE_OF else [f"exp/{r}" for r in ref_names]
        refs = [c.upload(on_background(load_art(*r.split("/")), GREY, margin=0.08), f"ref_{r.replace('/', '_')}.png")
                for r in ref_paths]
        print(f"  {name} -> exp/  shape {'drawn' if drawn else tpl_name}, style {', '.join(ref_paths)}, "
              f"{w}x{h}, long side {long_side}px")
    elif folder == "portratt":
        lead = PORTRAIT_REFS.get(name)
        ref_names = ([lead] if lead else []) + [r for r in PORTRAIT_DEFAULT_REFS if r != lead]
        ref_names = ref_names[:3]
        refs = [c.upload(on_background(load_art("portratt", r), (0, 0, 0)), f"ref_portratt_{r}.png") for r in ref_names]
        print(f"  {name} -> portratt/  refs {', '.join(ref_names)}")
    else:
        ref_names = LORE_REFS_COURT if name in ("m_compact", "e3_record", "e3_pilot", "e3_cell", "e3_docket") else LORE_REFS
        refs = [c.upload(on_background(load_art("lore", r), (0, 0, 0)), f"ref_lore_{r}.png") for r in ref_names]
        print(f"  {name} -> lore/  refs {', '.join(ref_names)}")

    graph = build(c, asset, styles, refs, template, args.variations, seed_for(name, args.seed), drawn,
                  dict(ipa=args.style, depth=args.shape))
    if args.dry_run:
        print(json.dumps(graph, indent=1)[:4000])
        return
    t0 = time.time()
    outputs = c.run(graph)
    images = [c.fetch(r) for r in outputs["save"]["images"]]
    masks = [c.fetch(r) for r in outputs["savem"]["images"]] if folder == "exp" else []

    raw_dir = OUT / "_raw" / folder
    raw_dir.mkdir(parents=True, exist_ok=True)
    for i, img in enumerate(images[: args.variations]):
        img.save(raw_dir / f"{name}_v{i + 1}.png")
        if folder == "exp":
            sprite = cut_out(img, masks[i], long_side)
            if sprite is None:
                print(f"    v{i + 1}: background removal left nothing, see {raw_dir / f'{name}_v{i + 1}.png'}")
                continue
            left = background_left(masks[i])
            if left > 0.01:
                print(f"    v{i + 1}: background is left around it ({left:.0%} of the edge), don't use this one as it is")
            sprite.save(targets[i], "WEBP", quality=92, method=6)
        else:
            ImageOps.fit(img.convert("RGB"), folder_size(folder), Image.LANCZOS).save(targets[i], "WEBP", quality=90, method=6)
    print(f"    done in {time.time() - t0:.0f}s -> {out_dir}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--server", default="http://127.0.0.1:8188")
    ap.add_argument("--only", help="comma-separated names, e.g. usher,kade,m_harvest")
    ap.add_argument("--folders", default=",".join(FOLDERS), help="which of exp,portratt,lore to render")
    ap.add_argument("--variations", type=int, default=4)
    ap.add_argument("--seed", type=int, default=0, help="offset added to each image's fixed seed; change for new takes")
    ap.add_argument("--style", type=float, help="how strongly to follow the style references, 0 to 1 (default: per image type)")
    ap.add_argument("--shape", type=float, help="exp only: how strongly to follow the shape guide, 0 to 1 (default 0.55, figures 0.5)")
    ap.add_argument("--force", action="store_true", help="render again even if the files exist")
    ap.add_argument("--list", action="store_true", help="show the missing list and what would be rendered, then stop")
    ap.add_argument("--dry-run", action="store_true", help="build and print the workflows without rendering")
    args = ap.parse_args()

    assets, styles = read_list()
    only = {n.strip() for n in args.only.split(",")} if args.only else None
    folders = {f.strip() for f in args.folders.split(",")}
    if only:
        unknown = only - {a["name"] for a in assets}
        if unknown:
            sys.exit(f"Not on the missing list: {', '.join(sorted(unknown))}")

    todo = []
    for a in assets:
        if only and a["name"] not in only:
            continue
        status = "render"
        if a["prompt"] is None:
            status = "SKIP: no prompt found in the markdown"
        elif a["folder"] not in FOLDERS:
            status = f"skip: belongs in {a['folder']}/"
        elif a["folder"] not in folders:
            status = "skip: folder not selected"
        if args.list or status != "render":
            print(f"{a['name']:<12} {a['folder']:<9} {status}")
        if status == "render":
            todo.append(a)
    if args.list:
        return
    if not todo:
        print("Nothing to render.")
        return

    try:
        c = Comfy(args.server)
    except (urllib.error.URLError, ConnectionError) as e:
        sys.exit(f"Can't reach ComfyUI at {args.server} ({e}). Start ComfyUI first, or pass --server.")
    c.require_model("CheckpointLoaderSimple", "ckpt_name", CHECKPOINT)
    if any(a["folder"] == "exp" for a in todo):
        c.require_model("ControlNetLoader", "control_net_name", CONTROLNET)

    print(f"Rendering {len(todo)} image(s), {args.variations} variations each, into {OUT}")
    failed, streak = [], 0
    for a in todo:
        try:
            generate(c, a, styles, args)
            streak = 0
        except (SystemExit, Exception) as e:  # one bad image shouldn't end a long batch
            print(f"    FAILED {a['name']}: {str(e)[:500]}")
            failed.append(a["name"])
            streak += 1
            if streak >= 3:
                sys.exit("Three failures in a row, stopping. Is ComfyUI still running?")
    if failed:
        sys.exit(f"Failed: {', '.join(failed)}. Run again with --only to retry them.")


if __name__ == "__main__":
    main()
