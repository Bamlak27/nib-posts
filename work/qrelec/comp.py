import cv2,numpy as np
S=1654/1254
st=cv2.imread('../qrshop/NIB_QR_Scan.png')
ins=st[266:1300,138:882].astype(np.float32)
sc=cv2.imread('scene.png')
H=np.load('H.npy')
T=np.array([[1,0,540],[0,1,460],[0,0,1]],float)
Sm=np.diag([S,S,1.0])
M=Sm@T@H
W=1654
big=cv2.resize(sc,(W,W),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
K=2
MK=np.diag([K,K,1.0])@M
wp=cv2.warpPerspective(ins,MK,(W*K,W*K),flags=cv2.INTER_CUBIC)
wm=cv2.warpPerspective(np.ones(ins.shape[:2],np.float32),MK,(W*K,W*K))
wp=cv2.resize(wp,(W,W),interpolation=cv2.INTER_AREA);wm=cv2.resize(wm,(W,W),interpolation=cv2.INTER_AREA)
# shrink mask 2px to keep acrylic edge of the scene
wm=cv2.erode(wm,np.ones((3,3),np.uint8),iterations=2)
# colour match on white paper: sample scene vs insert under mask in bright low-sat zones
hs=cv2.cvtColor(big.astype(np.uint8),cv2.COLOR_BGR2HSV)
hw=cv2.cvtColor(np.clip(wp,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV)
sel=(wm>0.99)&(hs[...,1]<25)&(hs[...,2]>200)&(hw[...,1]<25)&(hw[...,2]>200)
r=np.median(big[sel],0)/np.median(wp[sel],0);print('gain',r,sel.sum())
wp=wp*r
# fingers in front: skin mask
b,g,rr=[big[...,i] for i in range(3)]
skin=((rr-g)>=12)&((g-b)<1.6*(rr-g)+10)&(rr<235)&(rr>40)&(rr>b+15)&(hs[...,2]<235)
skin=skin.astype(np.uint8)
x0,y0,x1,y1=[int(v*S) for v in (520,500,1010,1080)]
box=np.zeros_like(skin);box[y0:y1,x0:x1]=1
# exclude orange areas of the stand (hue band 5-22 with high sat)
orange=(hs[...,0]>=3)&(hs[...,0]<=24)&(hs[...,1]>140)
skin=skin&box&(~orange)
skin=cv2.morphologyEx(skin,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
n,lab,stt,_=cv2.connectedComponentsWithStats(skin)
keep=np.zeros_like(skin)
for i in range(1,n):
    if stt[i,4]>1500: keep[lab==i]=1
keep=cv2.morphologyEx(keep,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
f=cv2.GaussianBlur(keep.astype(np.float32),(0,0),1.0)
cv2.imwrite('fing.png',(keep*255))
xx=np.arange(W,dtype=np.float32)[None,:]/S
ramp=np.clip((xx-588)/8,0,1)*np.clip((942-xx)/6,0,1)
a=(wm*ramp)[...,None]
wp=cv2.GaussianBlur(wp,(0,0),0.45)
o=big*(1-a)+wp*a
o=np.clip(o,0,255).astype(np.uint8)
cv2.imwrite('scene_comp.png',o)
cv2.imwrite('/tmp/cc.png',o[int(470*S):int(1100*S),int(520*S):int(1010*S)])
