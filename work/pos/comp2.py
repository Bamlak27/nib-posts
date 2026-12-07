import cv2, numpy as np, json, os
from PIL import Image, ImageEnhance
from scipy import ndimage as ndi
K=3
SC=float(os.environ.get('SC','1'))
_s=Image.open('source/pos_scene.png').convert('RGB')
if SC!=1: _s=_s.resize((round(_s.width*SC),round(_s.height*SC)),Image.LANCZOS)
scene=np.array(_s).astype(float)
H0,W0=scene.shape[:2]; S=np.diag([K,K,1.0])@np.diag([SC,SC,1.0])
OUT=os.environ.get('OUT','source/pos_comp.png')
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
# thumb occlusion: manual polygon (traced on 5x view), from the ORIGINAL scene
poly=np.array(json.loads(os.environ.get('THUMBPOLY','[[880,556.4],[896,555.2],[914,556.4],[960,558],[960,632],[926,632],[900,624],[877,614],[862,604],[856.5,588],[856,578],[862,567],[871,560]]')),np.int32)
mk=np.zeros((H0*4,W0*4),np.uint8); cv2.fillPoly(mk,[np.round(poly.astype(float)*4*SC).astype(np.int32)],255); mk=cv2.resize(mk,(W0,H0),interpolation=cv2.INTER_AREA)
sk=mk>127
Image.fromarray(mk).save('work/pos/thumb_mask.png')
f=ndi.gaussian_filter(mk.astype(float)/255,0.7)
ac=ac*(1-f)
out=out*(1-ac[...,None])+wc[...,:3]*ac[...,None]
Image.fromarray(np.clip(out,0,255).astype(np.uint8)).save(OUT)
