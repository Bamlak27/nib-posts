# v2: Female Model 1, natural edge grip. Exact World Elite art over ChatGPT's card, fingertips and thumb stay in front.
import cv2,numpy as np,os
R=os.path.dirname(os.path.abspath(__file__))+'/../../'
sc=cv2.imread(R+'work/eliteshop/scene_raw_v2.png'); art=cv2.imread(R+'source/elite_card.png')
h,w=art.shape[:2]; K=3; N=1254
quad=np.float32([[255.5,641],[750.3,632.5],[757.8,942],[262.3,947]])   # generated card was squat; bottom grown to the real ratio
M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),quad*K)
r=int(.036*w); m=np.zeros((h,w),np.uint8)
cv2.rectangle(m,(r,0),(w-r-1,h-1),255,-1);cv2.rectangle(m,(0,r),(w-1,h-r-1),255,-1)
for c in [(r,r),(w-r-1,r),(w-r-1,h-r-1),(r,h-r-1)]: cv2.circle(m,c,r,255,-1,cv2.LINE_AA)
dn=lambda x:cv2.resize(x,(N,N),interpolation=cv2.INTER_AREA)
card=dn(cv2.warpPerspective(art,M,(N*K,N*K),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)).astype(np.float32)
a=dn(cv2.warpPerspective(m,M,(N*K,N*K))).astype(np.float32)/255
F=[[(262,600),(262,636),(268,640),(276,648),(286,655),(302,659),(316,656.4),(326,648),(330.4,638),(329,626),(320,600)],
   [(325,600),(331,628),(334,635),(340,643),(352,649),(366,651.4),(380,647),(387,639),(389.6,630),(388,600)],
   [(388,600),(393,630),(398,639),(408,645),(422,647.4),(436,645),(445,638),(449,630),(449,600)],
   [(350,948),(352,936),(360,928.5),(374,923),(394,920),(414,919.5),(434,921),(450,928),(459,938),(462,948),(462,1000),(345,1000)]]
f=np.zeros((N*4,N*4),np.uint8)
for p in F: cv2.fillPoly(f,[np.int32(np.array(p)*4)],255,cv2.LINE_AA)
f=cv2.GaussianBlur(dn(f),(0,0),.7).astype(np.float32)/255
# thumb + fingertip contact shadow on the card, and the card's own shadow on palm/blazer
con=np.clip(cv2.GaussianBlur(f,(0,0),5)-f,0,1)*.7
card*=(1-con[...,None])
sh=cv2.GaussianBlur(np.roll(np.roll(a,7,0),3,1),(0,0),7)*.38*(1-a)*(1-f)
out=sc.astype(np.float32)*(1-sh[...,None]); al=(a*(1-f))[...,None]
out=out*(1-al)+card*al
cv2.imwrite(R+'source/photo_elite_boutique.png',out.clip(0,255).astype(np.uint8))
