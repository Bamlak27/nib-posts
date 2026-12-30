# exact NIBtera homepage on the phone; crop a little closer on the man; 2508px output
import cv2,numpy as np
im0=cv2.imread('scene_raw.png')[:1253,:1253]
Z=1.10;C=int(1254/Z);X0,Y0=62,32           # crop window in the raw scene
S=2508;f=S/C
im=cv2.resize(im0[Y0:Y0+C,X0:X0+C],(S,S),interpolation=cv2.INTER_LANCZOS4)
b=cv2.GaussianBlur(im,(0,0),1.6);im=cv2.addWeighted(im,1.35,b,-.35,0)
# screen component
g=im.astype(int);m=((g.min(2)>205)).astype(np.uint8)
seed=(int((990-X0)*f),int((605-Y0)*f))
n,l,s,_=cv2.connectedComponentsWithStats(m,connectivity=4);M=(l==l[seed[1],seed[0]]).astype(np.uint8)
M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
x,y,w,h=cv2.boundingRect(M);print('bbox',x,y,w,h,M.sum()/(w*h))
def rob(p):
    p=np.array(p,float)
    for _ in range(8):
        c=np.polyfit(p[:,0],p[:,1],1);e=np.abs(np.polyval(c,p[:,0])-p[:,1]);p=p[e<=max(1.2,np.percentile(e,85))]
    return c
r=int(.16*w)
yy=range(y+r,y+h-r);xx=range(x+r,x+w-r)
L=rob([(j,np.nonzero(M[j])[0][0]) for j in yy]);R=rob([(j,np.nonzero(M[j])[0][-1]+1) for j in range(y+r,y+int(h*.42))]+[(j,np.nonzero(M[j])[0][-1]+1) for j in range(y+int(h*.8),y+h-r)])
T=rob([(i,np.nonzero(M[:,i])[0][0]) for i in xx]);B=rob([(i,np.nonzero(M[:,i])[0][-1]+1) for i in xx])
def X(p,q):
    v=(q[0]*p[1]+q[1])/(1-q[0]*p[0]);return [p[0]*v+p[1],v]
q=np.float32([X(L,T),X(R,T),X(R,B),X(L,B)]);print(q)
wq=(np.linalg.norm(q[1]-q[0])+np.linalg.norm(q[2]-q[3]))/2;hq=(np.linalg.norm(q[3]-q[0])+np.linalg.norm(q[2]-q[1]))/2
ui=cv2.imread('../gena/homepage.png');W=ui.shape[1];ui=ui[:2424].copy();nav=np.median(ui[2405:2424].reshape(-1,3),0);fd=np.linspace(0,1,34)[:,None,None];ui[-34:]=(ui[-34:]*(1-fd)+nav*fd).astype(np.uint8);ui=cv2.copyMakeBorder(ui,0,max(0,round(W*hq/wq)-2424),0,0,cv2.BORDER_CONSTANT,value=nav.tolist());print('aspect',hq/wq,ui.shape)
K=3;e=1.0;c=q.mean(0);qq=q+np.sign(q-c)*e
ui=cv2.resize(ui,(round(wq*K),round(hq*K)),interpolation=cv2.INTER_AREA);H,Wd=ui.shape[:2]
x0,y0,x1,y1=x-20,y-20,x+w+20,y+h+20;sz=((x1-x0)*K,(y1-y0)*K);o=(x1-x0,y1-y0)
A=cv2.getPerspectiveTransform(np.float32([[0,0],[Wd,0],[Wd,H],[0,H]]),(qq-[x0,y0]).astype(np.float32)*K)
w1=cv2.resize(cv2.warpPerspective(ui,A,sz,flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),o,interpolation=cv2.INTER_AREA)
hsv=cv2.cvtColor(w1,cv2.COLOR_BGR2HSV).astype(np.float32);hsv[...,1]*=1.12;w1=cv2.cvtColor(hsv.clip(0,255).astype(np.uint8),cv2.COLOR_HSV2BGR).astype(np.float32)
# smooth rounded-rect alpha in screen space, minus the fingertips in front of the screen
rad=int(Wd*.115);mk=np.zeros((H,Wd),np.uint8);cv2.rectangle(mk,(rad,0),(Wd-rad,H),255,-1);cv2.rectangle(mk,(0,rad),(Wd,H-rad),255,-1)
for cx,cy in((rad,rad),(Wd-rad-1,rad),(rad,H-rad-1),(Wd-rad-1,H-rad-1)):cv2.circle(mk,(cx,cy),rad,255,-1,cv2.LINE_AA)
a=cv2.resize(cv2.warpPerspective(mk,A,sz,flags=cv2.INTER_LINEAR),o,interpolation=cv2.INTER_AREA).astype(np.float32)/255
R=im[y0:y1,x0:x1].astype(int);skin=((R[...,2]-R[...,1]>=14)&(R[...,2]>120)&(R[...,2]>R[...,0]+22)&(R[...,1]-R[...,0]<1.3*(R[...,2]-R[...,1])+6)).astype(np.uint8)
yy0=np.arange(y1-y0)[:,None]+y0;xx0=np.arange(x1-x0)[None]+x0
skin&=((xx0>x+w*.88)&(yy0>y+h*.42)&(yy0<y+h*.82)).astype(np.uint8)   # only where the fingers wrap over the right edge
skin=cv2.morphologyEx(skin,cv2.MORPH_OPEN,np.ones((3,3),np.uint8));skin=cv2.morphologyEx(skin,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
n,l,st,_=cv2.connectedComponentsWithStats(skin);keep=np.isin(l,[k for k in range(1,n) if st[k,4]>250]).astype(np.float32)
a=(a*(1-cv2.GaussianBlur(keep,(0,0),.9)))[...,None]
R0=im[y0:y1,x0:x1].astype(np.float32);im[y0:y1,x0:x1]=(w1*a+R0*(1-a)).clip(0,255).astype(np.uint8)
cv2.imwrite('../../source/photo_genasheep.png',im)
cv2.imwrite('/tmp/ph.png',cv2.resize(im[y0-60:y1+60,x0-60:x1+140],None,fx=1.6,fy=1.6,interpolation=cv2.INTER_CUBIC))
