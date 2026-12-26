# coffee-call v9: short wide cups, hand wrapped round the cup, flowing ribbon trail from the tablet's corner
import cv2,numpy as np
N=1254; F=np.float32
b=cv2.imread('source/photo_remit_coffee_call_v8_clean.png')
def place(fn,x,y,s):
    M=F([[s/418,0,x],[0,s/418,y]]); g=cv2.imread(fn)
    return cv2.warpAffine(g,M,(N,N),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),cv2.warpAffine(np.full((418,418),1,np.uint8),M,(N,N))
def match(W,ok,changed):   # low-frequency colour match to the approved scene, ignoring the changed area
    w=(ok.astype(F))*(1-changed); d=(b.astype(F)-W)*w[...,None]
    num=cv2.GaussianBlur(d,(0,0),22); den=cv2.GaussianBlur(w,(0,0),22)[...,None]+1e-3
    return np.clip(W+num/den,0,255).astype(np.uint8)
def rect(x0,y0,x1,y1,s):
    m=np.zeros((N,N),np.uint8); m[y0:y1,x0:x1]=255; return cv2.GaussianBlur(m,(0,0),s).astype(F)/255
def comp(a,c,m): m=m[...,None]; return (c*m+a*(1-m)).astype(np.uint8)
H,hk=place('source/coffee_hand_patch.png',430,430,370); T,tk=place('source/coffee_tray_patch.png',740,810,400)
H=match(H,hk,(rect(470,475,690,800,.1)>.5).astype(F)); T=match(T,tk,(rect(765,945,1088,1070,.1)>.5).astype(F))
out=comp(b,T,rect(766,948,1084,1068,3))
# hand: patch background and hand above the wrist
sm=lambda v,a,c:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(c-a),0,1))
yy,xx=np.mgrid[0:N,0:N].astype(F)
# bend the wrist so it meets her existing forearm
s=sm(yy,600,650); L=529.; R=585.; tL=L-26*s; tR=R-18*s
mx=np.where(xx<tL,xx-(tL-L),np.where(xx>tR,xx-(tR-R),L+(xx-tL)*(R-L)/(tR-tL))).astype(F)
Hw=cv2.remap(H,mx,yy,cv2.INTER_CUBIC)
arm=np.zeros((N,N),np.uint8)
cv2.fillPoly(arm,[np.int32([(516,592),(521,602),(526,611),(529,620),(529,640),(528,672),(586,672),(585,650),(585,636),(588,626),(594,617),(606,611),(614,606),(616,592)])],255)
arm=cv2.remap(cv2.GaussianBlur(arm,(0,0),1.0),mx,yy,cv2.INTER_LINEAR).astype(F)/255
up=rect(478,478,684,1000,5)*(1-sm(yy,604,620))
left=rect(478,560,535,1000,4)*(1-sm(yy,636,648))
out=comp(out,H,np.maximum(up,left))
out=comp(out,Hw,arm*sm(yy,592,600)*(1-sm(yy,638,656)))
cv2.imwrite('source/photo_remit_coffee_call_v9_clean.png',out)
base2=out
# lit transaction screen on her phone (same as v8)
src8=open('overlay_coffee_v8.py').read(); exec(src8[src8.index('ui=cv2.imread'):src8.index('P=np.float32')])
# --- ribbon trail ---
K=3
C=F([(396,652),(430,704),(498,716),(562,664),(640,640),(722,682),(766,772),(728,868),(738,956),(708,1036)])
Q=np.vstack([2*C[0]-C[1],C,2*C[-1]-C[-2]]); pts=[]
for i in range(1,len(Q)-2):
    t=np.linspace(0,1,120,endpoint=False)[:,None]; p0,p1,p2,p3=Q[i-1:i+3]
    pts.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t**2+(-p0+3*p1-3*p2+p3)*t**3))
pts=np.vstack(pts+[C[-1:]]); 
k=np.ones(61)/61; pad=np.pad(pts,((30,30),(0,0)),'edge'); sp=np.stack([np.convolve(pad[:,j],k,'valid') for j in(0,1)],1)
w=np.clip(np.minimum(np.arange(len(pts)),np.arange(len(pts))[::-1])/60,0,1)[:,None]; pts=sp*w+pts*(1-w)
d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]; ts=np.linspace(0,1,900)
pts=np.stack([np.interp(ts*d[-1],d,pts[:,j]) for j in(0,1)],1); at=lambda t:F([np.interp(t,ts,pts[:,j]) for j in(0,1)])
nor=np.gradient(pts,axis=0); nor/=np.linalg.norm(nor,axis=1)[:,None]; nor=np.stack([-nor[:,1],nor[:,0]],1)
env=(np.clip(ts/.10,0,1)**.7)*(3.5+22*(1-ts)**.7)*np.clip((1-ts)/.10,0.12,1)
tw=np.cos(2*np.pi*1.55*ts+.5); 
body=np.zeros((N*K,N*K),np.uint8); core=body.copy()
edge=lambda f:((pts+nor*(env*f)[:,None])*K)
e1,e2=edge(tw),edge(-tw)
for i in range(len(ts)-1):
    q=np.int32([e1[i],e1[i+1],e2[i+1],e2[i]]); cv2.fillConvexPoly(body,cv2.convexHull(q),int(150+60*abs(tw[i])),cv2.LINE_AA)
