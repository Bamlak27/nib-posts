import cv2, numpy as np
from PIL import Image, ImageFilter, ImageEnhance
from scipy import ndimage as ndi
K=3
scene=np.array(Image.open('source/pos_scene.png').convert('RGB')).astype(float)
H0,W0=scene.shape[:2]
S=np.diag([K,K,1.0])
def warp(img_rgba,H):
    Hk=S@H
    w=cv2.warpPerspective(img_rgba,Hk,(W0*K,H0*K),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
    return cv2.resize(w,(W0,H0),interpolation=cv2.INTER_AREA).astype(float)
def rrmask(w,h,r):
    m=np.zeros((h,w),np.uint8); cv2.rectangle(m,(r,0),(w-r,h),255,-1); cv2.rectangle(m,(0,r),(w,h-r),255,-1)
    for cx,cy in [(r,r),(w-r,r),(r,h-r),(w-r,h-r)]: cv2.circle(m,(cx,cy),r,255,-1)
    return m
# ---- screen
pos=np.array(Image.open('/home/claude/up/nibtera_pos.png').convert('RGBA'))
x0,y0,x1,y1=227,533,722,1417
disp=pos[y0:y1,x0:x1,:3].copy()
dimg=Image.fromarray(disp); dimg=ImageEnhance.Color(dimg).enhance(1.08); dimg=ImageEnhance.Brightness(dimg).enhance(1.01)
disp=np.array(dimg)
m=rrmask(x1-x0,y1-y0,10)
rgba=np.dstack([disp,m]).astype(np.uint8)
T=np.array([[1,0,x0],[0,1,y0],[0,0,1]],float)
H=np.load('work/pos/H_screen.npy')@T
w=warp(rgba,H); a=w[...,3:4]/255.0
out=scene*(1-a)+w[...,:3]*a
# ---- erase the generated card (smooth bg fit), keep the hand
old=np.float32(__import__('json').loads(__import__('os').environ['OLDQ']))
om=np.zeros((H0,W0),np.uint8); cv2.fillPoly(om,[old.astype(np.int32)],255); om=cv2.dilate(om,np.ones((15,15),np.uint8))>0
r,g,b=[out[...,i] for i in range(3)]
handbox=np.zeros((H0,W0),bool); handbox[440:780,828:1100]=True
skin0=((r-g)>=6)&((g-b)<1.6*(r-g)+10)&(r>150)&(g>115)&(b>85)&(r>b+8)&handbox
skin0=ndi.binary_opening(skin0,np.ones((3,3)));skin0=ndi.binary_closing(skin0,np.ones((5,5)))
lab,n=ndi.label(skin0); sizes=ndi.sum(skin0,lab,range(1,n+1)); hand=np.isin(lab,[i+1 for i,v in enumerate(sizes) if v>800])
fill=om&~hand
ring=cv2.dilate(om.astype(np.uint8),np.ones((41,41),np.uint8)).astype(bool)&~om&~ndi.binary_dilation(hand,iterations=6)
ys,xs=np.where(ring); A=np.stack([np.ones_like(xs),xs,ys,xs*xs,ys*ys,xs*ys],1).astype(float)
fy,fx=np.where(fill); B=np.stack([np.ones_like(fx),fx,fy,fx*fx,fy*fy,fx*fy],1).astype(float)
for c in range(3):
    coef,*_=np.linalg.lstsq(A,out[ys,xs,c],rcond=None); out[fy,fx,c]=B@coef
rng=np.random.default_rng(1); out[fy,fx]+=rng.normal(0,1.2,(len(fy),1))
Image.fromarray((hand*255).astype(np.uint8)).save('work/pos/hand.png')
# ---- card
card=np.array(Image.open('/home/claude/up/nib_platinum_card.png').convert('RGBA')).astype(np.uint8)
Hc=np.load('work/pos/H_card.npy')
wc=warp(card,Hc); ac=wc[...,3]/255.0
import os
tb=[int(v) for v in os.environ.get('THUMB','828,515,910,602').split(',')]
fing=np.zeros((H0,W0),bool); fing[tb[1]:tb[3],tb[0]:tb[2]]=True; fing&=hand
fing=ndi.gaussian_filter(fing.astype(float),0.8)
ac=ac*(1-fing)
out=out*(1-ac[...,None])+wc[...,:3]*ac[...,None]
Image.fromarray(np.clip(out,0,255).astype(np.uint8)).save('source/pos_comp.png')
Image.fromarray((fing*255).astype(np.uint8)).save('work/pos/fing.png')
