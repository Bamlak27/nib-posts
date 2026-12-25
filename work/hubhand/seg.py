import cv2, numpy as np
im=cv2.imread('scene_raw.png');h,w=im.shape[:2]
filled=cv2.imread('island_mask.png',0)
hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)
g=((hsv[...,0]>40)&(hsv[...,0]<85)&(hsv[...,1]>150)).astype(np.uint8)
mask=np.full((h,w),cv2.GC_BGD,np.uint8)
cv2.rectangle(mask,(90,205),(600,1023),cv2.GC_PR_FGD,-1)
mask[(g>0)|(filled>0)]=cv2.GC_FGD
quad=np.load('quad1024.npy')
# phone body: quad enlarged
c=quad.mean(0);big=(c+(quad-c)*1.06).astype(np.int32);tmp=np.zeros((h,w),np.uint8);cv2.fillConvexPoly(tmp,big,1)
mask[tmp>0]=cv2.GC_FGD
# definite fg hand core
cv2.ellipse(mask,(330,690),(80,120),0,0,360,cv2.GC_FGD,-1)
cv2.ellipse(mask,(250,950),(110,60),-20,0,360,cv2.GC_FGD,-1)
bgd=np.zeros((1,65),np.float64);fgd=np.zeros((1,65),np.float64)
cv2.grabCut(im,mask,None,bgd,fgd,6,cv2.GC_INIT_WITH_MASK)
fg=((mask==1)|(mask==3)).astype(np.uint8)
n,l,st,_=cv2.connectedComponentsWithStats(fg);k=1+np.argmax(st[1:,4]);fg=(l==k).astype(np.uint8)
fg=cv2.morphologyEx(fg,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
cv2.imwrite('fg1024.png',fg*255)
v=im.copy();v[fg==0]=(v[fg==0]*0.25).astype(np.uint8);cv2.imwrite('/tmp/fg.png',cv2.resize(v,(640,640)))
