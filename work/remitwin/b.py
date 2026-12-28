import cv2,numpy as np
v1=cv2.imread('v1.png');v2=cv2.imread('v2.png');h,w=v1.shape[:2]
hsv=cv2.cvtColor(v1,40).astype(int);H,S,V=[hsv[...,i] for i in range(3)]
# wall-ish colour: tan hue, moderate saturation, smooth
wallc=((H>=10)&(H<=23)&(S>40)&(S<150)&(V>120))
g=cv2.GaussianBlur(v1,(0,0),2);
# connected to outer/lower-left wall seeds
n,l,st,_=cv2.connectedComponentsWithStats(cv2.morphologyEx(wallc.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3))),connectivity=4)
keep=np.zeros((h,w),bool)
for y,x in [(1000,200),(30,900),(30,30),(700,100),(1220,1200),(420,850),(480,200+430),(300,630)]:
    if l[y,x]: keep|=l==l[y,x]
gc=np.full((h,w),cv2.GC_PR_BGD,np.uint8)
gc[~keep]=cv2.GC_PR_FGD
k=np.ones((5,5),np.uint8)
gc[cv2.erode(keep.astype(np.uint8),k,iterations=2)>0]=cv2.GC_BGD
fg=(~keep).astype(np.uint8)
cv2.imwrite('m0.png',fg*255)
gc[cv2.erode(fg,k,iterations=2)>0]=cv2.GC_FGD
cv2.grabCut(v1,gc,None,np.zeros((1,65)),np.zeros((1,65)),3,cv2.GC_INIT_WITH_MASK)
m=((gc==1)|(gc==3)).astype(np.uint8)
n,l,s,_=cv2.connectedComponentsWithStats(m);m=np.isin(l,[i for i in range(1,n) if s[i,4]>20000]).astype(np.uint8)
inv=1-m;n,l,s,_=cv2.connectedComponentsWithStats(inv,connectivity=4)
for i in range(1,n):
    if s[i,4]<30000:m[l==i]=1
cv2.imwrite('m.png',m*255)
o=v1.copy();o[m==0]=(255,0,255);cv2.imwrite('chk.jpg',o)
