import cv2,numpy as np
from scipy import ndimage as ndi
S=2.5
src=cv2.imread('chair_src.png');f=src.astype(np.float32)
mn=f.min(2);mx=f.max(2);sat=mx-mn;lum=cv2.cvtColor(src,cv2.COLOR_BGR2GRAY).astype(np.float32)
scr=cv2.imread('scr_mask.png',0)>0
obj=(sat>38)|(lum<150)|scr|(cv2.imread('m_phone.png',0)>0)
obj=cv2.morphologyEx(obj.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
obj=ndi.binary_fill_holes(obj)
n,lab,st,_=cv2.connectedComponentsWithStats(obj.astype(np.uint8))
keep=np.zeros_like(obj)
for i in range(1,n):
    if st[i,4]>40: keep|=lab==i
big=cv2.imread('chair_ui.png');BH,BW=big.shape[:2]
ob=cv2.resize(keep.astype(np.float32),(BW,BH),interpolation=cv2.INTER_LINEAR)
ob=cv2.GaussianBlur(cv2.dilate(ob,np.ones((3,3),np.uint8)),(0,0),0.7)
L=cv2.resize(lum,(BW,BH),interpolation=cv2.INTER_LINEAR)
sh=np.clip((250-L)/250*1.15,0,0.6)*(1-ob)
sh=cv2.GaussianBlur(sh,(0,0),1.5)
alpha=np.clip(ob+sh,0,1)
rgb=big.astype(np.float32)*ob[...,None]+np.float32([20,28,34])*(1-ob[...,None])  # warm dark shadow (BGR)
rgba=np.dstack([np.clip(rgb,0,255),alpha*255]).astype(np.uint8)
ys,xs=np.where(alpha>0.02);x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
print('crop',x0,y0,x1,y1)
cv2.imwrite('../../source/jumma_chair_phone.png',rgba[y0:y1+1,x0:x1+1])
