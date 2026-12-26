"""Earth without the grey wedge: the old picture everywhere except where India and the lights around it were."""
import numpy as np
from pathlib import Path
from PIL import Image
from scipy import ndimage as N
import scenes as C
O=Path("C:/AI-studio/lightreapers/temp_renders/round6/intro"); a=np.asarray(C.pic(1)).astype(float); r=np.asarray(Image.open(O/"intro1_v2.webp").convert("RGB")).astype(float)
yy,xx=np.mgrid[0:C.H,0:C.W]; G,*_=C.globe(); rho=np.hypot(xx-G[0],yy-G[1])
m=C.poly([(655,430),(700,415),(800,455),(890,470),(905,560),(840,730),(780,705),(660,560)],[(590,340),(690,325),(720,400),(690,440),(600,420)],blur=0)
k=N.gaussian_filter((np.asarray(m.filter(C.ImageFilter.MaxFilter(25)))>0).astype(float),12)[...,None]; o=a*(1-k)+r*k
z=(xx>860)&(yy>340)&(yy<850)&(rho<G[2]-6)  # amber city lights of South East Asia along the edge: take the warmth out, keep the brightness of the sea around
bg=np.stack([N.median_filter(o[340:850,850:1040,c],25) for c in range(3)],-1); f=o.copy(); f[340:850,850:1040]=bg
w=N.gaussian_filter((N.binary_dilation(z&(o[...,0]-bg.mean()*0>o[...,2]*.9)&(o[...,0]>f[...,0]+14),iterations=4)).astype(float),2)[...,None]; o=o*(1-w)+f*w
Image.fromarray(o.clip(0,255).astype("uint8")).save(O/"intro1_v3.webp","WEBP",quality=92,method=6)
