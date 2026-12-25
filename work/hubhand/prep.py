import cv2, numpy as np
im=cv2.imread('scene_raw.png')
h,w=im.shape[:2]
hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)
g=((hsv[...,0]>40)&(hsv[...,0]<85)&(hsv[...,1]>150)&(hsv[...,2]>120)).astype(np.uint8)
n,l,st,_=cv2.connectedComponentsWithStats(g);k=1+np.argmax(st[1:,4]);g=(l==k).astype(np.uint8)
# fill island hole
cnts,_=cv2.findContours(g,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);c=cnts[0][:,0,:].astype(np.float32)
filled=np.zeros_like(g);cv2.drawContours(filled,cnts,-1,1,-1)
island=(filled==1)&(g==0)
cv2.imwrite('island_mask.png',island.astype(np.uint8)*255)
rect=cv2.minAreaRect(c);box=cv2.boxPoints(rect);print('rect',rect)
# side lines: assign contour points to nearest box edge, drop points near corners
def seg_d(p,a,b):
    ab=b-a;t=np.clip(((p-a)@ab)/(ab@ab),0,1);return np.linalg.norm(p-(a+np.outer(t,ab)),axis=1),t
lines=[]
for i in range(4):
    a,b=box[i],box[(i+1)%4];d,t=seg_d(c,a,b)
    sel=(d<6)&(t>0.18)&(t<0.82);P=c[sel]
    vx,vy,x0,y0=cv2.fitLine(P,cv2.DIST_L2,0,.01,.01).ravel();lines.append((x0,y0,vx,vy))
def inter(L1,L2):
    x1,y1,a1,b1=L1;x2,y2,a2,b2=L2;A=np.array([[a1,-a2],[b1,-b2]]);s=np.linalg.solve(A,[x2-x1,y2-y1]);return np.array([x1+a1*s[0],y1+b1*s[0]])
pts=np.array([inter(lines[i-1],lines[i]) for i in range(4)])
# order TL,TR,BR,BL
s=pts.sum(1);d=pts[:,0]-pts[:,1]
# sort by y: top two then bottom two
o=pts[np.argsort(pts[:,1])];top=o[:2][np.argsort(o[:2,0])];bot=o[2:][np.argsort(o[2:,0])]
quad=np.array([top[0],top[1],bot[1],bot[0]]);print(quad.round(1))
np.save('quad1024.npy',quad)
v=im.copy();cv2.polylines(v,[quad.astype(np.int32)],True,(0,0,255),1)
for p in quad:cv2.circle(v,tuple(p.astype(int)),3,(255,0,0),-1)
cv2.imwrite('/tmp/quad.png',v[200:780,180:620])
