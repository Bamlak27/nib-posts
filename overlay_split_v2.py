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
K=3; core=np.zeros((1254*K,1254*K),np.uint8); halo=core.copy()
ts=np.linspace(0,1,400); pts=pt(ts)
nor=np.gradient(pts,axis=0); nor/=np.linalg.norm(nor,axis=1)[:,None]; nor=np.stack([-nor[:,1],nor[:,0]],1)
for i in range(len(ts)-1):
    t=ts[i]; w=1.2+5.0*t**1.3; v=int(150+105*min(1,t*1.4))
    a,b=(tuple((pts[j]*K).astype(int).tolist()) for j in (i,i+1))
    cv2.line(core,a,b,v,max(2,int(w*K)),cv2.LINE_AA); cv2.line(halo,a,b,v,int(w*K*2.6),cv2.LINE_AA)
    # fine second strand weaving beside the main one
    q=[tuple(((pts[j]+nor[j]*(13*np.sin(np.pi*ts[j])))*K).astype(int).tolist()) for j in (i,i+1)]
    cv2.line(core,q[0],q[1],int(v*0.7),2+int(3*t),cv2.LINE_AA)
def burst(c,r,L):
    c=(int(c[0]*K),int(c[1]*K))
    cv2.circle(core,c,r*K,255,-1,cv2.LINE_AA); cv2.circle(halo,c,r*K*3,255,-1,cv2.LINE_AA)
    for ang in (-90,-40,-140,0,180):
        q=np.radians(ang); cv2.line(core,c,(int(c[0]+L*K*np.cos(q)),int(c[1]+L*K*np.sin(q))),230,3,cv2.LINE_AA)
burst(P[0],3,11); burst(P[3],7,30)
rng=np.random.default_rng(5)
for t in rng.random(150)**0.6:
    q=pt(t)[0]+rng.normal(0,4+9*t,2)
    cv2.circle(core,(int(q[0]*K),int(q[1]*K)),int(rng.integers(2,5)),int(rng.integers(100,230)),-1,cv2.LINE_AA)
def screen(img,layers):
    lay=np.zeros((1254,1254,3),np.float32)
    for mk,sig,col,k in layers:
        g=cv2.resize(cv2.GaussianBlur(mk,(0,0),sig),(1254,1254),interpolation=cv2.INTER_AREA)
        lay+=g.astype(np.float32)[...,None]/255*np.float32(col)*k
    return (255-(255-img.astype(np.float32))*(255-np.clip(lay,0,255))/255).astype(np.uint8)
# soft warm underlay so the gold reads against the pale sky
sh=cv2.resize(cv2.GaussianBlur(halo,(0,0),16),(1254,1254),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255*0.45
out=(base2*(1-sh)+np.float32((20,130,225))*sh).astype(np.uint8)
out=screen(out,((halo,16,(30,150,255),0.8),(core,4,(50,185,255),1.0),(core,1.2,(190,240,255),1.0)))
# dollar notes (the same note art as the coffee design), tilted along the path
src=cv2.imread('source/photo_remit_coffee_call_v3.png')
quad=np.float32([(386,572),(458,531),(485,558),(410,608)])
W,H=300,136
note=cv2.warpPerspective(src,cv2.getPerspectiveTransform(quad,np.float32([(0,0),(W,0),(W,H),(0,H)])),(W,H),flags=cv2.INTER_CUBIC)
for t,width,tilt in ((0.21,82,0),(0.47,96,0),(0.72,108,-6)):
    c=pt(t)[0]; d=pt(t+0.01)[0]-pt(t-0.01)[0]; ang=np.degrees(np.arctan2(d[1],d[0]))*0.75+tilt
    s=width/W; a=np.radians(ang); R=np.float32([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])*s
    big=4; M=np.hstack([R*big,(c*big-R*big@np.float32((W/2,H/2)))[:,None]])
    wi=cv2.resize(cv2.warpAffine(note,M,(1254*big,1254*big),flags=cv2.INTER_LINEAR),(1254,1254),interpolation=cv2.INTER_AREA)
    mk=cv2.resize(cv2.warpAffine(np.full((H,W),255,np.uint8),M,(1254*big,1254*big)),(1254,1254),interpolation=cv2.INTER_AREA)
    # motion streaks behind the note (back toward the sender) show which way it travels
    streak=np.zeros((1254*K,1254*K),np.uint8); u=R[:,0]/s; v=R[:,1]/s
    for off,L in ((-0.28,34),(0.02,52),(0.30,30)):
        p0=c-u*width*0.52+v*width*H/W*off
        cv2.line(streak,tuple((p0*K).astype(int).tolist()),tuple(((p0-u*L)*K).astype(int).tolist()),210,6,cv2.LINE_AA)
    out=screen(out,((streak,6,(60,190,255),1.0),(streak,1.5,(200,240,255),0.7)))
    glow=cv2.GaussianBlur(mk,(0,0),7).astype(np.float32)[...,None]/255
    out=screen(out,((cv2.resize(mk,(1254*K,1254*K)),18,(40,160,255),0.55),))
    al=mk.astype(np.float32)[...,None]/255
    out=(wi*al+out*(1-al)).astype(np.uint8)
cv2.imwrite('source/photo_remit_split_v2.png',out)