def line(P2,wd,val):
    for i in range(len(ts)-1): cv2.line(core,tuple(np.int32(P2[i])),tuple(np.int32(P2[i+1])),int(val[i]),max(1,int(wd[i]*K)),cv2.LINE_AA)
line(e1,1.8+2.2*(1-ts),np.full(900,250)); line(e2,1.5+1.5*(1-ts),np.full(900,235))
line(edge(.45*tw),.7+.6*(1-ts),np.full(900,130)); line(edge(-.4*tw),.6+.5*(1-ts),np.full(900,110))
line(edge(1.5*np.sin(2*np.pi*1.2*ts+.4)),.8+.5*(1-ts),150*(1-ts)**.4+20)
rng=np.random.default_rng(7)
for t in rng.random(34):
    p=at(t)+rng.normal(0,15*(1-t)+5,2); cv2.circle(core,tuple(np.int32(p*K)),int(rng.integers(2,5)),int(rng.integers(120,230)),-1,cv2.LINE_AA)
dn1=lambda m,sg:cv2.resize(cv2.GaussianBlur(m,(0,0),sg) if sg else m,(N,N),interpolation=cv2.INTER_AREA).astype(F)[...,None]/255
im=base2.astype(F)
g=np.clip(dn1(body,22)*.75,0,.55); im=im*(1-g)+F((8,72,150))*g
a=dn1(body,1.5)*.95; im=im*(1-a)+F((60,196,255))*a
im=255-(255-im)*(255-np.clip((dn1(core,14)*1.5+dn1(core,5)*.8)*F((70,175,250)),0,255))/255
a=np.clip(dn1(core,1.2)*1.05,0,1); im=im*(1-a)+F((205,246,255))*a
# soft light where it leaves the tablet's corner
gl0=np.zeros((N,N),np.uint8); cv2.circle(gl0,(396,652),9,255,-1); gl0=cv2.GaussianBlur(gl0,(0,0),9).astype(F)[...,None]/255
im=255-(255-im)*(1-gl0*F((120,205,255))/255*.95)
out=im.clip(0,255).astype(np.uint8)
# dollar notes, gently waving with the ribbon
src=cv2.imread('source/photo_remit_coffee_call_v3.png'); W_,H_=300,136; mg=26
note=cv2.warpPerspective(src,cv2.getPerspectiveTransform(F([(386,572),(458,531),(485,558),(410,608)]),F([(0,0),(W_,0),(W_,H_),(0,H_)])),(W_,H_),flags=cv2.INTER_CUBIC)
def wave(ph,amp=15):
    Y,X=np.mgrid[0:H_+2*mg,0:W_].astype(F); th=2*np.pi*X/W_*.95+ph; my=Y-mg-amp*np.sin(th)
    n=cv2.remap(note,X,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(F)*(1+.16*np.cos(th))[...,None]
    m=np.clip(np.minimum(my+.5,H_-.5-my),0,1); return n.clip(0,255).astype(np.uint8),(m*255).astype(np.uint8)
for t,wd,ph,tl in ((.215,86,.3,0),(.43,86,2.6,0),(.655,80,.6,0)):
    n,m=wave(ph); c=at(t); v=at(t+.02)-at(t-.02); an=np.radians(np.degrees(np.arctan2(v[1],v[0]))*.85+tl)
    B=4; r=F([[np.cos(an),-np.sin(an)],[np.sin(an),np.cos(an)]])*wd/W_*B; M=np.hstack([r,(c*B-r@F((W_/2,H_/2+mg)))[:,None]])
    f=lambda z:cv2.resize(cv2.warpAffine(z,M,(N*B,N*B),flags=cv2.INTER_LINEAR),(N,N),interpolation=cv2.INTER_AREA)
    ma=f(m); pre=f((n.astype(F)*(m[...,None]/255.)).astype(np.uint8)).astype(F)
    sh=np.roll(cv2.GaussianBlur(ma,(0,0),5),(5,2),(0,1)).astype(F)[...,None]/255*.35; o=out*(1-sh)+F((10,50,95))*sh
    out=(pre+o*(1-ma.astype(F)[...,None]/255)).clip(0,255).astype(np.uint8)
cv2.imwrite('source/photo_remit_coffee_call_v9.png',out)
