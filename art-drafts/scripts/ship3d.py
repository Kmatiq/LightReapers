"""The game's Sunsmith sprite as a simple solid, seen from any angle. render(yaw, elev, roll, length) -> RGBA"""
import numpy as np
from PIL import Image
from scipy import ndimage as N
def render(sprite,yaw,elev,roll,length,persp=.0012,glow=False):
    s=Image.open(sprite).convert("RGBA"); q=5; s=s.resize((s.width*q,s.height*q),Image.LANCZOS); a=np.asarray(s).astype(float); A=a[...,3]>128; h,w=A.shape
    dt=N.distance_transform_edt(A); z=np.minimum(dt,75.)**.75*1.9; z=N.gaussian_filter(z,7)*A
    yy,xx=np.nonzero(A); X=(xx-w/2); Y=(yy-h/2); Z=z[yy,xx]; col=a[yy,xx,:3]; k=length/w
    gy,gx=np.gradient(z); sh=np.clip(1-.25*(gx+gy)[yy,xx],.55,1.25)[:,None]
    r,e,b=(np.radians(v) for v in(yaw,elev,roll)); P=[];C=[]
    for t in np.linspace(-.55,1,60):
        top=t>.985; m=slice(None) if top else dt[yy,xx]<16; zz=Z[m]*t if not top else Z
        x,y,zz=X[m],Y[m],(zz if t>=0 else Z[m]*t)
        y,zz=y*np.cos(b)-zz*np.sin(b),y*np.sin(b)+zz*np.cos(b)
        u,v=x*np.cos(r)-y*np.sin(r),x*np.sin(r)+y*np.cos(r)
        P.append(np.stack([u,v*np.sin(e)-zz*np.cos(e),v*np.cos(e)+zz*np.sin(e)],1)); C.append(col[m]*sh[m]*(1 if top else .42+.3*max(t,0)))
    P=np.concatenate(P)*k; C=np.concatenate(C); o=np.argsort(P[:,2],kind="stable"); f=1+P[:,2]*persp; S=int(length*1.7); im=np.zeros((S,S,4),"uint8")
    px=np.clip((P[:,0]*f+S/2).astype(int),0,S-1)[o]; py=np.clip((P[:,1]*f+S/2).astype(int),0,S-1)[o]; im[py,px,:3]=np.clip(C[o],0,255); im[py,px,3]=255
    al=N.binary_closing(im[...,3]>0,iterations=2); idx=N.distance_transform_edt(im[...,3]==0,return_distances=False,return_indices=True); im=im[idx[0],idx[1]]; im[...,3]=al*255
    return Image.fromarray(im)
if __name__=="__main__":
    sp="../ships/concept/skepp/solsmeden.webp"; out=Image.new("RGB",(1800,1200),"#334"); 
    for i,(y,e,r) in enumerate([(20,35,0),(30,28,0),(150,35,0),(-35,40,-15),(-40,30,0),(-30,50,-25)]):
        im=render(sp,y,e,r,350); out.paste(im,(i%3*600,i//3*600),im)
    out.save("angles.png")
