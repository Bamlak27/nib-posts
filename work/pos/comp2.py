import cv2, numpy as np, json, os
from PIL import Image, ImageEnhance
from scipy import ndimage as ndi
K=3
scene=np.array(Image.open('source/pos_scene.png').convert('RGB')).astype(float)
H0,W0=scene.shape[:2]; S=np.diag([K,K,1.0])
def warp(img,H):
    w=cv2.warpPerspective(img,S@H,(W0*K,H0*K),flags=cv2.INTER_CUBIC,borderValue=0)
    return cv2.resize(w,(W0,H0),interpolation=cv2.INTER_AREA).astype(float)
def rr(w,h,r):
    m=np.zeros((h,w),np.uint8); cv2.rectangle(m,(r,0),(w-r,h),255,-1); cv2.rectangle(m,(0,r),(w,h-r),255,-1)
    for cx,cy in [(r,r),(w-r,r),(r,h-r),(w-r,h-r)]: cv2.circle(m,(cx,cy),r,255,-1)
    return m
# screen
pos=np.array(Image.open('source/pos_src.png').convert('RGBA'))
x0,y0,x1,y1=227,533,722,1417
d=Image.fromarray(pos[y0:y1,x0:x1,:3]); d=ImageEnhance.Color(d).enhance(1.08); d=np.array(d)
rgba=np.dstack([d,rr(x1-x0,y1-y0,10)]).astype(np.uint8)
H=np.load('work/pos/H_screen.npy')@np.array([[1,0,x0],[0,1,y0],[0,0,1]],float)
w=warp(rgba,H); a=w[...,3:4]/255.0
out=scene*(1-a)+w[...,:3]*a
# card
card=np.array(Image.open('source/card_platinum_src.png').convert('RGBA'))
Hc=np.load('work/pos/H_card.npy'); wc=warp(card,Hc); ac=wc[...,3]/255.0
# thumb occlusion: dark brown skin pixels right of the card text, from the ORIGINAL scene
tb=[int(v) for v in os.environ.get('THUMB','858,520,915,650').split(',')]
r,g,b=[scene[...,i] for i in range(3)]
sk=(r<float(os.environ.get('RMAX','190')))&(b<135)&((r-b)>25)
box=np.zeros((H0,W0),bool); box[tb[1]:tb[3],tb[0]:tb[2]]=True
sk&=box; sk=ndi.binary_closing(sk,np.ones((5,5))); sk=ndi.binary_fill_holes(sk)
lab,n=ndi.label(sk); 
if n: sizes=ndi.sum(sk,lab,range(1,n+1)); sk=lab==(1+int(np.argmax(sizes)))
Image.fromarray((sk*255).astype(np.uint8)).save('work/pos/thumb_mask.png')
f=ndi.gaussian_filter(sk.astype(float),0.9)
ac=ac*(1-f)
out=out*(1-ac[...,None])+wc[...,:3]*ac[...,None]
Image.fromarray(np.clip(out,0,255).astype(np.uint8)).save('source/pos_comp.png')
