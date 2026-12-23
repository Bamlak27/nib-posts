import cv2,numpy as np,re
from pymatting import estimate_alpha_cf,estimate_foreground_ml
src=open('mkid.py').read()
K=2
P=re.search(r"P='([^']+)'",src).group(1)
card0=cv2.imread('id_ref.jpg'); h0,w0=card0.shape[:2]
# 1. erase the sample man and rebuild the security pattern behind him
man=np.zeros((h0,w0),np.uint8)
cv2.fillPoly(man,[np.array([(98,120),(140,105),(320,105),(352,160),(355,300),(335,380),(405,480),(410,520),(68,520),(75,440),(95,360),(90,250),(95,170)])],255)
man=cv2.dilate(man,np.ones((15,15),np.uint8))
man[:103]=0; man[:,397:]=0
c=card0.astype(np.float32); ok=(man==0).astype(np.float32)[...,None]; ok[:105]=0
man[:103]=0; man[:,397:]=0
def nb(s): return cv2.GaussianBlur(c*ok,(0,0),s)/(cv2.GaussianBlur(ok,(0,0),s)[...,None]+1e-6)
t=np.clip(cv2.GaussianBlur(ok,(0,0),28)[...,None]*5,0,1)
low=nb(28)*t+nb(90)*(1-t)
patch=card0[135:335,6:86].astype(np.float32)
hi=patch-cv2.GaussianBlur(patch,(0,0),5)
row=np.hstack([hi,hi[:,::-1]]); tile=np.vstack([row,row[::-1]])
tex=np.tile(tile,(h0//tile.shape[0]+1,w0//tile.shape[1]+1,1))[:h0,:w0]
fill=np.clip(low+tex,0,255)
m=cv2.GaussianBlur(man.astype(np.float32)/255,(0,0),3)[...,None]
m=np.maximum(m,(man>0)[...,None].astype(np.float32))
clean=(c*(1-m)+fill*m).astype(np.uint8)
cv2.imwrite('id_clean.png',clean)
# 2. cut the woman out of her white background
p=cv2.cvtColor(cv2.imread(P),cv2.COLOR_BGR2GRAY)[:1106,:830]
white=(p>=249).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(white,8)
bg=np.zeros_like(white)
for i in range(1,n):
    x,y,w,h,a=st[i]
    if x==0 or y==0 or x+w==830 or (a>12 and not(200<x<620 and 200<y<800)): bg[lab==i]=1
tri=np.full(p.shape,0.5)
tri[cv2.erode((1-bg),np.ones((13,13),np.uint8))>0]=1
tri[cv2.erode(bg,np.ones((5,5),np.uint8))>0]=0
rgb=np.dstack([p]*3)/255.0
a=estimate_alpha_cf(rgb,tri)
F=estimate_foreground_ml(rgb,a)[...,0]
F=np.clip(F,0,1)**0.82*255
# 3. composite on the cleaned card, same size and place as before
card=cv2.resize(clean,None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC).astype(np.float32)
H,W=card.shape[:2]
bx0,by0,bx1,by1=[v*K for v in (78,112,372,560)]
s=(bx1-bx0)/830*1.06
size=(round(830*s),round(1106*s))
q=cv2.resize((F*a).astype(np.float32),size,interpolation=cv2.INTER_AREA)
al=cv2.resize(a.astype(np.float32),size,interpolation=cv2.INTER_AREA)
qh,qw=al.shape
fade=np.ones(qh,np.float32); n_=60; fade[-n_:]=np.linspace(1,0,n_)
al*=fade[:,None]; q*=fade[:,None]
ox=bx0+((bx1-bx0)-qw)//2; oy=by1-qh+int(0.02*qh)
h=min(H-oy,qh)
roi=card[oy:oy+h,ox:ox+qw]
card[oy:oy+h,ox:ox+qw]=roi*(1-al[:h,:,None])+q[:h,:,None]
cv2.imwrite('id_new_base.png',np.clip(card,0,255).astype(np.uint8))
