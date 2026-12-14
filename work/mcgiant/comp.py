import cv2,numpy as np
S=1654/1254;W=1654
sc=cv2.imread('scene.png')
big=cv2.resize(sc,(W,W),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
orig=big.copy()
card=cv2.imread('../../source/mc_card_tight.png',cv2.IMREAD_UNCHANGED).astype(np.float32)
ch,cw=card.shape[:2]
q=np.float32([[181,662],[790,673],[788,1062],[186,1084]])*S
# floor shadow under the new card
sh=np.zeros((W,W),np.float32)
pts=np.int32([[186*S,1076*S],[788*S,1056*S],[800*S,1072*S],[180*S,1100*S]])
cv2.fillPoly(sh,[pts],1.0)
sh=cv2.GaussianBlur(sh,(0,0),14)*0.45
big=big*(1-sh[...,None])+np.array([20,60,120],np.float32)*sh[...,None]
# thickness rim (slightly lower & darker copy)
K=2
src=np.float32([[0,0],[cw,0],[cw,ch],[0,ch]])
def warp(img,qq,interp=cv2.INTER_CUBIC):
    M=cv2.getPerspectiveTransform(src,qq*K)
    w=cv2.warpPerspective(img,M,(W*K,W*K),flags=interp)
    return cv2.resize(w,(W,W),interpolation=cv2.INTER_AREA)
a0=card[...,3]/255.0
rim=warp(np.dstack([np.full((ch,cw),v,np.float32) for v in (120,150,165)]+[a0]),q+np.float32([[0,0],[0,0],[0,7],[0,7]]))
ra=rim[...,3:4];big=big*(1-ra)+rim[...,:3]*ra
wc=warp(np.dstack([card[...,:3],a0]),q)
ca=wc[...,3:4];col=wc[...,:3]
# lighting: slight darkening toward bottom-right
yy,xx=np.mgrid[0:W,0:W].astype(np.float32)/S
light=1.02-0.08*np.clip((yy-662)/420,0,1)-0.03*np.clip((xx-181)/600,0,1)
col=col*light[...,None]
# fingers in front: column fill from card top down to the last skin pixel (+nails)
hsv=cv2.cvtColor(np.clip(orig,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV)
skin=(hsv[...,1]>70)&(hsv[...,0]<25)
keep=np.zeros((W,W),np.uint8)
y0,y1=int(655*S),int(705*S)
for x in range(int(265*S),int(430*S)):
    ys=np.nonzero(skin[y0:y1,x])[0]
    if len(ys): keep[y0:y0+ys.max()+int(3*S),x]=1
keep=cv2.morphologyEx(keep,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
f=cv2.GaussianBlur(keep.astype(np.float32),(0,0),1.2)[...,None]
cv2.imwrite('fing.png',keep*255)
o=big*(1-ca)+col*ca
o=o*(1-f)+orig*f
o=np.clip(o,0,255).astype(np.uint8)
# shift down 40 units, fill top by stretching rows 0..10
sh_=int(40*S)
out=np.zeros_like(o);out[sh_:]=o[:W-sh_]
top=cv2.resize(o[0:12],(W,sh_),interpolation=cv2.INTER_LINEAR);out[:sh_]=top
out[sh_-3:sh_+3]=cv2.GaussianBlur(out[sh_-8:sh_+8],(1,7),0)[5:11]
cv2.imwrite('scene_comp.png',out)
cv2.imwrite('/tmp/mc_prev.png',cv2.resize(out,(800,800)))
cv2.imwrite('/tmp/mc_fing.png',out[int(680*S):int(770*S),int(230*S):int(470*S)])
