import cv2,numpy as np
sc=cv2.imread('scene.png');ins=cv2.imread('insert.png')
x0,y0,x1,y1=940,565,1180,925
roi=sc[y0:y1,x0:x1];s=cv2.SIFT_create(8000)
small=cv2.resize(ins,(372,517),interpolation=cv2.INTER_AREA)
k1,d1=s.detectAndCompute(cv2.cvtColor(small,cv2.COLOR_BGR2GRAY),None)
big=cv2.resize(roi,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
k2,d2=s.detectAndCompute(cv2.cvtColor(big,cv2.COLOR_BGR2GRAY),None)
m=cv2.BFMatcher().knnMatch(d1,d2,k=2);g=[p for p,q in m if p.distance<0.75*q.distance]
p1=np.float32([k1[p.queryIdx].pt for p in g])*2;p2=np.float32([k2[p.trainIdx].pt for p in g])/2+np.float32([x0,y0])
H,mask=cv2.findHomography(p1,p2,cv2.RANSAC,1.5);print(len(g),mask.sum())
q=cv2.perspectiveTransform(np.float32([[[0,0],[744,0],[744,1034],[0,1034]]]),H)[0];print(q);np.save('H.npy',H)
S=3;v=cv2.resize(roi,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC);v2=v.copy()
cv2.polylines(v2,[np.int32((q-[x0,y0])*S)],True,(0,255,0),1)
i=cv2.resize(ins,(int(744*v.shape[0]/1034),v.shape[0]));cv2.imwrite('/tmp/st.png',np.hstack([v,v2,i]))
