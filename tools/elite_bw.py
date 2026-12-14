#!/usr/bin/env python3
"""Black-and-white 'Starta komplekts' treatment for the Elite page photos with other people:
rembg cut-out, punchy B&W subject, dim ghost background with film scratches, orange-red
glitch streaks behind the silhouette, orange outline and glow, vignette and grain.
Needs: pip install 'rembg[cpu]' scipy pillow numpy. Run from the repo root:
  python3 tools/elite_bw.py isnet-general-use        (all photos) -> assets/elite/bw-*.webp
"""
import sys, numpy as np
from PIL import Image, ImageFilter, ImageOps
from scipy import ndimage as ndi
from rembg import remove, new_session
SRC='assets/par-mani/img/'; OUT='assets/elite/'
import os; os.makedirs(OUT,exist_ok=True)
sess=new_session(sys.argv[1] if len(sys.argv)>1 else 'isnet-general-use')
rng=np.random.default_rng(7)
H_OR=np.array([255,107,26],np.float32); H_RD=np.array([200,40,28],np.float32); H_OX=np.array([90,18,12],np.float32)

def curve(g):  # punchy B&W
    g=np.clip((g-0.06)/0.86,0,1)
    s=g*g*(3-2*g); return np.clip(s*1.06-0.02,0,1)

def scratches(h,w):
    im=Image.new('L',(w,h),0); from PIL import ImageDraw; d=ImageDraw.Draw(im)
    for _ in range(int(w*h/60000)+6):
        x=rng.uniform(0,w); y=rng.uniform(0,h); a=rng.uniform(-1.3,1.3)+np.pi/2*rng.choice([0,1]); L=rng.uniform(40,260)
        d.line([(x,y),(x+np.cos(a)*L,y+np.sin(a)*L)],fill=int(rng.uniform(30,90)),width=1)
    return np.asarray(im,np.float32)/255

def run(name, side='left', bgk=0.16, pos=None):
    im=Image.open(SRC+name+'.webp').convert('RGB'); w,h=im.size
    cut=remove(im,session=sess,post_process_mask=True)
    m=np.asarray(cut.split()[-1],np.float32)/255
    lab,n=ndi.label(m>0.5); keep=np.zeros_like(m,bool)
    for i,a in enumerate(ndi.sum(np.ones_like(m),lab,range(1,n+1))):
        if a>0.015*w*h: keep|=lab==i+1
    m=m*ndi.binary_dilation(keep,iterations=3)
    m=ndi.gaussian_filter(m,0.6)
    rgb=np.asarray(im,np.float32)/255
    g=rgb@np.array([.3,.59,.11],np.float32)
    subj=curve(g)
    # background: dim B&W ghost of the place
    bgg=ndi.gaussian_filter(g,2)*bgk
    base=np.stack([bgg]*3,-1)*np.array([1,.96,.93])+np.array([.012,.010,.009])
    base+=scratches(h,w)[...,None]*0.18
    # streaks: per-row-band horizontal smear of the silhouette away from the subject
    hard=(m>0.5).astype(np.float32)
    streak=np.zeros((h,w),np.float32)
    y=0
    while y<h:
        bh=int(rng.integers(1,7)); L=int(rng.integers(w//50,w//6)); amp=0 if rng.random()<.35 else rng.uniform(.25,.95)
        band=hard[y:y+bh]
        k=np.zeros(L*2+1,np.float32); 
        if side=='left': k[L:]=np.linspace(1,0,L+1)
        else: k[:L+1]=np.linspace(0,1,L+1)
        sm=ndi.convolve1d(band,k/ k.max(),axis=1,mode='constant')
        streak[y:y+bh]=np.clip(sm,0,1)*amp
        y+=bh
    streak=np.clip(streak-hard,0,1)
    t=np.clip(streak,0,1)[...,None]
    col=H_OX/255*(1-t)+ (H_RD/255*(1-t)+H_OR/255*t)*t
    base=base*(1-t*0.75)+col*t*0.85
    # glow + outline
    dil=ndi.binary_dilation(hard,iterations=max(2,w//450)).astype(np.float32)
    ring=np.clip(dil-hard,0,1); ring=ndi.gaussian_filter(ring,0.7)
    glow=ndi.gaussian_filter(dil,w/120)*0.55
    base=base+ (H_OR/255)[None,None]*glow[...,None]*(1-hard[...,None])*0.6
    S=np.stack([subj]*3,-1)
    out=base*(1-m[...,None])+S*m[...,None]
    out=out*(1-ring[...,None])+(H_OR/255)*ring[...,None]
    # vignette + grain
    yy,xx=np.mgrid[0:h,0:w]; r=np.sqrt(((xx-w/2)/(w*.75))**2+((yy-h/2)/(h*.75))**2)
    out*= (1-0.45*np.clip(r-0.35,0,1))[...,None]
    out+=rng.normal(0,0.035,(h,w))[...,None]
    o=Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8))
    o.save(OUT+'bw-'+name+'.webp',quality=86)

    print(name,'done')

jobs={'offer-mentor2':'left','client-1':'left','client-2':'right','client-3':'left','client-4':'right','client-5':'left','client-6':'right','recovery-sauna':'left','rsu-blazer':'left'}
for n in (sys.argv[2:] or jobs): run(n,jobs[n])
