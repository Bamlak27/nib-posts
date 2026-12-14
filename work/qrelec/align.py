import cv2,numpy as np
st=cv2.imread('../qrshop/NIB_QR_Scan.png')
ins=st[266:1300,138:882]
sc=cv2.imread('scene.png')
X0,Y0=540,460
crop=sc[Y0:1120,X0:1000]
sift=cv2.SIFT_create(8000)
g1=cv2.cvtColor(ins,cv2.COLOR_BGR2GRAY);g2=cv2.cvtColor(crop,cv2.COLOR_BGR2GRAY)
# mask out the QR code area (patterns differ) in both
m1=np.full(g1.shape,255,np.uint8);m1[175:600,175:575]=0
k1,d1=sift.detectAndCompute(g1,m1);k2,d2=sift.detectAndCompute(g2,None)
bf=cv2.BFMatcher();ms=bf.knnMatch(d1,d2,k=2)
good=[m for m,n in ms if m.distance<0.7*n.distance]
p1=np.float32([k1[m.queryIdx].pt for m in good]);p2=np.float32([k2[m.trainIdx].pt for m in good])
H,inl=cv2.findHomography(p1,p2,cv2.RANSAC,3.0)
print(len(good),inl.sum());print(H)
h,w=ins.shape[:2]
c=cv2.perspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]])[None],H)[0]
print(c+[X0,Y0])
np.save('H.npy',H)
