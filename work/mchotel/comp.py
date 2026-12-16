import cv2,numpy as np
S=1654/1254;Wd=1654
sc=cv2.imread('scene.png')
big=cv2.resize(sc,(Wd,Wd),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
card=cv2.imread('../../source/mc_card_tight.png',cv2.IMREAD_UNCHANGED).astype(np.float32)
ch,cw=card.shape[:2]
x0,x1,cy=665.4,851.2,537.8; h=(x1-x0)*ch/cw
q=np.float32([[x0,cy-h/2],[x1,cy-h/2],[x1,cy+h/2],[x0,cy+h/2]])*S
K=2;M=cv2.getPerspectiveTransform(np.float32([[0,0],[cw,0],[cw,ch],[0,ch]]),q*K)
wc=cv2.resize(cv2.warpPerspective(card,M,(Wd*K,Wd*K),flags=cv2.INTER_CUBIC),(Wd,Wd),interpolation=cv2.INTER_AREA)
ca=np.clip(wc[...,3]/255,0,1)
col=np.clip(wc[...,:3],0,255)
# match the scene's warm light: white point of card face
gen=np.median(big[int(560*S):int(575*S),int(690*S):int(740*S)].reshape(-1,3),0)
ref=np.median(col[int(560*S):int(575*S),int(690*S):int(740*S)].reshape(-1,3),0)
col=np.clip(col*(1+0.6*(gen/ref-1)),0,255)
hs=cv2.cvtColor(np.clip(big,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV)
skin=((hs[...,1]>62)&(hs[...,0]<22)&(hs[...,2]>60)).astype(np.uint8)
box=np.zeros_like(skin)
for a,b,c,d in [(640,470,676,560),(640,576,765,615)]: box[int(b*S):int(d*S),int(a*S):int(c*S)]=1
skin=cv2.morphologyEx(skin*box,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
n,lab,st,_=cv2.connectedComponentsWithStats(skin)
keep=np.zeros_like(skin)
for i in range(1,n):
    if st[i,4]>120: keep[lab==i]=1
f=cv2.GaussianBlur(keep.astype(np.float32),(0,0),0.9)
a=(ca*(1-f))[...,None]
# soft contact shadow under the card
sh=cv2.GaussianBlur(np.roll(ca,(6,3),(0,1)),(0,0),6)*0.28*(1-ca)*(1-f)
o=big*(1-sh[...,None]); o=o*(1-a)+cv2.GaussianBlur(col,(0,0),0.4)*a
o=np.clip(o,0,255).astype(np.uint8)
cv2.imwrite('../../source/photo_mc_hotel.png',o)
cv2.imwrite('/tmp/c2.png',cv2.resize(o[int(462*S):int(622*S),int(646*S):int(871*S)],None,fx=3,fy=3))
