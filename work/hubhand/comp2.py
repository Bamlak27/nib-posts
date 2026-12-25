import cv2, numpy as np
S=1654;K=S/1024
im=cv2.imread('scene_raw_f.png')
quad=np.load('quad1024.npy')
h,w=im.shape[:2]
# --- subject mask (hand + phone + sleeve) ---
m=np.full((h,w),cv2.GC_BGD,np.uint8)
prob=np.array([[205,215],[450,205],[600,340],[600,700],[480,740],[400,870],[410,1023],[40,1023],[110,860],[170,700],[180,380],[205,360]],np.int32)
cv2.fillPoly(m,[prob],cv2.GC_PR_BGD)
sure=np.array([[215,420],[255,420],[290,600],[360,745],[440,745],[360,850],[365,950],[360,1023],[120,1023],[165,890],[200,780],[200,600]],np.int32)
cv2.fillPoly(m,[sure],cv2.GC_FGD)
c=quad.mean(0);t=np.zeros((h,w),np.uint8)
cv2.fillConvexPoly(t,(c+(quad-c)*0.98).astype(np.int32),1);m[t>0]=cv2.GC_FGD
cv2.grabCut(im,m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
fg=((m==1)|(m==3)).astype(np.uint8)
n,l,st,_=cv2.connectedComponentsWithStats(fg);fg=(l==1+np.argmax(st[1:,4])).astype(np.uint8)
fg=cv2.morphologyEx(fg,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8));fg=cv2.dilate(fg,np.ones((3,3),np.uint8))
v=im.copy();v[fg==0]//=4;cv2.imwrite('/tmp/fg.png',v)
# --- upscale, sharpen, extra bg blur ramping away from the subject ---
big=cv2.resize(im,(S,S),interpolation=cv2.INTER_LANCZOS4)
big=cv2.addWeighted(big,1.35,cv2.GaussianBlur(big,(0,0),1.6),-0.35,0)
F=cv2.resize(fg,(S,S),interpolation=cv2.INTER_LINEAR)
d=cv2.distanceTransform((F==0).astype(np.uint8),cv2.DIST_L2,5)
a=np.clip((d-14)/110,0,1);a=(a*a*(3-2*a))[...,None]
s=cv2.resize(big,(S//3,S//3),interpolation=cv2.INTER_AREA)
# subject-free blur, so hand colour does not smear into the background
fm=cv2.dilate(cv2.resize(F,(S//3,S//3)),np.ones((5,5),np.uint8));wt=(1-fm).astype(np.float32)
num=cv2.GaussianBlur(s.astype(np.float32)*wt[...,None],(0,0),1.8);den=cv2.GaussianBlur(wt,(0,0),1.8)[...,None]
sb=np.clip(num/np.maximum(den,.02),0,255);sb=cv2.resize(sb,(S,S),interpolation=cv2.INTER_CUBIC)
scene=big*(1-a)+sb*a
# --- key: UI goes exactly where the screen is green; cutout + bezel stay the real photo ---
Q=quad*K
near=np.zeros((S,S),np.uint8);cv2.fillConvexPoly(near,(Q.mean(0)+(Q-Q.mean(0))*1.03).astype(np.int32),1)
p=scene.astype(np.float32);ex=p[...,1]-np.maximum(p[...,0],p[...,2])
al=np.clip((ex-12)/200,0,1)*near
ui=cv2.imread('ui_home.png')[:2426];uh,uw=ui.shape[:2];X=3
M=cv2.getPerspectiveTransform(np.float32([[0,0],[uw,0],[uw,uh],[0,uh]]),np.float32(Q*X))
W=cv2.warpPerspective(ui,M,(S*X,S*X),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
W=cv2.resize(W,(S,S),interpolation=cv2.INTER_AREA).astype(np.float32)
base=p.copy();lim=np.maximum(p[...,0],p[...,2]);base[...,1]=np.where(near>0,np.minimum(p[...,1],lim),p[...,1])
A=al[...,None]
out=np.clip(base*(1-A)+W*A,0,255).astype(np.uint8)
cv2.imwrite('../../source/photo_nt_hub_hand2.png',out)
x0,y0=(Q.min(0)-90).astype(int);x1,y1=(Q.max(0)+70).astype(int);cv2.imwrite('/tmp/phone.png',out[y0:y1,x0:x1])
cv2.imwrite('/tmp/full.png',cv2.resize(out,(827,827),interpolation=cv2.INTER_AREA))
