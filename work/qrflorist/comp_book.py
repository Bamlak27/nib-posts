import cv2,numpy as np
S=1654/1254;W=1654
ins=cv2.imread('../qrshop/NIB_QR_Scan.png')[266:1300,138:882]
sc=cv2.imread('scene_book.png')
x0,x1,y0,y1=120,640,782,894
t=np.linspace(0,1,y1-y0)[:,None,None]
fix=ins.copy()
fix[y0:y1,x0:x1]=(ins[y0-3,x0:x1][None].astype(np.float32)*(1-t)+ins[y1+2,x0:x1][None].astype(np.float32)*t).astype(np.uint8)
lg=cv2.imread('../../source/logo3.png',-1);lw=495;lg=cv2.resize(lg,(lw,int(lw*lg.shape[0]/lg.shape[1])),interpolation=cv2.INTER_AREA)
lh=lg.shape[0];ly=(y0+y1-lh)//2;lx=(x0+x1-lw)//2;al=lg[...,3:4]/255.
fix[ly:ly+lh,lx:lx+lw]=(fix[ly:ly+lh,lx:lx+lw]*(1-al)+lg[...,:3]*al).astype(np.uint8)
X0,Y0=250,560
crop=sc[Y0:940,X0:600]
sift=cv2.SIFT_create(10000)
g1=cv2.cvtColor(ins,cv2.COLOR_BGR2GRAY);g2=cv2.cvtColor(cv2.resize(crop,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC),cv2.COLOR_BGR2GRAY)
m1=np.full(g1.shape,255,np.uint8);m1[175:600,175:575]=0
k1,d1=sift.detectAndCompute(g1,m1);k2,d2=sift.detectAndCompute(g2,None)
good=[m for m,n in cv2.BFMatcher().knnMatch(d1,d2,k=2) if m.distance<0.75*n.distance]
p1=np.float32([k1[m.queryIdx].pt for m in good]);p2=np.float32([k2[m.trainIdx].pt for m in good])/2
H,inl=cv2.findHomography(p1,p2,cv2.RANSAC,2.5)
H=np.array([[1,0,X0],[0,1,Y0],[0,0,1]],float)@H
h,w=ins.shape[:2]
quad=cv2.perspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]])[None],H)[0]
print(len(good),int(inl.sum()),quad.round(1).tolist())
np.save('H_book.npy',H)
big=cv2.resize(sc,(W,W),interpolation=cv2.INTER_LANCZOS4)
K=3;PS=0.78;fixs=cv2.resize(fix,None,fx=PS,fy=PS,interpolation=cv2.INTER_AREA);Hs=H@np.diag([1/PS,1/PS,1.0]);M=np.diag([K*S,K*S,1.0])@Hs
wp=cv2.resize(cv2.warpPerspective(fixs,M,(W*K,W*K),flags=cv2.INTER_LANCZOS4),(W,W),interpolation=cv2.INTER_AREA).astype(np.float32)
wp=np.clip(cv2.addWeighted(wp,1.5,cv2.GaussianBlur(wp,(0,0),1.0),-0.5,0),0,255)
wm=cv2.resize(cv2.warpPerspective(np.full(fixs.shape[:2],255,np.uint8),M,(W*K,W*K)),(W,W),interpolation=cv2.INTER_AREA).astype(np.float32)/255
wm=cv2.erode(wm,np.ones((3,3),np.uint8),iterations=3)
hs=cv2.cvtColor(big,cv2.COLOR_BGR2HSV);hw=cv2.cvtColor(np.clip(wp,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV)
sel=(wm>0.99)&(hs[...,1]<30)&(hs[...,2]>190)&(hw[...,1]<25)&(hw[...,2]>200)
print('sel',sel.sum())
if sel.sum()>200: wp*=np.clip(np.median(big[sel],0)/np.median(wp[sel],0),0.85,1.08)
# fingers in front: skin pixels in the scene inside the stand quad, connected to skin outside the quad
skin=((hs[...,1]>55)&((hs[...,0]<20)|(hs[...,0]>172))&(hs[...,2]>70)).astype(np.uint8)
inside=(cv2.GaussianBlur(wm,(0,0),0.5)>0.02).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(skin)
keep=np.zeros_like(skin)
for i in range(1,n):
    c=(lab==i)
    if st[i,4]>800 and (c&(inside==0)).sum()>800 and (c&(inside>0)).sum()>30: keep[c]=1
keep=keep*inside
keep[:1085]=0
keep=cv2.morphologyEx(keep,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))
keep=cv2.morphologyEx(keep,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
print('finger px',int(keep.sum()))
cv2.imwrite('keep_book.png',keep*255)
f=cv2.GaussianBlur(keep.astype(np.float32),(0,0),0.9)
a=(cv2.GaussianBlur(wm,(0,0),0.8)*(1-f))[...,None]
o=np.clip(big*(1-a)+wp*a,0,255).astype(np.uint8)
cv2.imwrite('../../source/photo_qr_book.png',o)
cv2.imwrite('/home/claude/w/stand_crop.jpg',cv2.resize(o[int(560*S):int(930*S),int(250*S):int(600*S)],None,fx=1.6,fy=1.6))
