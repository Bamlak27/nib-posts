import cv2,numpy as np
S=1654/1254;Wd=1654
sc=cv2.imread('scene2.png')
big=cv2.resize(sc,(Wd,Wd),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
card=cv2.imread('../../source/mc_card_tight.png',cv2.IMREAD_UNCHANGED).astype(np.float32)
tw=round((816.8-691.2)*S*4); card=cv2.resize(card,(tw,round(tw*card.shape[0]/card.shape[1])),interpolation=cv2.INTER_AREA) if tw<card.shape[1] else card
ch,cw=card.shape[:2]
print(cw,ch)
x0,x1,cy=691.2,816.8,531.9; h=77.2
q=np.float32([[x0,cy-h/2],[x1,cy-h/2],[x1,cy+h/2],[x0,cy+h/2]])*S
K=4;M=cv2.getPerspectiveTransform(np.float32([[0,0],[cw,0],[cw,ch],[0,ch]]),q*K)
wc=cv2.resize(cv2.warpPerspective(card,M,(Wd*K,Wd*K),flags=cv2.INTER_CUBIC),(Wd,Wd),interpolation=cv2.INTER_AREA)
ca=np.clip(wc[...,3]/255,0,1)
col=np.clip(wc[...,:3],0,255)
# match the scene's warm light: white point of card face
gen=np.median(big[int(512*S):int(522*S),int(752*S):int(790*S)].reshape(-1,3),0)
ref=np.median(col[int(512*S):int(522*S),int(752*S):int(790*S)].reshape(-1,3),0)
col=np.clip(col*(1+0.6*(gen/ref-1)),0,255)
keep=np.zeros((Wd,Wd),np.uint8)
def P(p): return (np.float32([[650+x/5.276,462+y/5.276] for x,y in p])*S).astype(np.int32)
# fingers stay in front: traced on the raw scene
cv2.fillPoly(keep,[P([(60,40),(200,45),(290,85),(326,122),(312,155),(280,170),(230,172),(120,165),(60,150)]),
                   P([(60,640),(140,585),(215,564),(280,566),(345,582),(395,608),(404,640),(370,680),(200,700),(60,700)])],1)
f=cv2.GaussianBlur(keep.astype(np.float32),(0,0),0.9)
a=(ca*(1-f))[...,None]
# soft contact shadow under the card
sh=cv2.GaussianBlur(np.roll(ca,(6,3),(0,1)),(0,0),6)*0.28*(1-ca)*(1-f)
o=big*(1-sh[...,None]); o=o*(1-a)+cv2.GaussianBlur(col,(0,0),0.3)*a
o=np.clip(o,0,255).astype(np.uint8)
cv2.imwrite('../../source/photo_mc_hotel.png',o)
cv2.imwrite('/tmp/c2.png',cv2.resize(o[int(462*S):int(610*S),int(650*S):int(845*S)],None,fx=4,fy=4))
