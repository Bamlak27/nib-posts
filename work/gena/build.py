# nib-gena scene: exact NIBtera homepage on the phone, then insert ground between friends and stick / drop the man below the logo
import cv2,numpy as np,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
im=cv2.imread('gena_raw2508.png');S=2508
# --- screen quad: bright component inside the black bezel
x0,y0,x1,y1=1450,670,1800,1250
r=im[y0:y1,x0:x1].astype(int);m=(r.max(2)>140).astype(np.uint8)
seed=(1640-x0,1000-y0)
n,l,s,_=cv2.connectedComponentsWithStats(m,connectivity=4);M=(l==l[seed[1],seed[0]]).astype(np.uint8)
M=cv2.morphologyEx(cv2.copyMakeBorder(M,40,40,40,40,cv2.BORDER_CONSTANT),cv2.MORPH_CLOSE,np.ones((31,31),np.uint8))[40:-40,40:-40]
ys,xs=np.nonzero(M);print('bbox',xs.min()+x0,xs.max()+x0,ys.min()+y0,ys.max()+y0,M.sum())
def robust(p):
    p=np.array(p,float)
    for _ in range(6):
        c=np.polyfit(p[:,0],p[:,1],1);e=np.abs(np.polyval(c,p[:,0])-p[:,1]);p=p[e<=max(1.5,np.percentile(e,85))]
    return c
yy=range(ys.min()+90,ys.max()-90);L=robust([(y,np.nonzero(M[y])[0][0]) for y in yy]);R=robust([(y,np.nonzero(M[y])[0][-1]+1) for y in yy])
xx=range(xs.min()+90,xs.max()-90);T=robust([(x,np.nonzero(M[:,x])[0][0]) for x in xx]);B=robust([(x,np.nonzero(M[:,x])[0][-1]+1) for x in xx])
def X(p,q):
    y=(q[0]*p[1]+q[1])/(1-q[0]*p[0]);return [p[0]*y+p[1]+x0,y+y0]
q=np.float32([X(L,T),X(R,T),X(R,B),X(L,B)]);print(q)
ui=cv2.imread('homepage.png')[:2430];H0,W=ui.shape[:2]
# aspect of the screen in the photo
w=(np.linalg.norm(q[1]-q[0])+np.linalg.norm(q[2]-q[3]))/2;h=(np.linalg.norm(q[3]-q[0])+np.linalg.norm(q[2]-q[1]))/2;print('screen aspect',h/w,'ui',H0/W)
ui=cv2.copyMakeBorder(ui[:2424],0,round(W*h/w)-2424,0,0,cv2.BORDER_REPLICATE) # nav colour fills the home-indicator strip, so the UI keeps its true proportions
K=3;e=2.0;c=q.mean(0);qq=q+np.sign(q-c)*e # tiny outset under the bezel edge
f=W/(w*K);ui=cv2.resize(ui,(round(w*K),round(h*K)),interpolation=cv2.INTER_AREA);H,W=ui.shape[:2]
A=cv2.getPerspectiveTransform(np.float32([[0,0],[W,0],[W,H],[0,H]]),(qq-[x0,y0]).astype(np.float32)*K)
sz=((x1-x0)*K,(y1-y0)*K)
w3=cv2.warpPerspective(ui,A,sz,flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
rad=int(W*.115);mk=np.zeros((H,W),np.uint8);cv2.rectangle(mk,(rad,0),(W-rad,H),255,-1);cv2.rectangle(mk,(0,rad),(W,H-rad),255,-1)
for cx,cy in((rad,rad),(W-rad-1,rad),(rad,H-rad-1),(W-rad-1,H-rad-1)):cv2.circle(mk,(cx,cy),rad,255,-1,cv2.LINE_AA)
a=cv2.warpPerspective(mk,A,sz,flags=cv2.INTER_LINEAR);o=(x1-x0,y1-y0)
w1=cv2.resize(w3,o,interpolation=cv2.INTER_AREA).astype(np.float32);a=cv2.resize(a,o,interpolation=cv2.INTER_AREA).astype(np.float32)/255
# front camera dot kept from the photo
cam=np.zeros_like(a);cv2.circle(cam,(1594-x0,711-y0),9,1,-1,cv2.LINE_AA)
a=(a*(1-cv2.GaussianBlur(cam,(0,0),1)))[...,None]
hsv=cv2.cvtColor(w1.clip(0,255).astype(np.uint8),cv2.COLOR_BGR2HSV).astype(np.float32);hsv[...,1]*=1.18;w1=cv2.cvtColor(hsv.clip(0,255).astype(np.uint8),cv2.COLOR_HSV2BGR).astype(np.float32)*1.02
im[y0:y1,x0:x1]=(w1*a+im[y0:y1,x0:x1]*(1-a)).clip(0,255).astype(np.uint8)
cv2.imwrite('/tmp/ph.png',im[660:1260,1400:1900])
# --- shift field (1254 grid): everything drops D except the friends; blurred grass/bushes absorb it
D=52.;Z=2.;Y,Xg=np.mgrid[0:S,0:S].astype(np.float32)/Z
def ss(t):t=np.clip(t,0,1);return t*t*(3-2*t)
def solve(Y,Xg):
    sy=Y.copy()
    for _ in range(25):
        right=ss((Xg-575)/330)*np.clip(sy/86,0,1);down=np.clip((sy-352)/100,0,1);down=ss(down)*.5+down*.5
        sy=np.maximum(Y-D*np.maximum(right,down+(1-down)*right),0)*.5+sy*.5
    return sy
sy=solve(Y,Xg);out=cv2.remap(im,Xg*Z,sy*Z,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
cv2.imwrite('../../source/photo_gena.png',out);cv2.imwrite('/tmp/v.jpg',cv2.resize(out,(1254,1254),interpolation=cv2.INTER_AREA))
