import cv2, numpy as np, sys
UI='/tmp/claude-tool-results/a6970e9a-fccb-5abd-802f-f860b9896d3f/project-files/project-file-652c7702-e66c-4df3-88ab-bda7694cad0c-NIBtera_Homepage_Interface.PNG'
scene=cv2.imread('/home/claude/work/scene_sofa.png')
H,W=scene.shape[:2]
# ---- find screen quad on original scene
white=((scene.min(axis=2)>236)).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(white)
i=1+np.argmax(st[1:,4]);m=(lab==i).astype(np.uint8)
cnts,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
c=max(cnts,key=cv2.contourArea);hm=np.zeros_like(m);cv2.fillPoly(hm,[cv2.convexHull(c)],1);cc,_=cv2.findContours(hm,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);hull=max(cc,key=cv2.contourArea)[:,0,:].astype(np.float32)
rect=cv2.minAreaRect(hull);box=cv2.boxPoints(rect)
# order TL,TR,BR,BL by angle around center; phone is long diagonal, so orient: long side = height
ctr=box.mean(0)
def ordr(b):
    s=b.sum(1);d=b[:,0]-b[:,1]
    return b
sides=[(box[k],box[(k+1)%4]) for k in range(4)]
lines=[]
def segdist(P,p,q):
    v=q-p;L2=(v@v);t=np.clip(((P-p)@v)/L2,0,1);return np.linalg.norm(P-(p+t[:,None]*v),axis=1),t
D=np.stack([segdist(hull,*sd)[0] for sd in sides],1);asg=D.argmin(1)
for k,(p,q) in enumerate(sides):
    t=segdist(hull,p,q)[1]
    sel=(asg==k)&(t>.2)&(t<.8)
    pts=hull[sel];print(k,len(pts))
    vx,vy,x0,y0=cv2.fitLine(pts,cv2.DIST_L2,0,.01,.01).flatten()
    lines.append((np.array([x0,y0]),np.array([vx,vy])))
def inter(l1,l2):
    p,r=l1;q,s=l2;A=np.array([r,-s]).T;t=np.linalg.solve(A,q-p);return p+t[0]*r
quad=np.array([inter(lines[k],lines[(k+1)%4]) for k in range(4)])
np.save('/home/claude/work/quad_raw.npy',quad)
print(quad)
dbg=scene.copy()
for k in range(4):cv2.line(dbg,tuple(quad[k].astype(int)),tuple(quad[(k+1)%4].astype(int)),(0,0,255),2);cv2.putText(dbg,str(k),tuple(quad[k].astype(int)),0,1,(0,255,0),2)
cv2.imwrite('/home/claude/work/quad_dbg.png',dbg)

# ---- overlay UI
ui=cv2.imread(UI)
# crop bottom white strip
col=ui[:,5:60].mean(axis=(1,2))
rows=np.where(col<235)[0];ybot=rows.max()+1
print('ui rows',ui.shape,ybot)
ui=ui[:ybot]
uh,uw=ui.shape[:2]
ctr=quad.mean(0)
q=quad+(ctr-quad)*0.0
# inset 1.5px toward centre
def inset(q,px):
    out=[]
    for p in q:
        d=ctr-p;out.append(p+d/np.linalg.norm(d)*px)
    return np.array(out,dtype=np.float32)
q=inset(quad,1.5)
K=3
src=np.float32([[0,0],[uw,0],[uw,uh],[0,uh]])
M=cv2.getPerspectiveTransform(src,q*K)
# saturation/brightness
hsv=cv2.cvtColor(ui,cv2.COLOR_BGR2HSV).astype(np.float32);hsv[...,1]=np.clip(hsv[...,1]*1.12,0,255);hsv[...,2]=np.clip(hsv[...,2]*1.0,0,255)
ui2=cv2.cvtColor(hsv.astype(np.uint8),cv2.COLOR_HSV2BGR)
warp=cv2.warpPerspective(ui2,M,(W*K,H*K),flags=cv2.INTER_CUBIC)
mk=np.zeros((uh,uw),np.uint8);r=int(.125*uw)
cv2.rectangle(mk,(r,0),(uw-r,uh),255,-1);cv2.rectangle(mk,(0,r),(uw,uh-r),255,-1)
for cx,cy in [(r,r),(uw-r,r),(r,uh-r),(uw-r,uh-r)]:cv2.circle(mk,(cx,cy),r,255,-1)
mw=cv2.warpPerspective(mk,M,(W*K,H*K),flags=cv2.INTER_LINEAR)
warp=cv2.resize(warp,(W,H),interpolation=cv2.INTER_AREA);mw=cv2.resize(mw,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
warp=cv2.GaussianBlur(warp,(0,0),0.6)
# island restore: dark blob inside hull
dark=((scene.max(axis=2)<70)&(hm>0)).astype(np.uint8)
n2,l2,s2,_=cv2.connectedComponentsWithStats(dark)
isl=np.zeros_like(dark)
for j in range(1,n2):
    if 300<s2[j,4]<3000:isl[l2==j]=1
isl=cv2.dilate(isl,np.ones((3,3),np.uint8))
alpha=mw*(1-cv2.GaussianBlur(isl.astype(np.float32),(0,0),0.8))
out=(scene*(1-alpha[...,None])+warp*alpha[...,None]).astype(np.uint8)
cv2.imwrite('/home/claude/work/scene_sofa_ui.png',out)
print('island px',isl.sum())
