# compose a layer of the photographed foil confetti, bursting from the phone
import numpy as np, cv2, random, math, glob
random.seed(11)
S=1654/1254
sp=[cv2.imread(f,cv2.IMREAD_UNCHANGED) for i,f in enumerate(sorted(glob.glob('confetti/*.png'))) if i not in (0,6,39)]
def tone(r,kind):
    g=cv2.cvtColor(r[...,:3],cv2.COLOR_BGR2GRAY).astype(np.float32)
    g=np.clip((g-g[r[...,3]>128].mean())*1.55+128,0,255)/255
    stops={'gold':[(0,70,125),(19,185,253),(170,238,255)],'brown':[(10,30,62),(29,72,129),(105,168,224)],'cream':[(120,190,225),(215,238,252),(255,255,255)]}[kind]
    xs=[0,.5,1]
    out=np.dstack([np.interp(g,xs,[s[c] for s in stops]) for c in range(3)])
    return np.dstack([out,r[...,3]]).astype(np.uint8)
L=np.zeros((1654,1654,4),np.float32)
def put(r,x,y):
    h,w=r.shape[:2];x0,y0=int(x-w/2),int(y-h/2)
    a0,b0=max(x0,0),max(y0,0);a1,b1=min(x0+w,1654),min(y0+h,1654)
    if a1<=a0 or b1<=b0:return
    s=r[b0-y0:b1-y0,a0-x0:a1-x0].astype(np.float32)/255
    d=L[b0:b1,a0:a1];al=s[...,3:]
    d[...,:3]=s[...,:3]*al+d[...,:3]*(1-al);d[...,3:]=al+d[...,3:]*(1-al)
# logos, headline and phone body stay clear (1254 grid)
keep=[(30,20,500,200),(870,20,1254,135),(50,190,345,640),(345,280,715,610),(725,210,1055,870)]
def free(x,y,m): return not any(a-m<x<c+m and b-m<y<d+m for a,b,c,d in keep)
def burst(n,smin,smax,blur,rmin,rmax):
    k=0
    while k<n:
        ang=random.uniform(-math.pi-.15,.3); r=random.uniform(rmin,rmax)
        x=890+math.cos(ang)*r*1.1; y=450+math.sin(ang)*r*.8
        s=random.uniform(smin,smax)
        if not(0<x<1254 and 0<y<930) or not free(x,y,8*s): continue
        k+=1
        q=tone(random.choice(sp),random.choices(['gold','brown','cream'],[7.5,1,1.2])[0])
        big=cv2.resize(q,None,fx=s,fy=s,interpolation=cv2.INTER_LANCZOS4)
        h,w=big.shape[:2];D=int(math.hypot(w,h))+12
        pad=np.zeros((D,D,4),np.uint8);pad[(D-h)//2:(D-h)//2+h,(D-w)//2:(D-w)//2+w]=big
        pad=cv2.warpAffine(pad,cv2.getRotationMatrix2D((D/2,D/2),random.uniform(0,360),1),(D,D),flags=cv2.INTER_CUBIC)
        if blur: pad=cv2.GaussianBlur(pad,(0,0),blur)
        put(pad,x*S,y*S)
burst(130,.7,1.15,0.7,120,720)
burst(85,1.3,2.1,0,180,700)
burst(9,2.8,3.8,2.2,330,760)
rgb=L[...,:3]/np.maximum(L[...,3:],1e-3)
cv2.imwrite('confetti_layer.png',np.dstack([np.clip(rgb,0,1),L[...,3]])*255)
