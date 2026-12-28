import cv2,numpy as np
s=cv2.imread('scene.png').astype(np.float32);N=1654
u=cv2.imread('../../source/remit_received_ui.png')
br=np.full((80,600,3),u[10,10],np.uint8);bt=np.full((140,600,3),u[1070,300],np.uint8)
u=np.vstack([br,u,bt]);h,w=u.shape[:2]
q=np.float32([[218,149],[562,180],[474,930],[153,890]])/6+np.float32([1140,1170])
K=8;x0,y0,W,H=1150,1180,110,160
u=cv2.resize(u,None,fx=1.2,fy=1.2,interpolation=cv2.INTER_AREA);h,w=u.shape[:2]
P=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),(q-[x0,y0]).astype(np.float32)*K)
uw=cv2.resize(cv2.warpPerspective(u,P,(W*K,H*K),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)
r=s[y0:y0+H,x0:x0+W];mn=r.min(2)
c=np.clip((mn-60)/(238-60),0,1)
n,l,st,_=cv2.connectedComponentsWithStats((mn>215).astype(np.uint8));i=1+st[1:,4].argmax()
near=cv2.dilate((l==i).astype(np.uint8),np.ones((5,5)))
poly=np.zeros((H,W),np.uint8);cv2.fillPoly(poly,[(q-[x0,y0]).round().astype(np.int32)],1);poly=cv2.dilate(poly,np.ones((3,3)))
a=(c*near*poly)[...,None]
# replace white by UI: pixel = under*(1-a)+white*a -> under + ui*a
under=np.clip(r-a*250,0,255)
s[y0:y0+H,x0:x0+W]=np.clip(under*(1-0)+uw*a*.985,0,255)
o=s.astype(np.uint8);cv2.imwrite('../../source/photo_remit_windows.png',o)
cv2.imwrite('z4.png',cv2.resize(o[1165:1350,1135:1275],None,fx=6,fy=6,interpolation=3))
