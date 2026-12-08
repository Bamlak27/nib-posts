import cv2,numpy as np
from scipy import ndimage as ndi
g=cv2.imread('gpt_b_ui.png');f=g.astype(np.float32)
mn=f.min(2);mx=f.max(2);sat=mx-mn;lum=cv2.cvtColor(g,cv2.COLOR_BGR2GRAY).astype(np.float32)
scr=cv2.imread('gpt_b_scr_filled.png',0)>0
obj=(sat>28)|(lum<175)|scr
obj=cv2.morphologyEx(obj.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
obj=ndi.binary_fill_holes(obj)
n,lab,st,_=cv2.connectedComponentsWithStats(obj.astype(np.uint8))
keep=np.zeros_like(obj)
for i in range(1,n):
    if st[i,4]>60: keep|=lab==i
keep=cv2.erode(keep.astype(np.uint8),np.ones((3,3),np.uint8))
ob=cv2.GaussianBlur(keep.astype(np.float32),(0,0),0.7)
# soften edge: unmix from white for edge pixels
edge=(ob>0.02)&(ob<0.98)
sh=np.clip((248-lum)/248*1.2,0,0.55)*(1-ob);sh=cv2.GaussianBlur(sh,(0,0),1.2)
alpha=np.clip(ob+sh,0,1)
rgb=f*ob[...,None]+np.float32([20,28,34])*(1-ob[...,None])
rgba=np.dstack([np.clip(rgb,0,255),alpha*255]).astype(np.uint8)
ys,xs=np.where(alpha>0.03);x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max();print('crop',x0,y0,x1,y1)
cv2.imwrite('../../source/sunday_chair_phone.png',rgba[y0:y1+1,x0:x1+1])
