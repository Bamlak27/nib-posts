# split v2: old trail erased (ChatGPT cleaned crop), new trail from the son to mum with dollars
import cv2,numpy as np
base=cv2.imread('source/photo_remit_split.png'); clean=cv2.imread('work/split3/clean.png')
S=580; x0,y0=300,390
ref=base[y0:y0+S,x0:x0+S]; c=cv2.resize(clean,(S,S),interpolation=cv2.INTER_AREA)
sift=cv2.SIFT_create(5000)
k1,d1=sift.detectAndCompute(cv2.cvtColor(c,6),None); k2,d2=sift.detectAndCompute(cv2.cvtColor(ref,6),None)
good=[a for a,b in cv2.BFMatcher().knnMatch(d1,d2,k=2) if a.distance<0.7*b.distance]
cv2.setRNGSeed(1)
M,_=cv2.estimateAffinePartial2D(np.float32([k1[g.queryIdx].pt for g in good]),np.float32([k2[g.trainIdx].pt for g in good]),ransacReprojThreshold=2)
c=cv2.warpAffine(c,M,(S,S),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
full=base.copy(); full[y0:y0+S,x0:x0+S]=c
# take the cleaned pixels only where the old ribbon and hearts were
d=cv2.GaussianBlur(cv2.absdiff(full,base).max(axis=2),(0,0),4)
zone=np.zeros(base.shape[:2],np.uint8)
path=np.int32([[360,590],[420,605],[480,640],[540,695],[610,715],[670,700],[720,700],[770,730],[815,775]])
cv2.polylines(zone,[path],False,255,70)
for hx,hy,r in ((587,655,30),(626,686,16),(780,771,24)): cv2.circle(zone,(hx,hy),r,255,-1)
a=cv2.GaussianBlur(zone,(0,0),7).astype(np.float32)[...,None]/255
base2=(full*a+base*(1-a)).astype(np.uint8)
cv2.imwrite('work/split3/notrail.png',base2)
print(M)
# --- new trail: comet from his phone (thin) to hers (bright head), dollars flying along it ---
P=np.float32([(418,483),(540,392),(805,520),(843,739)])
def pt(t):
    t=np.atleast_1d(t)[:,None]
    return (1-t)**3*P[0]+3*(1-t)**2*t*P[1]+3*(1-t)*t**2*P[2]+t**3*P[3]
K=3; core=np.zeros((1254*K,1254*K),np.uint8); halo=core.copy(); body=core.copy()
ts=np.linspace(0,1,500); pts=pt(ts)
nor=np.gradient(pts,axis=0); nor/=np.linalg.norm(nor,axis=1)[:,None]; nor=np.stack([-nor[:,1],nor[:,0]],1)
def band(mask,off,w,val):
    for i in range(len(ts)-1):
        a,b=(tuple(((pts[j]+nor[j]*off[j])*K).astype(int).tolist()) for j in (i,i+1))
        cv2.line(mask,a,b,int(val[i]),max(1,int(w[i]*K)),cv2.LINE_AA)
taper=(1-ts)**1.15                      # thick at the son's phone, trailing off at mum's
ease=np.clip(ts/0.16,0,1)**0.8               # grows out of the phone instead of a blunt end
tip=np.clip((1-ts)/0.012,0,1)
wid=(2.5+62*taper**1.25)*(0.22+0.78*ease)
zero=np.zeros_like(ts)
band(body,zero,wid,(95+120*taper)*(0.4+0.6*tip))
band(halo,zero,wid*1.6,(120+135*taper)*tip)
band(core,zero,1.2+13*taper**1.3,(170+85*taper)*(0.4+0.6*tip))
# flowing strands that fan out on his side and merge before reaching her
for amp,ph,freq,th in ((40,0.0,1.4,5.0),(-36,1.3,1.8,4.0),(26,2.6,2.4,2.8),(-18,4.0,3.0,2.0)):
    off=amp*np.sin(np.pi*freq*ts+ph)*taper*ease
    band(core,off,0.6+th*taper,(110+120*taper)*tip)
rng=np.random.default_rng(5)
for t in rng.random(230)**1.7:
    q=pt(t)[0]+rng.normal(0,3+17*(1-t),2)
    cv2.circle(core,(int(q[0]*K),int(q[1]*K)),int(rng.integers(2,5)),int(rng.integers(90,225)),-1,cv2.LINE_AA)
def screen(img,layers):
    lay=np.zeros((1254,1254,3),np.float32)
    for mk,sig,col,k in layers:
        g=cv2.resize(cv2.GaussianBlur(mk,(0,0),sig),(1254,1254),interpolation=cv2.INTER_AREA)
        lay+=g.astype(np.float32)[...,None]/255*np.float32(col)*k
    return (255-(255-img.astype(np.float32))*(255-np.clip(lay,0,255))/255).astype(np.uint8)
# soft warm underlay so the gold reads against the pale sky
sh=cv2.resize(cv2.GaussianBlur(halo,(0,0),16),(1254,1254),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255*0.45
out=(base2*(1-sh)+np.float32((20,130,225))*sh).astype(np.uint8)
bd=cv2.resize(cv2.GaussianBlur(body,(0,0),6),(1254,1254),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255*0.85
out=(out*(1-bd)+np.float32((40,180,255))*bd).astype(np.uint8)
out=screen(out,((halo,16,(30,150,255),0.8),(core,4,(50,185,255),1.0),(core,1.2,(190,240,255),1.0)))
# dollar notes (the same note art as the coffee design), tilted along the path
src=cv2.imread('source/photo_remit_coffee_call_v3.png')
quad=np.float32([(386,572),(458,531),(485,558),(410,608)])
W,H=300,136
note=cv2.warpPerspective(src,cv2.getPerspectiveTransform(quad,np.float32([(0,0),(W,0),(W,H),(0,H)])),(W,H),flags=cv2.INTER_CUBIC)
for t,width,tilt in ((0.36,100,0),(0.57,94,0),(0.77,86,-6)):
    c=pt(t)[0]; d=pt(t+0.01)[0]-pt(t-0.01)[0]; ang=np.degrees(np.arctan2(d[1],d[0]))*0.75+tilt
    s=width/W; a=np.radians(ang); R=np.float32([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])*s
    big=4; M=np.hstack([R*big,(c*big-R*big@np.float32((W/2,H/2)))[:,None]])
    wi=cv2.resize(cv2.warpAffine(note,M,(1254*big,1254*big),flags=cv2.INTER_LINEAR),(1254,1254),interpolation=cv2.INTER_AREA)
    mk=cv2.resize(cv2.warpAffine(np.full((H,W),255,np.uint8),M,(1254*big,1254*big)),(1254,1254),interpolation=cv2.INTER_AREA)
    glow=cv2.GaussianBlur(mk,(0,0),7).astype(np.float32)[...,None]/255
    out=screen(out,((cv2.resize(mk,(1254*K,1254*K)),18,(40,160,255),0.55),))
    al=mk.astype(np.float32)[...,None]/255
    out=(wi*al+out*(1-al)).astype(np.uint8)
cv2.imwrite('source/photo_remit_split_v2.png',out)
