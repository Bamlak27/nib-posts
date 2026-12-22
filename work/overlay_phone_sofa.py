import cv2, numpy as np
U='/mnt/user-data/uploads/'
im=cv2.imread(U+'a0b406d2-image.png'); ui=cv2.imread(U+'1ba9ff86-image.png')
H,W=ui.shape[:2]; K=3
quad=np.float32([[121,68],[478,105],[655,1070],[297,1050]])
M=cv2.getPerspectiveTransform(np.float32([[0,0],[W,0],[W,H],[0,H]]),quad*K)
r=140
m=np.zeros((H,W),np.uint8)
cv2.rectangle(m,(r,0),(W-r,H),255,-1); cv2.rectangle(m,(0,r),(W,H-r),255,-1)
for c in [(r,r),(W-r,r),(r,H-r),(W-r,H-r)]: cv2.circle(m,c,r,255,-1,cv2.LINE_AA)
def warp(a,flags): return cv2.resize(cv2.warpPerspective(a,M,(1254*K,1254*K),flags=flags),(1254,1254),interpolation=cv2.INTER_AREA)
# pre-shrink to limit aliasing
hsv=cv2.cvtColor(ui,cv2.COLOR_BGR2HSV).astype(np.float32); hsv[...,1]=np.clip(hsv[...,1]*1.2,0,255); ui=cv2.cvtColor(hsv.astype(np.uint8),cv2.COLOR_HSV2BGR)
su=cv2.GaussianBlur(ui,(0,0),0.5)
wu=warp(su,cv2.INTER_CUBIC); wm=warp(m,cv2.INTER_LINEAR).astype(np.float32)/255
# notch stays in front
notch=np.zeros((1254,1254),np.uint8)
cv2.fillPoly(notch,[np.array([[253,70],[258,108],[265,118],[276,122],[360,131],[370,127],[376,112],[381,85]])],255,cv2.LINE_AA)
# occluders: beanbag, cardigan, hair
poly=np.array([[292,985],[298,900],[320,835],[346,790],[380,769],[425,751],[470,744],[472,712],[482,690],[488,672],[484,650],[492,620],[505,592],[521,553],[540,512],[556,490],[590,476],[640,480],[700,600],[720,800],[640,1100],[300,1100]])
base=np.zeros((1254,1254),np.uint8); cv2.fillPoly(base,[poly],255)
k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25))
tri=np.full(base.shape,cv2.GC_BGD,np.uint8)
tri[cv2.dilate(base,k)>0]=cv2.GC_PR_BGD; tri[base>0]=cv2.GC_PR_FGD; tri[cv2.erode(base,k)>0]=cv2.GC_FGD
np.random.seed(0); cv2.setRNGSeed(0)
cv2.grabCut(im,tri,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
occ=np.isin(tri,[cv2.GC_FGD,cv2.GC_PR_FGD]).astype(np.uint8)*255
occ=cv2.morphologyEx(occ,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
occ=cv2.GaussianBlur(occ,(0,0),0.7)
a=wm*(1-occ/255.)*(1-notch/255.)
out=(im*(1-a[...,None])+wu*a[...,None]).round().astype(np.uint8)
cv2.imwrite('/home/claude/w/fixed.png',out)
