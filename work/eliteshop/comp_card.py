import cv2,numpy as np
R='/home/claude/nib-posts/'
sc=cv2.imread(R+'work/eliteshop/scene_raw.png')
art=cv2.imread(R+'source/elite_card.png')
h,w=art.shape[:2]
# generated card quad is squat; grow it to the real card ratio (812x513)
quad=np.float32([[226,615],[748,612],[759,944],[228,946]])
K=3
src=np.float32([[0,0],[w,0],[w,h],[0,h]])
M=cv2.getPerspectiveTransform(src,quad*K)
r=int(.034*w)
m=np.zeros((h,w),np.uint8)
cv2.rectangle(m,(r,0),(w-r-1,h-1),255,-1);cv2.rectangle(m,(0,r),(w-1,h-r-1),255,-1)
for c in [(r,r),(w-r-1,r),(w-r-1,h-r-1),(r,h-r-1)]: cv2.circle(m,c,r,255,-1,cv2.LINE_AA)
size=(1254*K,1254*K)
card=cv2.resize(cv2.warpPerspective(art,M,size,flags=cv2.INTER_CUBIC),(1254,1254),interpolation=cv2.INTER_AREA)
a=cv2.resize(cv2.warpPerspective(m,M,size),(1254,1254),interpolation=cv2.INTER_AREA).astype(np.float32)/255
# fingers and thumb stay in front (polygons in 2x crop coords, offset 80,560)
def P(pts): return np.int32([[x/2+80,y/2+560] for x,y in pts])
zone=np.zeros((1254,1254),np.uint8)
cv2.fillPoly(zone,[P([(270,150),(316,150),(316,640),(270,640)])],255)
cv2.fillPoly(zone,[P([(270,640),(330,598),(400,578),(455,563),(492,585),(486,630),(445,664),(400,690),(370,730),(300,760),(270,760)])],255)
g=cv2.cvtColor(sc,cv2.COLOR_BGR2GRAY)
f=((g>75)&(zone>0)).astype(np.uint8)*255
f=cv2.morphologyEx(f,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
n,l,st,_=cv2.connectedComponentsWithStats(f)
f=np.where(np.isin(l,[i for i in range(1,n) if st[i,4]>150]),255,0).astype(np.uint8)
f=cv2.GaussianBlur(f,(0,0),.8).astype(np.float32)/255
# soft shadow
sh=cv2.GaussianBlur(np.roll(np.roll(a,8,0),5,1),(0,0),9)*.35*(1-f)
out=sc.astype(np.float32)*(1-sh[...,None]*(1-a[...,None]))
al=(a*(1-f))[...,None]
out=out*(1-al)+card.astype(np.float32)*al
cv2.imwrite(R+'source/photo_elite_boutique.png',out.clip(0,255).astype(np.uint8))
