import cv2,numpy as np
from pymatting import estimate_alpha_cf,estimate_foreground_ml
S='/home/claude/nib-posts/source/'
src=cv2.resize(cv2.imread('woman.png'),(1654,1654),interpolation=cv2.INTER_LANCZOS4)
# ---- green screen
h=cv2.cvtColor(src,cv2.COLOR_BGR2HSV)
g=((h[:,:,0]>40)&(h[:,:,0]<85)&(h[:,:,1]>150)&(h[:,:,2]>100)).astype(np.uint8)*255
n,l,st,_=cv2.connectedComponentsWithStats(g);g=((l==1+np.argmax(st[1:,4]))*255).astype(np.uint8)
c=max(cv2.findContours(g,0,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea);pts=c[:,0,:].astype(np.float32)
box=cv2.boxPoints(cv2.minAreaRect(c));s=box.sum(1);d=box[:,0]-box[:,1]
q=np.float32([box[s.argmin()],box[d.argmax()],box[s.argmax()],box[d.argmin()]])
def fit(i,j):
    A,B=q[i],q[j];v=(B-A)/np.linalg.norm(B-A);nrm=np.array([-v[1],v[0]])
    t=(pts-A)@v/np.linalg.norm(B-A);m=(t>.18)&(t<.82)&(abs((pts-A)@nrm)<18)
    vx,vy,x0,y0=cv2.fitLine(pts[m],cv2.DIST_L2,0,.01,.01).ravel();return np.array([x0,y0]),np.array([vx,vy])
def X(a,b):
    t=np.linalg.solve(np.array([a[1],-b[1]]).T,b[0]-a[0])[0];return a[0]+t*a[1]
T,R,B,L=[fit(*p) for p in ((0,1),(1,2),(2,3),(3,0))]
q=np.float32([X(L,T),X(T,R),X(R,B),X(B,L)]);cen=q.mean(0)
q=np.float32([p+(p-cen)/np.linalg.norm(p-cen)*2.0 for p in q])
# remove green spill on the source before matting
o=src.astype(int);ring=cv2.dilate(g,np.ones((17,17),np.uint8))>0
sp=ring&(o[:,:,1]>np.maximum(o[:,:,0],o[:,:,2])+8)
src=src.copy();src[...,1][sp]=np.maximum(o[...,0],o[...,2])[sp]
# ---- matting from the isnet mask
m=cv2.imread('cut.png',cv2.IMREAD_UNCHANGED)[...,3]
# cut.png is in final-canvas coordinates; move it back to source coordinates
mm=np.zeros_like(m);mm[132:,0:1654-61]=m[:1654-132,61:]
hard=(mm>128).astype(np.uint8)
k=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
tri=np.full(hard.shape,0.5)
tri[cv2.erode(hard,k(6))>0]=1;tri[cv2.dilate(hard,k(9))==0]=0
# leftover background beside the right trouser leg
z=[(568,60),(522,195),(482,258),(447,330),(412,430),(392,515),(364,615),(346,685),(338,722),(350,800),(354,850),(346,915),(318,975),(318,1079),(660,1079),(690,420),(652,338),(604,318),(572,270),(578,200),(600,80)]
gap=np.zeros(hard.shape,np.uint8);cv2.fillPoly(gap,[np.int32([[860+x/3-61,840+y/3+132] for x,y in z])],1)
tri[cv2.erode(gap,k(3))>0]=0
tri[(cv2.dilate(gap,k(4))>0)&(tri!=0)]=0.5
ys,xs=np.nonzero(tri>0);y0,y1,x0,x1=ys.min()-10,ys.max()+10,xs.min()-10,xs.max()+10
I=cv2.cvtColor(src[y0:y1,x0:x1],cv2.COLOR_BGR2RGB)/255.0
al=estimate_alpha_cf(I,tri[y0:y1,x0:x1])
al=np.clip((al-.06)/.9,0,1)
F=estimate_foreground_ml(I,al)
A=np.zeros(hard.shape,np.float32);A[y0:y1,x0:x1]=al
rgb=src.copy();rgb[y0:y1,x0:x1]=cv2.cvtColor((np.clip(F,0,1)*255).astype(np.uint8),cv2.COLOR_RGB2BGR)
# ---- the real app screen, laid on last
K=4;ui=cv2.imread('home.png');ui=ui[:-60];H,W=ui.shape[:2]
qa=(np.linalg.norm(q[1]-q[0])+np.linalg.norm(q[2]-q[3]))/(np.linalg.norm(q[3]-q[0])+np.linalg.norm(q[2]-q[1]))
if W/H<qa: ui=ui[:int(W/qa)];H=ui.shape[0]
r=int(W*.115)
rm=np.zeros((H,W),np.uint8)
cv2.rectangle(rm,(r,0),(W-r,H),255,-1);cv2.rectangle(rm,(0,r),(W,H-r),255,-1)
for cx,cy in ((r,r),(W-r,r),(r,H-r),(W-r,H-r)): cv2.circle(rm,(cx,cy),r,255,-1,cv2.LINE_AA)
# pre-shrink the screenshot so the warp does not alias
tw=int(np.linalg.norm(q[1]-q[0])*K);sc=tw/W
ui=cv2.resize(ui,(tw,int(H*sc)),interpolation=cv2.INTER_AREA);rm=cv2.resize(rm,(tw,ui.shape[0]),interpolation=cv2.INTER_AREA)
H,W=ui.shape[:2]
M=cv2.getPerspectiveTransform(np.float32([[0,0],[W,0],[W,H],[0,H]]),q*K)
def warp(img,b):
    return cv2.resize(cv2.warpPerspective(img,M,(1654*K,1654*K),flags=cv2.INTER_CUBIC,borderMode=b),(1654,1654),interpolation=cv2.INTER_AREA)
u=warp(ui,cv2.BORDER_REPLICATE);u=cv2.addWeighted(u,1.45,cv2.GaussianBlur(u,(0,0),.9),-.45,0)
um=warp(rm,cv2.BORDER_CONSTANT).astype(np.float32)/255
# any green left around the rounded corners becomes dark bezel
left=(g>0)&(um<.5);rgb[left]=(18,18,18)
rgb=(rgb*(1-um[...,None])+u*um[...,None]).astype(np.uint8)
A=np.maximum(A,um)
rgba=np.dstack([rgb,(A*255).astype(np.uint8)])
out=np.zeros_like(rgba);out[:1654-132,61:]=rgba[132:,0:1654-61]
# smooth the outline along the right trouser leg and hand
reg=out[860:1140,940:1110,3].astype(np.float32)
b=cv2.GaussianBlur(reg,(0,0),3.2)
out[860:1140,940:1110,3]=np.clip((b-132)*2.6+128,0,255).astype(np.uint8)
cv2.imwrite(S+'online_woman_cut.png',out)
