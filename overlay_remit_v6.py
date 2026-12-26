# coffee-call v6: straight, smooth money trail onto the top of the phone
import cv2,numpy as np
base=cv2.imread('source/photo_remit_coffee_call_v3.png'); S=1020
ref=cv2.resize(base[580:920,80:420],(S,S),interpolation=cv2.INTER_LANCZOS4)
new=cv2.imread('source/man_face_patch.png')
sift=cv2.SIFT_create(4000); m=np.full((S,S),255,np.uint8); cv2.ellipse(m,(570,560),(200,300),0,0,360,0,-1)
k1,d1=sift.detectAndCompute(cv2.cvtColor(new,6),m); k2,d2=sift.detectAndCompute(cv2.cvtColor(ref,6),m)
good=[a for a,b in cv2.BFMatcher().knnMatch(d1,d2,k=2) if a.distance<0.75*b.distance]
cv2.setRNGSeed(1)
M,_=cv2.estimateAffinePartial2D(np.float32([k1[g.queryIdx].pt for g in good]),np.float32([k2[g.trainIdx].pt for g in good]),ransacReprojThreshold=3)
w=cv2.warpAffine(new,M,(S,S),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
a=np.zeros((S,S),np.float32); cv2.ellipse(a,(578,540),(215,320),0,0,360,1,-1); a=cv2.GaussianBlur(a,(0,0),14)[...,None]
comp=(w*a+ref*(1-a)).astype(np.uint8)
small=cv2.resize(comp,(340,340),interpolation=cv2.INTER_AREA)
am=cv2.resize(a[...,0],(340,340),interpolation=cv2.INTER_AREA)[...,None]
out=base.copy(); out[580:920,80:420]=(small*(am>0.002)+base[580:920,80:420]*(am<=0.002)).astype(np.uint8)
# --- money trail v6: one smooth rise from the son's phone onto the top of grandma's phone ---
v3=base
# 2. erase old bills 2+3 and old strands: smooth wall surface + edge-matched correction
phone=np.zeros(out.shape[:2],np.uint8)
cv2.fillPoly(phone,[np.int32([[580,458],[590,450],[650,455],[668,620],[603,640],[598,560]])],255)
poly=np.int32([[398,640],[360,640],[338,590],[352,545],[400,522],[455,494],[515,478],[600,478],[600,560],[570,575],[510,580],[470,610],[445,645],[425,655]])
mask=np.zeros(out.shape[:2],np.uint8); cv2.fillPoly(mask,[poly],255)
mask[phone>0]=0
bill1=np.zeros_like(mask); cv2.fillPoly(bill1,[np.int32([[316,652],[385,604],[411,627],[344,686]])],255)
Y=np.arange(1254)[:,None]; X=np.arange(1254)[None,:]
sofa=(Y>605+np.clip(430-X,0,40)*0.5)&(X>=400)
tablet=(Y>622)&(X<420)
mask[tablet]=0
wm=(mask>0)&~sofa
ring=(cv2.dilate(mask,np.ones((31,31),np.uint8))>0)&(mask==0)&(phone==0)&~sofa&~tablet&(bill1==0)
yy,xx=np.nonzero(ring); P=out[yy,xx].astype(np.float32)
def feats(x,y):
    u=(x-470)/120.; v=(y-550)/90.
    return np.stack([u**i*v**j for i in range(4) for j in range(4-i)],1)
A=feats(xx,yy); w_=np.ones(len(P))
for it in range(10):
    coef=np.linalg.lstsq(A*w_[:,None],P*w_[:,None],rcond=None)[0]
    res_=np.abs(A@coef-P).max(1); w_=1/(1+(res_/5)**2)
# harmonic fill: smooth interpolation from the surrounding wall, nothing extrapolated
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve
known=cv2.GaussianBlur(out,(0,0),2.5).astype(np.float64)
plant=(Y<492)&(X>478)
usable=(mask==0)&(phone==0)&~sofa&~tablet&(bill1==0)&~plant
uy,ux=np.nonzero(wm); idx=-np.ones(out.shape[:2],int); idx[uy,ux]=np.arange(len(uy))
rows=[];cols=[];vals=[];rhs=np.zeros((len(uy),3)); diag=np.zeros(len(uy))
for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
    ny,nx=uy+dy,ux+dx; j=idx[ny,nx]; inner=j>=0; bound=~inner&usable[ny,nx]
    rows+=list(np.nonzero(inner)[0]); cols+=list(j[inner]); vals+=[-1]*int(inner.sum())
    diag+=inner+bound; rhs[bound]+=known[ny[bound],nx[bound]]
n=len(uy)
Lm=sp.csr_matrix((vals+list(diag+1e-6),(rows+list(range(n)),cols+list(range(n)))),shape=(n,n))
rhs+=1e-6*np.median(P,axis=0)
sol=np.stack([spsolve(Lm,rhs[:,i]) for i in range(3)],1)
grain=cv2.GaussianBlur(np.random.default_rng(3).normal(0,2.0,out.shape[:2]).astype(np.float32),(0,0),0.6)
fill=out.astype(np.float32)
fill[uy,ux]=np.clip(sol+grain[uy,ux][:,None],0,255)
ly,lx=np.nonzero((mask>0)&sofa)
fill[ly,lx]=out[np.minimum(ly+4,1253),lx+55]
al=cv2.GaussianBlur(mask,(0,0),6).astype(np.float32)/255
al*=1-cv2.GaussianBlur(phone,(0,0),0.8).astype(np.float32)/255; al=al[...,None]
out=np.clip(fill*al+out*(1-al),0,255).astype(np.uint8)
# repaint the phone's back where the old glow hit it: smooth dark face, crisp edge, thumb stays in front
K4=4
pm=np.zeros((1254*K4,1254*K4),np.uint8)
cv2.fillPoly(pm,[(np.float32([[579.5,466],[640,466],[650,560],[594.5,560],[590,532],[584,496]])*K4).astype(np.int32)],255,cv2.LINE_AA)
pm=cv2.resize(pm,(1254,1254),interpolation=cv2.INTER_AREA).astype(np.float32)/255
top=cv2.GaussianBlur(v3[464:467,570:660],(0,0),2)[1].astype(np.float32)
dark=np.float32([24,30,42])
face=out.astype(np.float32)
for y in range(466,561):
    t=min(1,(y-466)/55.); t=t*t*(3-2*t)
    face[y,570:660]=top*(1-t)+dark*t
b_,g_,r_=[v3[...,i].astype(int) for i in range(3)]
skin=((r_>120)&(r_-g_>35)&(Y>542)).astype(np.uint8)*255
skin=cv2.GaussianBlur(cv2.morphologyEx(skin,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)),(0,0),0.8).astype(np.float32)/255
fade=np.clip((Y-466)/8.,0,1)
al_=(pm*(1-skin)*fade)[...,None]
out=(face*al_+out*(1-al_)).astype(np.uint8)
rim=out.copy()
cv2.polylines(rim,[(np.float32([[579.5,468],[584,496],[590,532],[593.5,550]])*16).astype(np.int32)],False,(95,110,135),1,cv2.LINE_AA,4)
out=(rim*(1-skin[...,None])+out*skin[...,None]).astype(np.uint8)
# 3. bills 2 and 3 moved onto the new path
def place(img,quad,center,rot):
    q=np.float32(quad); m_=np.zeros(img.shape[:2],np.uint8); cv2.fillPoly(m_,[np.int32(q)],255)
    m_=cv2.dilate(m_,np.ones((3,3),np.uint8))
    cc=q.mean(0); M=cv2.getRotationMatrix2D((float(cc[0]),float(cc[1])),rot,1.0); M[:,2]+=np.float32(center)-cc
    wi=cv2.warpAffine(v3,M,(1254,1254),flags=cv2.INTER_CUBIC)
    wm=cv2.GaussianBlur(cv2.warpAffine(m_,M,(1254,1254)),(0,0),0.7).astype(np.float32)[...,None]/255
    return (wi*wm+img*(1-wm)).astype(np.uint8)
