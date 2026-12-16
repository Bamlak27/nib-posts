import cv2,numpy as np
S=1654/1254;W=1654
ins=cv2.imread('../qrshop/NIB_QR_Scan.png')[266:1300,138:882]
sc=cv2.imread('scene2.png')
# the asset sticker misspells the bank name in Amharic: swap in the official logo lockup
x0,x1,y0,y1=120,640,782,894
t=np.linspace(0,1,y1-y0)[:,None,None]
fix=ins.copy()
fix[y0:y1,x0:x1]=(ins[y0-3,x0:x1][None].astype(np.float32)*(1-t)+ins[y1+2,x0:x1][None].astype(np.float32)*t).astype(np.uint8)
lg=cv2.imread('../../source/logo3.png',-1);lw=495;lg=cv2.resize(lg,(lw,int(lw*lg.shape[0]/lg.shape[1])),interpolation=cv2.INTER_AREA)
lh=lg.shape[0];ly=(y0+y1-lh)//2;lx=(x0+x1-lw)//2;al=lg[...,3:4]/255.
fix[ly:ly+lh,lx:lx+lw]=(fix[ly:ly+lh,lx:lx+lw]*(1-al)+lg[...,:3]*al).astype(np.uint8)
X0,Y0=220,540
crop=sc[Y0:940,X0:620]
sift=cv2.SIFT_create(10000)
g1=cv2.cvtColor(ins,cv2.COLOR_BGR2GRAY);g2=cv2.cvtColor(cv2.resize(crop,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC),cv2.COLOR_BGR2GRAY)
m1=np.full(g1.shape,255,np.uint8);m1[175:600,175:575]=0
k1,d1=sift.detectAndCompute(g1,m1);k2,d2=sift.detectAndCompute(g2,None)
good=[m for m,n in cv2.BFMatcher().knnMatch(d1,d2,k=2) if m.distance<0.72*n.distance]
p1=np.float32([k1[m.queryIdx].pt for m in good]);p2=np.float32([k2[m.trainIdx].pt for m in good])/2
H,inl=cv2.findHomography(p1,p2,cv2.RANSAC,2.0)
H=np.array([[1,0,X0],[0,1,Y0],[0,0,1]],float)@H
h,w=ins.shape[:2]
print(len(good),inl.sum(),cv2.perspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]])[None],H)[0])
big=cv2.resize(sc,(W,W),interpolation=cv2.INTER_LANCZOS4)
K=2;M=np.diag([K*S,K*S,1.0])@H
wp=cv2.resize(cv2.warpPerspective(fix,M,(W*K,W*K),flags=cv2.INTER_CUBIC),(W,W),interpolation=cv2.INTER_AREA).astype(np.float32)
wm=cv2.resize(cv2.warpPerspective(np.full(ins.shape[:2],255,np.uint8),M,(W*K,W*K)),(W,W),interpolation=cv2.INTER_AREA).astype(np.float32)/255
wm=cv2.erode(wm,np.ones((3,3),np.uint8),iterations=3)
hs=cv2.cvtColor(big,cv2.COLOR_BGR2HSV);hw=cv2.cvtColor(np.clip(wp,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV)
sel=(wm>0.99)&(hs[...,1]<30)&(hs[...,2]>190)&(hw[...,1]<25)&(hw[...,2]>200)
wp*=np.median(big[sel],0)/np.median(wp[sel],0)
keep=np.zeros((W,W),np.uint8)
import os
if os.path.exists('thumbs.json'):
    import json
    for p in json.load(open('thumbs.json')): cv2.fillPoly(keep,[(np.float32(p)*S).astype(np.int32)],1)
f=cv2.GaussianBlur(keep.astype(np.float32),(0,0),0.9)
a=(cv2.GaussianBlur(wm,(0,0),0.8)*(1-f))[...,None]
o=np.clip(big*(1-a)+cv2.GaussianBlur(wp,(0,0),0.3)*a,0,255).astype(np.uint8)
cv2.imwrite('../../source/photo_qr_florist.png',o)
cv2.imwrite('/tmp/q.jpg',cv2.resize(o[int(580*S):int(910*S),int(270*S):int(580*S)],None,fx=2,fy=2))
