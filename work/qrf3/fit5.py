import cv2,numpy as np
ins=cv2.imread('insert.png');sc=cv2.imread('scene5.png')
x0,y0,x1,y1=400,680,760,1180
roi=sc[y0:y1,x0:x1]
s=cv2.SIFT_create(8000)
small=cv2.resize(ins,(372,517),interpolation=cv2.INTER_AREA)
k1,d1=s.detectAndCompute(cv2.cvtColor(small,cv2.COLOR_BGR2GRAY),None)
big=cv2.resize(roi,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
k2,d2=s.detectAndCompute(cv2.cvtColor(big,cv2.COLOR_BGR2GRAY),None)
m=cv2.BFMatcher().knnMatch(d1,d2,k=2)
g=[a for a,b in m if a.distance<0.75*b.distance];print(len(g))
p1=np.float32([k1[a.queryIdx].pt for a in g])*(744/372)
p2=np.float32([k2[a.trainIdx].pt for a in g])/2+np.float32([x0,y0])
H,mask=cv2.findHomography(p1,p2,cv2.RANSAC,2.0);print(mask.sum())
c=cv2.perspectiveTransform(np.float32([[[0,0],[744,0],[744,1034],[0,1034]]]),H)[0];print(c)
np.save('H5.npy',H)
h,w=ins.shape[:2]
wp=cv2.warpPerspective(ins,H,(1254,1254));mm=cv2.warpPerspective(np.full((h,w),255,np.uint8),H,(1254,1254))
o=sc.copy();o[mm>0]=(0.5*o[mm>0]+0.5*wp[mm>0]).astype(np.uint8)
cv2.imwrite('/tmp/ov.png',cv2.resize(o[y0:y1,x0:x1],(700,900)))
