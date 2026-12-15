import cv2,numpy as np
S=1654/1254;Wd=1654
sc=cv2.imread('scene.png');big=cv2.resize(sc,(Wd,Wd),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
card=cv2.imread('../../source/mc_card_tight.png',cv2.IMREAD_UNCHANGED).astype(np.float32);ch,cw=card.shape[:2]
q=np.float32([[274.5,207.5],[344,201],[345.8,244.6],[276.5,250.5]])*S
K=3;src=np.float32([[0,0],[cw,0],[cw,ch],[0,ch]])
M=cv2.getPerspectiveTransform(src,q*K)
wc=cv2.warpPerspective(card,M,(Wd*K,Wd*K),flags=cv2.INTER_CUBIC);wc=cv2.resize(wc,(Wd,Wd),interpolation=cv2.INTER_AREA)
ca=wc[...,3]/255.0;col=wc[...,:3]*np.float32([0.97,0.96,0.98])
inside=(cv2.fillPoly(np.zeros((Wd,Wd),np.uint8),[q.astype(np.int32)],1))
hsv=cv2.cvtColor(big.astype(np.uint8),cv2.COLOR_BGR2HSV)
r,g,b=big[...,2],big[...,1],big[...,0]
skin=(((r-g)>=12)&(r>70)&(hsv[...,1]>45)).astype(np.uint8)
box=np.zeros_like(skin);x0,y0,x1,y1=[int(v*S) for v in (255,185,365,265)];box[y0:y1,x0:x1]=1;skin*=box
skin=cv2.morphologyEx(skin,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
n,lab,st,_=cv2.connectedComponentsWithStats(skin);keep=np.zeros_like(skin)
for i in range(1,n):
    comp=lab==i
    if st[i,4]>80 and (comp&(inside==0)).sum()>30 and (comp&(inside>0)).sum()>5: keep[comp]=1
keep=cv2.morphologyEx(keep*inside,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
f=cv2.GaussianBlur(keep.astype(np.float32),(0,0),0.9)
a=(ca*(1-f))[...,None]
o=np.clip(big*(1-a)+col*a,0,255).astype(np.uint8)
cv2.imwrite('../../source/photo_mc_shopper.png',o)
cv2.imwrite('/tmp/mcc.png',cv2.resize(o[int(180*S):int(275*S),int(240*S):int(380*S)],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC))
print(int(keep.sum()))
