import cv2,numpy as np
S=1654/1254;Wd=1654
cut=cv2.imread('woman_cut.png',cv2.IMREAD_UNCHANGED).astype(np.float32)
big=cv2.resize(cut,(Wd,Wd),interpolation=cv2.INTER_LANCZOS4);big[...,3]=np.clip(big[...,3],0,255)
orig=big.copy()
card=cv2.imread('../../../source/mc_card_tight.png',cv2.IMREAD_UNCHANGED).astype(np.float32)
ch,cw=card.shape[:2]
# card anchored at the bottom-left (where the thumb holds it); width in 1254 space
w=169.0;h=w*ch/cw;x0=316.0;yb=475.0
q=np.float32([[x0,yb-h],[x0+w,yb-h],[x0+w,yb],[x0,yb]])*S
print(q/S,ch/cw)
K=2;src=np.float32([[0,0],[cw,0],[cw,ch],[0,ch]])
M=cv2.getPerspectiveTransform(src,q*K)
wc=cv2.warpPerspective(card,M,(Wd*K,Wd*K),flags=cv2.INTER_CUBIC);wc=cv2.resize(wc,(Wd,Wd),interpolation=cv2.INTER_AREA)
ca=(wc[...,3]/255.0)[...,None];col=wc[...,:3]
# first remove the original grey card from the cut-out (it is smaller than the new card so it is fully covered), then bring fingers in front
hsv=cv2.cvtColor(np.clip(orig[...,:3],0,255).astype(np.uint8),cv2.COLOR_BGR2HSV)
skin=((hsv[...,1]>55)&((hsv[...,0]<22)|(hsv[...,0]>170))&(orig[...,3]>200)).astype(np.uint8)
box=np.zeros_like(skin);bx0,by0,bx1,by1=[int(v*S) for v in (300,380,420,490)];box[by0:by1,bx0:bx1]=1
skin=skin*box
skin=cv2.morphologyEx(skin,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
n,lab,st,_=cv2.connectedComponentsWithStats(skin)
keep=np.zeros_like(skin)
for i in range(1,n):
    if st[i,4]>300: keep[lab==i]=1
keep=cv2.morphologyEx(keep,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
f=cv2.GaussianBlur(keep.astype(np.float32),(0,0),1.0)[...,None]
o=big.copy()
o[...,:3]=big[...,:3]*(1-ca)+col*ca
o[...,3:4]=np.maximum(big[...,3:4],ca*255)
o[...,:3]=o[...,:3]*(1-f)+orig[...,:3]*f
o[...,3:4]=np.maximum(o[...,3:4],f*orig[...,3:4])
o=np.clip(o,0,255).astype(np.uint8)
cv2.imwrite('../../../source/mc_travel_woman2.png',o)
pv=o[int(330*S):int(520*S),int(270*S):int(560*S)]
bg=np.full(pv.shape[:2]+(3,),(29,72,129),np.float32);a=pv[...,3:4]/255.
cv2.imwrite('/tmp/cardz2.png',cv2.resize((bg*(1-a)+pv[...,:3]*a).astype(np.uint8),None,fx=2,fy=2))
