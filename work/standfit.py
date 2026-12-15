import cv2,numpy as np,sys
# usage: standfit.py scene.png X0 Y0 X1 Y1 out_prefix
sc_path,X0,Y0,X1,Y1,out=sys.argv[1],*map(int,sys.argv[2:6]),sys.argv[6]
st=cv2.imread('/home/claude/repo/work/qrshop/NIB_QR_Scan.png')
ins=st[266:1300,138:882]
sc=cv2.imread(sc_path,cv2.IMREAD_UNCHANGED)
bgr=sc[...,:3].copy()
crop=bgr[Y0:Y1,X0:X1]
sift=cv2.SIFT_create(8000)
g1=cv2.cvtColor(ins,cv2.COLOR_BGR2GRAY);g2=cv2.cvtColor(crop,cv2.COLOR_BGR2GRAY)
m1=np.full(g1.shape,255,np.uint8);m1[175:600,175:575]=0
k1,d1=sift.detectAndCompute(g1,m1);k2,d2=sift.detectAndCompute(g2,None)
ms=cv2.BFMatcher().knnMatch(d1,d2,k=2)
good=[m for m,n in ms if m.distance<0.7*n.distance]
p1=np.float32([k1[m.queryIdx].pt for m in good]);p2=np.float32([k2[m.trainIdx].pt for m in good])
H,inl=cv2.findHomography(p1,p2,cv2.RANSAC,3.0)
print('matches',len(good),'inliers',int(inl.sum()))
T=np.array([[1,0,X0],[0,1,Y0],[0,0,1]],float);H=T@H
h,w=ins.shape[:2]
c=cv2.perspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]])[None],H)[0];print(c.round(1))
np.save(out+'_H.npy',H)
v=bgr.copy();cv2.polylines(v,[c.astype(np.int32)],True,(0,0,255),2)
x0,y0=max(0,int(c[:,0].min())-60),max(0,int(c[:,1].min())-60)
cv2.imwrite(out+'_al.jpg',v[y0:int(c[:,1].max())+60,x0:int(c[:,0].max())+60])
