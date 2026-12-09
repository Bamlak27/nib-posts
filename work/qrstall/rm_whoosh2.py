import cv2,numpy as np
sc=cv2.imread('scene.png').astype(np.float32)
H,W=sc.shape[:2]
main=[(1254,444),(1200,447),(1140,459),(1080,480),(1030,502),(985,527),(940,565),(910,610),(895,655),(891,700),(893,750),(903,795),(915,815),(950,827),(967,855),(957,882),(925,902),(880,915),(825,927),(770,937),(720,947),(670,960),(620,972),(580,982),(562,988)]
left=[(412,1034),(380,1058),(350,1082),(334,1094)]
def densify(pl,step=2.0):
    pts=[];
    for a,b in zip(pl[:-1],pl[1:]):
        a=np.array(a,float);b=np.array(b,float);n=max(int(np.hypot(*(b-a))/step),1)
        for i in range(n): pts.append(a+(b-a)*i/n)
    pts.append(np.array(pl[-1],float));P=np.array(pts)
    # smooth path
    k=9;Ps=P.copy()
    for d in range(2):
        Ps[:,d]=np.convolve(np.pad(P[:,d],(k,k),mode='edge'),np.ones(2*k+1)/(2*k+1),mode='valid')
    return Ps
blur=cv2.GaussianBlur(sc,(0,0),2.0)
out=sc.copy()
acc=np.zeros((H,W),np.float32)
res=np.zeros_like(sc)
yy,xx=np.mgrid[0:H,0:W]
def process(pl,w):
    P=densify(pl)
    T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True)
    N=np.stack([-T[:,1],T[:,0]],1)
    # brute force: for each path point paint a small disc neighborhood; use nearest assignment
    best=np.full((H,W),1e9,np.float32);idx=np.zeros((H,W),np.int32)
    x0=int(max(P[:,0].min()-w-2,0));x1=int(min(P[:,0].max()+w+3,W));y0=int(max(P[:,1].min()-w-2,0));y1=int(min(P[:,1].max()+w+3,H))
    sub=(slice(y0,y1),slice(x0,x1))
    X=xx[sub].astype(np.float32);Y=yy[sub].astype(np.float32)
    bd=np.full(X.shape,1e9,np.float32);bi=np.zeros(X.shape,np.int32)
    for i,(p) in enumerate(P):
        d=(X-p[0])**2+(Y-p[1])**2
        m=d<bd;bd[m]=d[m];bi[m]=i
    d=np.sqrt(bd)
    s=((X-P[bi,0])*N[bi,0]+(Y-P[bi,1])*N[bi,1])
    inside=d<=w
    # side samples
    off=w+3
    def samp(sign):
        sx=np.clip(P[bi,0]+sign*off*N[bi,0],0,W-1).astype(np.float32);sy=np.clip(P[bi,1]+sign*off*N[bi,1],0,H-1).astype(np.float32)
        return cv2.remap(blur,sx,sy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    A=samp(-1);B=samp(1)
    t=np.clip((s+off)/(2*off),0,1)[...,None]
    fill=A*(1-t)+B*t
    alpha=np.clip((w-d)/6.0,0,1)
    alpha=alpha*inside
    return sub,fill,alpha
for pl,w in ((main,27),(left,24)):
    sub,fill,alpha=process(pl,w)
    a=alpha[...,None]
    # add faint grain
    fill=fill+np.random.RandomState(1).normal(0,1.6,fill.shape).astype(np.float32)
    out[sub]=out[sub]*(1-a)+fill*a
cv2.imwrite('scene_nowhoosh2.png',out.clip(0,255).astype(np.uint8))
o=out.clip(0,255).astype(np.uint8)
cv2.imwrite('c_loop2.png',cv2.resize(o[780:1110,330:1000],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC))
cv2.imwrite('c_right2.png',cv2.resize(o[420:720,860:1254],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC))
