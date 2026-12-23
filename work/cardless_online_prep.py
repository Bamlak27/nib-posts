import cv2,numpy as np
S='/home/claude/nib-posts/source/'
# cardless scene: shift right 60, up 60 on the 1254 grid
a=cv2.resize(cv2.imread('/home/claude/w/cl/scene.png'),(1654,1654),interpolation=cv2.INTER_LANCZOS4)
p=cv2.copyMakeBorder(a,0,79,79,0,cv2.BORDER_REFLECT)
cv2.imwrite(S+'photo_cardless_man.png',p[79:1733,0:1654])
# online scene: real NIBtera home screen onto the green phone
b=cv2.resize(cv2.imread('/home/claude/w/cl/woman.png'),(1654,1654),interpolation=cv2.INTER_LANCZOS4)
h=cv2.cvtColor(b,cv2.COLOR_BGR2HSV)
g=((h[:,:,0]>40)&(h[:,:,0]<85)&(h[:,:,1]>150)&(h[:,:,2]>100)).astype(np.uint8)*255
n,l,st,_=cv2.connectedComponentsWithStats(g);k=1+np.argmax(st[1:,4]);g=((l==k)*255).astype(np.uint8)
c=max(cv2.findContours(g,0,1)[0],key=cv2.contourArea)
pts=c[:,0,:].astype(np.float32)
(cx,cy),(w,hh),ang=cv2.minAreaRect(c)
# corner quad from edge-line fits
box=cv2.boxPoints(((cx,cy),(w,hh),ang))
s=box.sum(1);d=box[:,0]-box[:,1]
q=np.float32([box[s.argmin()],box[d.argmax()],box[s.argmax()],box[d.argmin()]])
def fit(i,j):
    A,B=q[i],q[j];v=(B-A)/np.linalg.norm(B-A);nrm=np.array([-v[1],v[0]])
    t=(pts-A)@v/np.linalg.norm(B-A);dist=(pts-A)@nrm
    m=(t>.18)&(t<.82)&(abs(dist)<18)
    vx,vy,x0,y0=cv2.fitLine(pts[m],cv2.DIST_L2,0,.01,.01).ravel();return np.array([x0,y0]),np.array([vx,vy])
def X(a,b):
    p1,d1=a;p2,d2=b;t=np.linalg.solve(np.array([d1,-d2]).T,p2-p1)[0];return p1+t*d1
T,R,Bm,Lf=fit(0,1),fit(1,2),fit(2,3),fit(3,0)
q=np.float32([X(Lf,T),X(T,R),X(R,Bm),X(Bm,Lf)])
ui=cv2.imread('/home/claude/w/cl/home.png');H,W=ui.shape[:2];ui=ui[:H-60]
H,W=ui.shape[:2]
# match the screen aspect by trimming the bottom of the screenshot
qa=(np.linalg.norm(q[1]-q[0])+np.linalg.norm(q[2]-q[3]))/(np.linalg.norm(q[3]-q[0])+np.linalg.norm(q[2]-q[1]))
print(q.tolist(),qa,W/H)
if W/H<qa: ui=ui[:int(W/qa)];H=ui.shape[0]
K=3
M=cv2.getPerspectiveTransform(np.float32([[0,0],[W,0],[W,H],[0,H]]),q*K)
big=cv2.warpPerspective(ui,M,(1654*K,1654*K),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
u=cv2.resize(big,(1654,1654),interpolation=cv2.INTER_AREA)
al=cv2.GaussianBlur(cv2.dilate(g,np.ones((5,5),np.uint8)),(3,3),0).astype(np.float32)[...,None]/255
out=(b*(1-al)+u*al).astype(np.uint8)
# remove green spill around the screen
ring=cv2.dilate(g,np.ones((15,15),np.uint8))>0
o=out.astype(int);spill=ring&(al[...,0]<.5)&(o[:,:,1]>np.maximum(o[:,:,0],o[:,:,2])+12)
out[...,1][spill]=np.maximum(o[...,0],o[...,2])[spill]
# shift up 100
p=cv2.copyMakeBorder(out,0,132,61,0,cv2.BORDER_REFLECT)
cv2.imwrite(S+'photo_online_top.png',p[132:1786,0:1654])
