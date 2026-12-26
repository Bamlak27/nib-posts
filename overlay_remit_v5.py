# coffee-call v5: model face back into the tablet + money trail lands on the TOP edge of grandma's phone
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
# --- money trail: work on a 3x crop around grandma's phone ---
x0,y0=300,360
c=cv2.resize(out[y0:y0+360,x0:x0+360],(1080,1080),interpolation=cv2.INTER_CUBIC); orig=c.copy()
phone=np.zeros((1080,1080),np.uint8)
cv2.fillPoly(phone,[np.int32([[846,300],[862,284],[1022,297],[1040,318],[1075,640],[905,700],[885,600]])],255)
zone=np.zeros_like(phone); cv2.fillPoly(zone,[np.int32([[826,425],[885,432],[950,455],[950,525],[880,535],[826,512]])],255)
# repaint the old trail end: wall left of the phone, the phone's own dark gradient inside it
edge=lambda y: 838+(y-300)*0.177
Y0,Y1=398,540
zone=np.zeros((1080,1080),np.uint8); cv2.fillPoly(zone,[np.int32([[830,425],[edge(425),425],[edge(532),532],[828,512]])],255)
wall=cv2.inpaint(c,cv2.bitwise_or(zone,cv2.dilate(zone,np.ones((7,7),np.uint8))),9,cv2.INPAINT_TELEA)
al=cv2.GaussianBlur(zone,(0,0),2).astype(np.float32)[...,None]/255
c=(wall*al+c*(1-al)).astype(np.uint8)
for y in range(Y0+1,Y1):
    t=(y-Y0)/(Y1-Y0)
    for d in range(1,150):
        v=(1-t)*orig[Y0,int(edge(Y0))+d].astype(np.float32)+t*orig[Y1,int(edge(Y1))+d]
        f=1.0 if d<115 else (150-d)/35
        x=int(edge(y))+d; c[y,x]=(v*f+c[y,x]*(1-f)).astype(np.uint8)
def bez(p,n=300):
    t=np.linspace(0,1,n)[:,None]; p=np.float32(p)
    return ((1-t)**3*p[0]+3*(1-t)**2*t*p[1]+3*(1-t)*t**2*p[2]+t**3*p[3]).astype(np.int32)
core=np.zeros((1080,1080),np.uint8); halo=np.zeros_like(core)
for pts,th in (([(815,462),(838,250),(918,130),(928,290)],9),([(792,444),(805,262),(892,158),(925,290)],5)):
    cv2.polylines(core,[bez(pts)],False,255,th,cv2.LINE_AA); cv2.polylines(halo,[bez(pts)],False,255,th*3,cv2.LINE_AA)
cv2.circle(core,(928,291),13,255,-1,cv2.LINE_AA); cv2.circle(halo,(928,291),38,255,-1,cv2.LINE_AA)
for ang,L in ((-90,48),(-35,40),(-145,40),(0,28),(180,28)):
    r=np.radians(ang); cv2.line(core,(928,291),(int(928+L*np.cos(r)),int(291+L*np.sin(r))),255,3,cv2.LINE_AA)
rng=np.random.default_rng(7)
pts=bez([(815,462),(838,250),(918,130),(928,290)],90)
for p in pts:
    q=(p+rng.normal(0,22,2)).astype(int); cv2.circle(core,(int(q[0]),int(q[1])),int(rng.integers(1,4)),int(rng.integers(120,255)),-1,cv2.LINE_AA)
lay=np.zeros((1080,1080,3),np.float32)
for mk,sig,col,k in ((halo,18,(30,150,255),0.85),(core,5,(60,190,255),1.0),(core,1.2,(190,240,255),1.0)):
    lay+=cv2.GaussianBlur(mk,(0,0),sig).astype(np.float32)[...,None]/255*np.float32(col)*k
lay=np.clip(lay,0,255)
c=(255-(255-c.astype(np.float32))*(255-lay)/255).astype(np.uint8)
res=cv2.resize(c,(360,360),interpolation=cv2.INTER_AREA)
diff=(cv2.GaussianBlur(cv2.absdiff(c,orig).max(axis=2),(0,0),3)>3)
dm=cv2.resize(diff.astype(np.float32),(360,360),interpolation=cv2.INTER_AREA)[...,None]
out[y0:y0+360,x0:x0+360]=np.where(dm>0,res,out[y0:y0+360,x0:x0+360])
cv2.imwrite('source/photo_remit_coffee_call_v5.png',out)
cv2.imwrite('/tmp/trail.png',c)
