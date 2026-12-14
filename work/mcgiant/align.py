import cv2,numpy as np
card=cv2.imread('../../source/mc_card_src.png')
sc=cv2.imread('scene.png')
X0,Y0,X1,Y1=150,640,760,1110
crop=sc[Y0:Y1,X0:X1]
sift=cv2.SIFT_create(10000)
c2=cv2.resize(card,(800,int(800*card.shape[0]/card.shape[1])))
g1=cv2.cvtColor(c2,cv2.COLOR_BGR2GRAY);g2=cv2.cvtColor(crop,cv2.COLOR_BGR2GRAY)
k1,d1=sift.detectAndCompute(g1,None);k2,d2=sift.detectAndCompute(g2,None)
ms=cv2.BFMatcher().knnMatch(d1,d2,k=2)
good=[m for m,n in ms if m.distance<0.72*n.distance]
p1=np.float32([k1[m.queryIdx].pt for m in good]);p2=np.float32([k2[m.trainIdx].pt for m in good])
H,inl=cv2.findHomography(p1,p2,cv2.RANSAC,3.0)
print(len(good),inl.sum())
s=c2.shape[1]/card.shape[1]
Hf=np.array([[1,0,X0],[0,1,Y0],[0,0,1]])@H@np.diag([s,s,1])
h,w=card.shape[:2]
print(cv2.perspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]])[None],Hf)[0])
np.save('H.npy',Hf)
