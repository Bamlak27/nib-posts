import cv2,numpy as np,glob
D='/tmp/claude-tool-results/5777d5c2-a6d8-5092-9ba0-d33531837972/mcp-claude-in-chrome-blob-1798440564'
f=lambda k:cv2.imread(glob.glob(D+'*'+k+'*.png')[0])
a,b,c,d=f('gnlozt'),f('ngthy8'),f('zcoytn'),f('37owny')
sc=np.vstack([np.hstack([a,b]),np.hstack([d,c])]);print(sc.shape);cv2.imwrite('scene.png',sc)
ins=cv2.imread('insert.png')
x0,y0,x1,y1=640,690,900,1060
roi=sc[y0:y1,x0:x1];s=cv2.SIFT_create(8000)
small=cv2.resize(ins,(372,517),interpolation=cv2.INTER_AREA)
k1,d1=s.detectAndCompute(cv2.cvtColor(small,cv2.COLOR_BGR2GRAY),None)
big=cv2.resize(roi,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
k2,d2=s.detectAndCompute(cv2.cvtColor(big,cv2.COLOR_BGR2GRAY),None)
m=cv2.BFMatcher().knnMatch(d1,d2,k=2);g=[p for p,q in m if p.distance<0.75*q.distance]
p1=np.float32([k1[p.queryIdx].pt for p in g])*2;p2=np.float32([k2[p.trainIdx].pt for p in g])/2+np.float32([x0,y0])
H,mask=cv2.findHomography(p1,p2,cv2.RANSAC,1.5);print(len(g),mask.sum())
print(cv2.perspectiveTransform(np.float32([[[0,0],[744,0],[744,1034],[0,1034]]]),H)[0]);np.save('H.npy',H)
# skin tone check
def tone(im,box):
    x,y,X,Y=box;p=im[y:Y,x:X].reshape(-1,3).astype(np.float32)[None];return np.median(cv2.cvtColor(p/255,cv2.COLOR_BGR2LAB)[0],0)
t=cv2.imread('f2top.png');cv2.imwrite('/tmp/fc.png',np.hstack([cv2.resize(t[100:760,320:980],(600,600)),cv2.resize(sc[230:530,220:520],(600,600))]))
