import cv2,numpy as np
st=cv2.imread('../../qrshop/NIB_QR_Scan.png')
ins=st[266:1300,138:882]
sc=cv2.imread('scene.png')
X0,Y0=440,480
crop=sc[Y0:1110,X0:900]
sift=cv2.SIFT_create(8000)
g1=cv2.cvtColor(ins,cv2.COLOR_BGR2GRAY);g2=cv2.cvtColor(crop,cv2.COLOR_BGR2GRAY)
m1=np.full(g1.shape,255,np.uint8);m1[175:600,175:575]=0
k1,d1=sift.detectAndCompute(g1,m1);k2,d2=sift.detectAndCompute(g2,None)
ms=cv2.BFMatcher().knnMatch(d1,d2,k=2)
good=[m for m,n in ms if m.distance<0.7*n.distance]
p1=np.float32([k1[m.queryIdx].pt for m in good]);p2=np.float32([k2[m.trainIdx].pt for m in good])
H,inl=cv2.findHomography(p1,p2,cv2.RANSAC,3.0)
print(len(good),inl.sum())
T=np.array([[1,0,X0],[0,1,Y0],[0,0,1]],float);H=T@H
h,w=ins.shape[:2]
c=cv2.perspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]])[None],H)[0];print(c)
np.save('H.npy',H)
v=sc.copy();cv2.polylines(v,[c.astype(np.int32)],True,(0,0,255),2);cv2.imwrite('/tmp/al.jpg',v[450:1120,400:950])
cv2.imwrite('/tmp/ins.jpg',cv2.resize(ins,(372,517)))
