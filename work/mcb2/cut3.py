import cv2,numpy as np
from scipy import ndimage as ndi
im=cv2.imread('bags_hand3_raw.png').astype(np.float32)
H,W=im.shape[:2]
d=np.abs(im-255).max(2)
bg=d<12
lab,n=ndi.label(bg)
border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
bgc=np.isin(lab,list(border))
# small enclosed white holes (between handles) that are pure white -> bg too
hole=bg&~bgc
lab2,n2=ndi.label(hole)
sizes=ndi.sum(hole,lab2,range(1,n2+1))
for i,s in enumerate(sizes):
    if s>=60: bgc|=(lab2==i+1)
fg=~bgc
fg=ndi.binary_opening(fg,np.ones((2,2)))
sure=ndi.binary_erosion(fg,iterations=3)
unk=ndi.binary_dilation(fg,iterations=2)&~sure
# alpha in unknown band via colour distance to white vs nearest sure-fg colour
dist,(iy,ix)=ndi.distance_transform_edt(~sure,return_indices=True)
F=im[iy,ix];B=np.full_like(im,255)
num=((im-B)*(F-B)).sum(2);den=((F-B)**2).sum(2)+1e-3
a=np.clip(num/den,0,1)
alpha=np.where(sure,1.0,np.where(unk,a,0.0))
alpha=cv2.GaussianBlur(alpha.astype(np.float32),(0,0),0.6)
alpha[sure]=1
# decontaminate
A=np.clip(alpha,1e-3,1)[...,None]
Fc=np.where(alpha[...,None]>0.02,(im-(1-A)*B)/A,im)
Fc=np.clip(Fc,0,255)
out=np.dstack([Fc,alpha*255]).astype(np.uint8)
cv2.imwrite('hand3_cut.png',out)
# previews
for name,col in (('prev_dark.png',(20,40,70)),('prev_brown.png',(30,60,110))):
    bgimg=np.zeros_like(im);bgimg[:]=col
    p=bgimg*(1-alpha[...,None])+Fc*alpha[...,None]
    cv2.imwrite(name,p.astype(np.uint8))
print('fg frac',fg.mean())
