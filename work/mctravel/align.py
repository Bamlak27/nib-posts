import cv2,numpy as np
card=cv2.imread('../../source/mc_card_src.png')
cut=cv2.imread('woman_cut.png',cv2.IMREAD_UNCHANGED)
sc=cut[...,:3].copy()
X0,Y0,X1,Y1=340,300,700,520
crop=sc[Y0:Y1,X0:X1]
sift=cv2.SIFT_create(10000)
c2=cv2.resize(card,(500,int(500*card.shape[0]/card.shape[1])))
g1=cv2.cvtColor(c2,cv2.COLOR_BGR2GRAY);g2=cv2.cvtColor(cv2.resize(crop,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC),cv2.COLOR_BGR2GRAY)
k1,d1=sift.detectAndCompute(g1,None);k2,d2=sift.detectAndCompute(g2,None)
ms=cv2.BFMatcher().knnMatch(d1,d2,k=2)
good=[m for m,n in ms if m.distance<0.72*n.distance]
p1=np.float32([k1[m.queryIdx].pt for m in good]);p2=np.float32([k2[m.trainIdx].pt for m in good])/2
H,inl=cv2.findHomography(p1,p2,cv2.RANSAC,2.0)
print(card.shape,len(good),inl.sum())
s=c2.shape[1]/card.shape[1]
Hf=np.array([[1,0,X0],[0,1,Y0],[0,0,1]])@H@np.diag([s,s,1])
h,w=card.shape[:2]
c=cv2.perspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]])[None],Hf)[0];print(c)
np.save('H.npy',Hf)
v=sc.copy();cv2.polylines(v,[c.astype(np.int32)],True,(0,0,255),1);cv2.imwrite('/tmp/al2.png',cv2.resize(v[320:520,380:680],None,fx=2,fy=2))
