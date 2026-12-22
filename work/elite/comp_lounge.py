# Stitch the ChatGPT scene tiles, then place the exact World Elite card art (true ratio) over the generated card, with wall shadow and sleeve in front
import cv2,numpy as np,glob,os
R='/tmp/claude-tool-results/*/'
T=['1797937064126-lthift','1797937064127-7wnz7a','1797937064127-78vhvv','1797937064128-ha75vx']
if glob.glob(R+'*'+T[0]+'*'):
    S=np.zeros((1254,1254,3),np.uint8)
    for t,(x,y) in zip(T,[(0,0),(626,0),(0,626),(626,626)]):
        S[y:y+628,x:x+628]=cv2.imread(glob.glob(R+'*'+t+'*')[0])
    cv2.imwrite('work/elite/scene_raw.png',S)
S=cv2.imread('work/elite/scene_raw.png')
N=1654;k=N/1254
B=cv2.resize(S,(N,N),interpolation=cv2.INTER_LANCZOS4)
B=cv2.addWeighted(B,1.12,cv2.GaussianBlur(B,(0,0),1.3),-.12,0)
C=cv2.imread('source/elite_card.png')[2:-2,2:-2,:3];h,w=C.shape[:2]
x0,y0,x1=93.2,331.2,698.8;y1=y0+(x1-x0)*h/w
X0,Y0,X1,Y1=[round(v*k) for v in (x0,y0,x1,y1)];cw,ch=X1-X0,Y1-Y0;print('card',cw,ch,cw/ch,'bottom',y1)
c=cv2.resize(C,(cw,ch),interpolation=cv2.INTER_AREA if cw<w else cv2.INTER_LANCZOS4)
s=4;r=int(.034*cw*s);m=np.zeros((ch*s,cw*s),np.uint8)
cv2.rectangle(m,(r,0),(cw*s-r,ch*s),255,-1);cv2.rectangle(m,(0,r),(cw*s,ch*s-r),255,-1)
for a in (r,cw*s-r-1):
    for b in (r,ch*s-r-1): cv2.circle(m,(a,b),r,255,-1)
m=cv2.resize(m,(cw,ch),interpolation=cv2.INTER_AREA).astype(np.float32)/255
M=np.zeros((N,N),np.float32);M[Y0:Y1,X0:X1]=m
full=np.zeros_like(B);full[Y0:Y1,X0:X1]=c
# sleeve / arm in front (cream shirt near the card's lower right corner)
hsv=cv2.cvtColor(B,cv2.COLOR_BGR2HSV)
sl=((hsv[...,1]<110)&(hsv[...,2]>120)).astype(np.uint8);sl[:, :int(693*k)]=0;sl[:int(600*k)]=0
sl=cv2.morphologyEx(sl,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8));sl=cv2.GaussianBlur(sl.astype(np.float32),(0,0),.8)
# soft wall shadow, down-right, kept off the man and seats
sh=np.roll(cv2.GaussianBlur(M,(0,0),9),(9,4),(0,1))*.42+np.roll(cv2.GaussianBlur(M,(0,0),3),(3,1),(0,1))*.25
wall=((hsv[...,0]>18)&(hsv[...,0]<28)&(hsv[...,1]>200)&(hsv[...,2]>205)).astype(np.float32);wall=cv2.GaussianBlur(cv2.morphologyEx(wall,cv2.MORPH_OPEN,np.ones((3,3))),(0,0),1)
sh=np.clip(sh,0,1)*np.maximum(wall,(M>0))*(1-sl)
out=B.astype(np.float32);out=out*(1-sh[...,None])+np.float32([4,70,125])*sh[...,None]
a=(M*(1-sl))[...,None];out=out*(1-a)+full*a
cv2.imwrite('source/photo_elite_lounge.png',out.clip(0,255).astype(np.uint8))
