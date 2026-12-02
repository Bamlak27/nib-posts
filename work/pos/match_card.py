import cv2, numpy as np
from PIL import Image
src=np.array(Image.open('/home/claude/up/nib_platinum_card.png').convert('RGBA'))
srcc=cv2.cvtColor(src[...,:3],cv2.COLOR_RGB2BGR); a=src[...,3]; srcc[a<10]=255
dst=cv2.imread('source/pos_scene.png')
S=cv2.cvtColor(srcc,cv2.COLOR_BGR2GRAY); X0,Y0,X1,Y1=540,440,880,700; D=cv2.cvtColor(dst[Y0:Y1,X0:X1],cv2.COLOR_BGR2GRAY)
sift=cv2.SIFT_create(4000)
k1,d1=sift.detectAndCompute(S,None); k2,d2=sift.detectAndCompute(D,None)
m=cv2.BFMatcher().knnMatch(d1,d2,k=2); g=[x for x,y in m if x.distance<0.75*y.distance]
p1=np.float32([k1[x.queryIdx].pt for x in g]); p2=np.float32([k2[x.trainIdx].pt for x in g])+[X0,Y0]
H,mask=cv2.findHomography(p1,p2,cv2.RANSAC,3.0); print(len(g),int(mask.sum())); np.save('work/pos/H_card.npy',H)
ys,xs=np.where(a>128); print('src bbox',xs.min(),ys.min(),xs.max(),ys.max())
