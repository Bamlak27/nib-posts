# v6: same as v5 with the card centred on her fingers (DX); uncovered strip on the right filled by ChatGPT (fill_v6.png). Exact World Elite art over ChatGPT's card; four fingertips (top) and thumb (bottom) stay in front.
import cv2,numpy as np,os
R=os.path.dirname(os.path.abspath(__file__))+'/../../'
sc=cv2.imread(R+'work/eliteshop/scene_raw_v5.png'); art=cv2.imread(R+'source/elite_card.png')
h,w=art.shape[:2]; K=3; N=1254; DY=20; DX=-106   # generated card is squat: real-ratio card is ~20px taller, so the thumb follows its bottom edge
def poly(ps,sig=.7):
    f=np.zeros((N*4,N*4),np.uint8)
    for p in ps: cv2.fillPoly(f,[np.int32(np.array(p)*4)],255,cv2.LINE_AA)
    return cv2.GaussianBlur(cv2.resize(f,(N,N),interpolation=cv2.INTER_AREA),(0,0),sig).astype(np.float32)/255
thumb=[(408,921),(413,916),(418.6,909),(425.7,903.6),(434,898.6),(444,894.7),(455.7,893.4),(467,894.4),(477,897.4),(484,902),(488.4,908),(490.2,915),(489.3,923),(486,930),(479.6,938),(471,946.6),(462.6,954.6),(452.6,962),(443,967.4),(431.4,970.4),(420,970),(408.6,966.6),(397,962.4),(398,935)]
web=[(327,915),(327,922),(336,928.6),(350,939),(366,948.4),(381,956),(397,962.4),(410,966),(410,915)]
F=[[(262,600),(262,634),(281,637),(288,642.4),(297,647),(307,649),(315,649),(322,646),(328,640),(330.4,635),(330,626),(330,600)],
   [(337,600),(339,630),(341.4,637),(345,642),(350,647),(357,651),(367,652.8),(377,652.4),(386,649.8),(392,645),(395,639),(396,633),(396,600)],
   [(397,600),(399,628),(402,636),(405,641),(410,646),(417,649.6),(425,651.4),(434,651.8),(443,649.8),(451,646.2),(456,641),(458.6,635),(459.4,628),(459,600)],
   [(462,600),(465,630),(468,636),(473,641),(480,645),(488,647.2),(498,647.6),(507,646),(515,642.4),(521,638),(524,633),(524.6,626),(524,600)]]
sc=sc.astype(np.float32)
FILL=R+'work/eliteshop/fill_v6.png'
st=np.zeros((N,N),np.uint8); cv2.fillPoly(st,[np.int32([[638,632],[646,631],[653,628],[768,626],[768,934],[638,934]])],255)
if os.path.exists(FILL):
    sm=cv2.GaussianBlur(st,(0,0),1.6).astype(np.float32)/255
    so=np.zeros((N,N),np.uint8); cv2.fillPoly(so,[np.int32([[664,616],[744,612],[766,642],[782,720],[782,890],[768,944],[660,946],[655,640]])],255)
    sm=np.maximum(sm,cv2.GaussianBlur(so,(0,0),5).astype(np.float32)/255)
    g=np.interp(np.arange(N),[616,650,900,940],[.94,1,1,.985]).astype(np.float32)[:,None,None]   # plate is a touch brighter than the photo
    sc=sc*(1-sm[...,None])+cv2.imread(FILL).astype(np.float32)*g*sm[...,None]
else: sc[st>0]=(0,255,0)
whole=poly([thumb,web]); tf=poly([thumb]); sh=lambda i:np.roll(i,DY,0)
whole,tf,hand=sh(whole),sh(tf),sh(sc)
drop=cv2.GaussianBlur(np.roll(whole,4,0),(0,0),6)*.28*(1-whole)
sc=sc*(1-drop[...,None]); sc=sc*(1-whole[...,None])+hand*whole[...,None]
quad=np.float32([[255.5,637.5],[750.5,631.3],[757.5,941],[257.5,944]])
quad[:,0]+=DX; quad[:,1]-=DX*.0125   # follow the card's own slight tilt
M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),quad*K)
r=int(.036*w); m=np.zeros((h,w),np.uint8)
cv2.rectangle(m,(r,0),(w-r-1,h-1),255,-1);cv2.rectangle(m,(0,r),(w-1,h-r-1),255,-1)
for c in [(r,r),(w-r-1,r),(w-r-1,h-r-1),(r,h-r-1)]: cv2.circle(m,c,r,255,-1,cv2.LINE_AA)
dn=lambda x:cv2.resize(x,(N,N),interpolation=cv2.INTER_AREA)
card=dn(cv2.warpPerspective(art,M,(N*K,N*K),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)).astype(np.float32)
a=dn(cv2.warpPerspective(m,M,(N*K,N*K))).astype(np.float32)/255
f=np.maximum(poly(F),tf)
con=np.clip(cv2.GaussianBlur(f,(0,0),5)-f,0,1)*.7
card*=(1-con[...,None])
s=cv2.GaussianBlur(np.roll(np.roll(a,7,0),3,1),(0,0),7)*.38*(1-a)*(1-f)
out=sc*(1-s[...,None]); al=(a*(1-f))[...,None]
out=out*(1-al)+card*al
cv2.imwrite(R+('source/photo_elite_boutique.png' if os.path.exists(FILL) else 'work/eliteshop/up_green_v6.png'),out.clip(0,255).astype(np.uint8))
