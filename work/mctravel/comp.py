import cv2,numpy as np
S=1654/1254;Wd=1654
cut=cv2.imread('woman_cut.png',cv2.IMREAD_UNCHANGED).astype(np.float32)
big=cv2.resize(cut,(Wd,Wd),interpolation=cv2.INTER_LANCZOS4)
big[...,3]=np.clip(big[...,3],0,255)
orig=big.copy()
card=cv2.imread('../../source/mc_card_tight.png',cv2.IMREAD_UNCHANGED).astype(np.float32)
ch,cw=card.shape[:2]
# measured quad (1254 space): TL(409,341) TR(648,343) BR(647,486) BL(408,484); keep true card ratio, centred vertically
cx0,cx1=408.6,647.8; w=cx1-cx0; h=w*ch/cw; cy=(342+485)/2
q=np.float32([[409.1,cy-h/2-1],[648.0,cy-h/2+1],[647.0,cy+h/2+1],[408.2,cy+h/2-1]])*S
print(q/S)
K=2;src=np.float32([[0,0],[cw,0],[cw,ch],[0,ch]])
M=cv2.getPerspectiveTransform(src,q*K)
wc=cv2.warpPerspective(card,M,(Wd*K,Wd*K),flags=cv2.INTER_CUBIC);wc=cv2.resize(wc,(Wd,Wd),interpolation=cv2.INTER_AREA)
ca=(wc[...,3]/255.0)[...,None];col=wc[...,:3]*1.0
# thumb / fingers in front: skin pixels of the ORIGINAL inside the card area, connected to the hand below
hsv=cv2.cvtColor(np.clip(orig[...,:3],0,255).astype(np.uint8),cv2.COLOR_BGR2HSV)
skin=((hsv[...,1]>55)&((hsv[...,0]<22)|(hsv[...,0]>170))&(orig[...,3]>200)).astype(np.uint8)
box=np.zeros_like(skin);x0,y0,x1,y1=[int(v*S) for v in (395,420,520,520)];box[y0:y1,x0:x1]=1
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
o=np.clip(o,0,255).astype(np.uint8)
cv2.imwrite('../../source/mc_travel_woman.png',o)
pv=o[int(300*S):int(560*S),int(360*S):int(700*S)]
bg=np.full(pv.shape[:2]+(3,),(29,72,129),np.float32);a=pv[...,3:4]/255.
cv2.imwrite('/tmp/cardz.png',(bg*(1-a)+pv[...,:3]*a).astype(np.uint8))