def bez(p,n=400):
    t=np.linspace(0,1,n)[:,None]; p=np.float32(p)
    return (1-t)**3*p[0]+3*(1-t)**2*t*p[1]+3*(1-t)*t**2*p[2]+t**3*p[3]
main=[(397,631),(455,556),(528,450),(610,456)]
second=[(384,622),(440,540),(520,440),(608,455)]
K=3
core=np.zeros((1254*K,1254*K),np.uint8); halo=core.copy()
for pts,th,h in ((main,8,24),(second,4,12)):
    b=(bez(pts)*K).astype(np.int32)
    cv2.polylines(core,[b],False,255,th,cv2.LINE_AA); cv2.polylines(halo,[b],False,255,h,cv2.LINE_AA)
E=(609*K,455*K)
cv2.circle(core,E,11,255,-1,cv2.LINE_AA); cv2.circle(halo,E,34,255,-1,cv2.LINE_AA)
for ang,L in ((-90,34),(-45,26),(-135,26),(0,30)):
    a_=np.radians(ang); cv2.line(core,E,(int(E[0]+L*np.cos(a_)),int(E[1]+L*np.sin(a_))),230,2,cv2.LINE_AA)
rng=np.random.default_rng(7)
for p in bez(main,110)[:-6]:
    q=((p+rng.normal(0,8,2))*K).astype(int); cv2.circle(core,(int(q[0]),int(q[1])),int(rng.integers(1,4)),int(rng.integers(110,240)),-1,cv2.LINE_AA)
lay=np.zeros((1254,1254,3),np.float32)
for mk,sig,col,k in ((halo,18,(30,150,255),0.85),(core,5,(60,190,255),1.0),(core,1.2,(190,240,255),1.0)):
    g=cv2.resize(cv2.GaussianBlur(mk,(0,0),sig),(1254,1254),interpolation=cv2.INTER_AREA)
    lay+=g.astype(np.float32)[...,None]/255*np.float32(col)*k
lay=np.clip(lay,0,255)
out=(255-(255-out.astype(np.float32))*(255-lay)/255).astype(np.uint8)
out=place(out,[(386,572),(458,531),(485,558),(410,608)],(448,560),9)
out=place(out,[(318,653),(384,607),(409,626),(344,684)],(363.8,642.5),0)
out=place(out,[(488,509),(563,503),(579,525),(499,548)],(521,489),15)
cv2.imwrite('source/photo_remit_coffee_call_v6.png',out)
cv2.imwrite('/tmp/z6.png',cv2.resize(out[400:700,280:660],None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC))
