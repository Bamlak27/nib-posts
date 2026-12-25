import cv2, numpy as np
S=1654;K=S/1024
im=cv2.imread('scene_raw.png')
big=cv2.resize(im,(S,S),interpolation=cv2.INTER_LANCZOS4)
# light unsharp to counter upscale softness
bl=cv2.GaussianBlur(big,(0,0),1.6);big=cv2.addWeighted(big,1.35,bl,-0.35,0)
# graduated extra background blur away from subject
fg=cv2.imread('fg1024.png',0);fg=cv2.resize(fg,(S,S))>127
d=cv2.distanceTransform((~fg).astype(np.uint8),cv2.DIST_L2,5)
a=np.clip((d-45)/110,0,1)[...,None]
small=cv2.resize(big,(S//3,S//3),interpolation=cv2.INTER_AREA);sb=cv2.GaussianBlur(small,(0,0),5.5);sb=cv2.resize(sb,(S,S),interpolation=cv2.INTER_CUBIC)
big=(big*(1-a)+sb*a).astype(np.uint8)
cv2.imwrite('bg_blurred_check.png',big)
# UI overlay
quad=np.load('quad1024.npy')*K
ui=cv2.imread('ui_home.png');ui=ui[:2426]
uh,uw=ui.shape[:2]
src=np.float32([[0,0],[uw,0],[uw,uh],[0,uh]])
Kx=3
M=cv2.getPerspectiveTransform(src,np.float32(quad*Kx))
warp=cv2.warpPerspective(ui,M,(S*Kx,S*Kx),flags=cv2.INTER_AREA if False else cv2.INTER_LINEAR)
warp=cv2.resize(warp,(S,S),interpolation=cv2.INTER_AREA)
rm=np.zeros((uh,uw),np.uint8);r=int(uw*0.135)
cv2.rectangle(rm,(r,0),(uw-r,uh),255,-1);cv2.rectangle(rm,(0,r),(uw,uh-r),255,-1)
for cx,cy in[(r,r),(uw-r,r),(r,uh-r),(uw-r,uh-r)]:cv2.circle(rm,(cx,cy),r,255,-1,cv2.LINE_AA)
wm=cv2.warpPerspective(rm,M,(S*Kx,S*Kx));wm=cv2.resize(wm,(S,S),interpolation=cv2.INTER_AREA).astype(np.float32)/255
# green mask at full res to ensure coverage
hsv=cv2.cvtColor(big,cv2.COLOR_BGR2HSV)
g=((hsv[...,0]>38)&(hsv[...,0]<88)&(hsv[...,1]>90)&(hsv[...,2]>60)).astype(np.float32)
alpha=np.maximum(wm,cv2.GaussianBlur(g,(0,0),0.8))
alpha=np.clip(alpha,0,1)
# tone UI: saturation, brightness, slight blur, warm to match golden light
u=cv2.cvtColor(warp,cv2.COLOR_BGR2HSV).astype(np.float32);u[...,1]*=1.12;u[...,2]=np.clip(u[...,2]*1.0,0,255)
warp=cv2.cvtColor(u.astype(np.uint8),cv2.COLOR_HSV2BGR);warp=cv2.GaussianBlur(warp,(0,0),0.7)
warm=np.array([0.97,1.0,1.03]);warp=np.clip(warp*warm,0,255)
out=big*(1-alpha[...,None])+warp*alpha[...,None]
# island back on top
isl=cv2.imread('island_mask.png',0);isl=cv2.resize(isl,(S,S),interpolation=cv2.INTER_LINEAR).astype(np.float32)/255
isl=cv2.GaussianBlur(cv2.dilate(isl,np.ones((3,3))),(0,0),0.8)
islc=np.array([18,18,20],np.float32)
out=out*(1-isl[...,None])+islc*isl[...,None]
# remove green spill on bezel ring
o=out.astype(np.uint8);hsv=cv2.cvtColor(o,cv2.COLOR_BGR2HSV)
spill=((hsv[...,0]>38)&(hsv[...,0]<88)&(hsv[...,1]>60))
print('residual green px',spill.sum())
o2=o.copy();b,gg,rr=cv2.split(o2.astype(np.int32));gg=np.where(spill,np.minimum(gg,(b+rr)//2),gg);o2=cv2.merge([b,gg,rr]).astype(np.uint8)
cv2.imwrite('scene_comp.png',o2)
x0,y0=(quad.min(0)-30).astype(int);x1,y1=(quad.max(0)+30).astype(int)
cv2.imwrite('/tmp/phone_crop.png',o2[y0:y1,x0:x1])
cv2.imwrite('/tmp/comp_small.png',cv2.resize(o2,(800,800),interpolation=cv2.INTER_AREA))
