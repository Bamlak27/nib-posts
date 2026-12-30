import cv2,numpy as np
sc=cv2.imread('scene.png');ins=cv2.imread('insert.png');print(ins.shape)
x0,y0,x1,y1=970,560,1170,850
roi=sc[y0:y1,x0:x1];s=cv2.SIFT_create(8000)
small=cv2.resize(ins,(372,517),interpolation=cv2.INTER_AREA)
k1,d1=s.detectAndCompute(cv2.cvtColor(small,cv2.COLOR_BGR2GRAY),None)
big=cv2.resize(roi,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC)
k2,d2=s.detectAndCompute(cv2.cvtColor(big,cv2.COLOR_BGR2GRAY),None)
m=cv2.BFMatcher().knnMatch(d1,d2,k=2);g=[p for p,q in m if p.distance<0.78*q.distance]
p1=np.float32([k1[p.queryIdx].pt for p in g])*2;p2=np.float32([k2[p.trainIdx].pt for p in g])/3+np.float32([x0,y0])
H,mask=cv2.findHomography(p1,p2,cv2.RANSAC,2);print(len(g),mask.sum())
q=cv2.perspectiveTransform(np.float32([[[0,0],[744,0],[744,1034],[0,1034]]]),H)[0];print(q)
S=4;v=cv2.resize(roi,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC)
for i in range(0,roi.shape[1],20): cv2.putText(v,str(x0+i),(i*S,10),0,.35,(0,0,255),1);cv2.line(v,(i*S,0),(i*S,v.shape[0]),(0,0,255) if i%100==0 else (200,200,0),1)
for i in range(0,roi.shape[0],20): cv2.putText(v,str(y0+i),(0,i*S+10),0,.35,(0,0,255),1);cv2.line(v,(0,i*S),(v.shape[1],i*S),(200,200,0),1)
i=cv2.resize(ins,(int(744*v.shape[0]/1034),v.shape[0]));cv2.imwrite('/home/claude/w/st.png',np.hstack([v,i]))
