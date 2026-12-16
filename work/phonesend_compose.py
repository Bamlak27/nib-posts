from PIL import Image
import numpy as np, cv2
S=1654; k=S/1254
def load(f): return cv2.resize(cv2.imread(f),(S,S),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
o=load('source/phonesend_inspo.png'); g=load('source/phonesend_gpt.png'); out=o.copy()
def poly(pts,f=6):
    m=np.zeros((S,S),np.uint8); cv2.fillPoly(m,[(np.array(pts)*k).astype(np.int32)],255,cv2.LINE_AA)
    return (cv2.GaussianBlur(m,(0,0),f).astype(np.float32)/255)[...,None]
def blend(m): global out; out=out*(1-m)+g*m
# phone, floating badge area and the palm under it
blend(poly([(612,525),(900,525),(900,975),(1008,975),(1008,1062),(592,1062),(592,1000),(612,970)]))
# clean background behind the old headline
# match the generated background tone to the original before blending
ok=(cv2.dilate((cv2.absdiff(o,g).max(2)>28).astype(np.uint8),np.ones((15,15),np.uint8))==0).astype(np.float32)
q4=(S//4,S//4)
num=cv2.GaussianBlur(cv2.resize((o-g)*ok[...,None],q4,interpolation=cv2.INTER_AREA),(0,0),14)
den=cv2.GaussianBlur(cv2.resize(ok,q4,interpolation=cv2.INTER_AREA),(0,0),14)[...,None]
gc=np.clip(g+cv2.resize(num/np.maximum(den,1e-3),(S,S)),0,255)
m=poly([(30,116),(560,116),(560,372),(30,372)],10); out=out*(1-m)+gc*m
# lift headline from the original and place it lower
x0,y0,x1,y1=[int(v*k) for v in (45,135,548,360)]
O=o[y0:y1,x0:x1]; B=gc[y0:y1,x0:x1]
brown=np.array([28,74,133],np.float32); yellow=np.array([25,184,250],np.float32)
def matte(F):
    d=F-B; return np.clip(((O-B)*d).sum(2)/np.maximum((d*d).sum(2),1),0,1)
diff=cv2.absdiff(O,B).max(2)
split=int((250*k)-y0); yx=int(218*k)-x0
F=np.zeros_like(O); F[:]=brown; F[split:,yx:]=yellow
d=F-B; a=np.clip((((O-B)*d).sum(2)/np.maximum((d*d).sum(2),1)-0.12)/0.8,0,1)
core=cv2.dilate((diff>45).astype(np.uint8),np.ones((5,5),np.uint8))
n,l,st,_=cv2.connectedComponentsWithStats(core); 
for i in range(1,n):
    if st[i,4]<150: core[l==i]=0
a=(a*core)[...,None]
a[split:,yx:]=0  # old yellow word is re-set below
# keep original text colour
col=np.where(a>0.5,np.clip((O-(1-a)*B)/np.maximum(a,.5),0,255),F)
dy=int(72*k)
T=out[y0+dy:y1+dy,x0:x1]; out[y0+dy:y1+dy,x0:x1]=T*(1-a)+col*a
# exact app screen
ui=cv2.imread('source/phonesend_ui.png'); h,w=ui.shape[:2]; ui=ui[:h-30]; h-=30
K=2
q=np.float32([(664.6,546.2),(874.8,546.2),(875.8,1012.3),(664.8,1012.3)])*k*K
M=cv2.getPerspectiveTransform(np.float32([(0,0),(w,0),(w,h),(0,h)]),q)
mask=np.zeros((h,w),np.uint8); r=int(w*0.125)
cv2.rectangle(mask,(r,0),(w-r,h),255,-1); cv2.rectangle(mask,(0,r),(w,h-r),255,-1)
for c in ((r,r),(w-r,r),(r,h-r),(w-r,h-r)): cv2.circle(mask,c,r,255,-1)
pre=cv2.resize(ui,(w//2,h//2),interpolation=cv2.INTER_AREA)
W=cv2.warpPerspective(pre,M@np.diag([2,2,1.]),(S*K,S*K),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
Wm=cv2.warpPerspective(mask,M,(S*K,S*K))
W=cv2.resize(W,(S,S),interpolation=cv2.INTER_AREA).astype(np.float32)
Wm=cv2.resize(Wm,(S,S),interpolation=cv2.INTER_AREA).astype(np.float32)/255
# keep the camera island from the phone render
isl=np.zeros((S,S),np.uint8); a_,b_=int(744.5*k),int(797*k); cy=int(561*k); rr=int(8.3*k)
cv2.line(isl,(a_+rr,cy),(b_-rr,cy),255,rr*2,cv2.LINE_AA)
Wm=(Wm*(1-isl/255.))[...,None]
out=out*(1-Wm)+W*Wm
base=Image.fromarray(np.clip(out,0,255).astype(np.uint8)[...,::-1].copy())
from PIL import ImageDraw,ImageFont
f=ImageFont.truetype('source/NokiaBold.ttf',128)
d=ImageDraw.Draw(base)
def word(t,left,top):
    bb=d.textbbox((0,0),t,font=f,stroke_width=3); x,y=left-bb[0],top-bb[1]
    d.text((x,y+3),t,font=f,fill=(198,132,30),stroke_width=3,stroke_fill=(198,132,30))
    d.text((x,y),t,font=f,fill=(250,184,25),stroke_width=3,stroke_fill=(250,184,25))
    print(t,d.textbbox((x,y),t,font=f,stroke_width=3))
word('ይላኩ፣',301,433)
word('ይቀበሉ!',84,575)
base.save('source/renders/nibtera-phone-hand.png')
