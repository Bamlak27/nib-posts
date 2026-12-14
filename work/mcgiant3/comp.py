import cv2,numpy as np
sc=cv2.imread('scene_rc.png')            # 1760x1760
Wd=1760
orig=sc.astype(np.float32)
print(orig.shape)
big=orig.copy()
card=cv2.imread('../../source/mc_card_tight.png',cv2.IMREAD_UNCHANGED).astype(np.float32)
ch,cw=card.shape[:2]
q=np.float32([[363.6,1037.7],[1062.7,1050.0],[1072.5,1555.5],[376.6,1583.0]])
K=2
src=np.float32([[0,0],[cw,0],[cw,ch],[0,ch]])
def warp(img,qq):
    M=cv2.getPerspectiveTransform(src,qq*K)
    w=cv2.warpPerspective(img,M,(Wd*K,Wd*K),flags=cv2.INTER_CUBIC)
    return cv2.resize(w,(Wd,Wd),interpolation=cv2.INTER_AREA)
a0=card[...,3]/255.0
# floor shadow under card
sh=np.zeros((Wd,Wd),np.float32)
pts=np.int32([[q[3][0]-4,q[3][1]+2],[q[2][0]+4,q[2][1]+2],[q[2][0]+14,q[2][1]+16],[q[3][0]-10,q[3][1]+22]])
cv2.fillPoly(sh,[pts],1.0)
sh=cv2.GaussianBlur(sh,(0,0),12)*0.40
big=big*(1-sh[...,None])+np.array([20,60,120],np.float32)*sh[...,None]
# rim (thickness) slightly lower/darker
rim=warp(np.dstack([np.full((ch,cw),v,np.float32) for v in (120,150,165)]+[a0]),q+np.float32([[0,0],[0,0],[0,6],[0,6]]))
ra=rim[...,3:4];big=big*(1-ra)+rim[...,:3]*ra
wc=warp(np.dstack([card[...,:3],a0]),q)
ca=wc[...,3:4];col=wc[...,:3]
yy,xx=np.mgrid[0:Wd,0:Wd].astype(np.float32)
light=1.02-0.06*np.clip((yy-1040)/540,0,1)-0.02*np.clip((xx-360)/700,0,1)
col=col*light[...,None]
# fingers in front
hsv=cv2.cvtColor(np.clip(orig,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV)
skin=(hsv[...,1]>70)&(hsv[...,0]<16)
keep=np.zeros((Wd,Wd),np.uint8)
y0,y1=1020,1100
for x in range(585,730):
    ys=np.nonzero(skin[y0:y1,x])[0]
    if len(ys): keep[y0:y0+ys.max()+4,x]=1
keep=cv2.morphologyEx(keep,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
f=cv2.GaussianBlur(keep.astype(np.float32),(0,0),1.2)[...,None]
cv2.imwrite('fing.png',keep*255)
o=big*(1-ca)+col*ca
o=o*(1-f)+orig*f
o=np.clip(o,0,255).astype(np.uint8)
cv2.imwrite('scene_comp.png',o)
cv2.imwrite('/tmp/mc_prev.png',cv2.resize(o,(1000,1000),interpolation=cv2.INTER_AREA))
cv2.imwrite('/tmp/mc_fing.png',cv2.resize(o[1000:1110,560:760],(1000,550),interpolation=cv2.INTER_CUBIC))
cs=[o[y-45:y+45,x-45:x+45] for x,y in [(364,1038),(1063,1050),(1072,1555),(377,1583)]]
cv2.imwrite('/tmp/mc_corners.png',cv2.resize(np.vstack([np.hstack(cs[:2]),np.hstack(cs[2:])]),(720,720),interpolation=cv2.INTER_CUBIC))
