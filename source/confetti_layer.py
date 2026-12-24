# sharp metallic foil confetti (matches the director's reference): cascade from top-right, no blur
import numpy as np, cv2, random
random.seed(5); rng=np.random.default_rng(5)
S=1654/1254; K=4
L=np.zeros((1654,1654,4),np.float32)
# BGR dark -> light gold
RAMP=np.array([(5,55,105),(0,105,185),(0,155,232),(20,198,255),(95,228,255),(205,248,255)],np.float32)
def col(t): 
    t=min(max(t,0),1)*(len(RAMP)-1); i=min(int(t),len(RAMP)-2); return RAMP[i]+(RAMP[i+1]-RAMP[i])*(t-i)
def piece(cx,cy,w,h):
    a=random.uniform(0,np.pi); fx=random.uniform(.35,1)   # foreshortening as it tumbles
    R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
    sk=random.uniform(-.25,.25)
    base=np.array([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)])
    base[:,0]+=base[:,1]*sk; base[:,1]*=fx
    base+=rng.uniform(-.06,.06,(4,2))*h
    P=base@R.T*S*K
    mn=np.floor(P.min(0))-K; size=(np.ceil((P.max(0)-mn+K)/K)*K).astype(int)
    m=np.zeros((size[1],size[0]),np.uint8)
    cv2.fillPoly(m,[np.round(P-mn).astype(np.int32)],255)
    # shading: two-tone crease plus a hot glint along the foil
    yy,xx=np.mgrid[0:size[1],0:size[0]].astype(np.float32)
    g=((xx+mn[0])*R[0,0]+(yy+mn[1])*R[1,0])/(w*S*K)   # -0.5..0.5 along length
    t0=random.choice([.18,.32,.45,.55,.66,.76]); crease=random.uniform(-.25,.25)
    t=t0+g*random.uniform(-.5,.5)+np.where(g>crease,random.uniform(.08,.28),0)
    t+=np.exp(-((g-random.uniform(-.4,.4))/.09)**2)*random.uniform(0,.35)
    t=np.clip(t+rng.normal(0,.025,t.shape),0,1)*(len(RAMP)-1)
    i=np.minimum(t.astype(int),len(RAMP)-2); c=RAMP[i]+(RAMP[i+1]-RAMP[i])*(t-i)[...,None]
    al=m.astype(np.float32)/255
    prem=cv2.resize(c*al[...,None],(size[0]//K,size[1]//K),interpolation=cv2.INTER_AREA)/255
    al=cv2.resize(al,(size[0]//K,size[1]//K),interpolation=cv2.INTER_AREA)[...,None]
    x0=int(round(cx*S+mn[0]/K)); y0=int(round(cy*S+mn[1]/K)); hh,ww=al.shape[:2]
    a0,b0=max(x0,0),max(y0,0); a1,b1=min(x0+ww,1654),min(y0+hh,1654)
    if a1<=a0 or b1<=b0: return
    sc=prem[b0-y0:b1-y0,a0-x0:a1-x0]; sa=al[b0-y0:b1-y0,a0-x0:a1-x0]
    d=L[b0:b1,a0:a1]; d[...,:3]=sc+d[...,:3]*(1-sa); d[...,3:]=sa+d[...,3:]*(1-sa)
# logos, headline and phone stay clear (1254 grid)
keep=[(40,25,345,120),(950,25,1215,125),(50,190,330,640),(320,280,715,610),(725,200,1050,1000)]
def free(x,y,m): return not any(a-m<x<c+m and b-m<y<d+m for a,b,c,d in keep)
def scatter(n,pos,smin,smax):
    k=0
    while k<n:
        x,y=pos()
        if not(-10<x<1264 and -10<y<930) or not free(x,y,12): continue
        k+=1; w=random.uniform(smin,smax)
        piece(x,y,w,w*random.uniform(.42,.68))
# dense mass in the top-right corner, thinning down and left
scatter(520,lambda:(1254-abs(random.gauss(0,210)),abs(random.gauss(0,150))),9,23)
scatter(260,lambda:(1254-random.expovariate(1/330),random.expovariate(1/240)),8,21)
scatter(120,lambda:(random.uniform(330,1254),random.uniform(0,760)),7,17)
scatter(22,lambda:(random.uniform(30,720),random.uniform(0,230)),7,13)
rgb=L[...,:3]/np.maximum(L[...,3:],1e-3)
cv2.imwrite('confetti_layer.png',np.round(np.dstack([np.clip(rgb,0,1),L[...,3]])*255).astype(np.uint8))
