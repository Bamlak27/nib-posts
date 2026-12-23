import cv2,numpy as np
from scipy import ndimage as nd
from pymatting import estimate_alpha_cf,estimate_foreground_ml
S=1702/1024
im=cv2.imread('scene.png'); B=np.array([237,245,255],np.float32)
N=1702; print('size',N,S)
d=np.abs(im.astype(np.float32)-B).max(2)
solid=np.zeros((1024,1024),bool)
ph=np.zeros((1024,1024),np.uint8); x0,y0,x1,y1,R=99,382,333,866,36
cv2.rectangle(ph,(x0+R,y0),(x1-R,y1),1,-1);cv2.rectangle(ph,(x0,y0+R),(x1,y1-R),1,-1)
for c in [(x0+R,y0+R),(x1-R,y0+R),(x0+R,y1-R),(x1-R,y1-R)]: cv2.circle(ph,c,R,1,-1)
solid|=ph>0
solid[606:711,734:903]=1            # card
solid[420:640,470:660]=1            # face
near=(d<9)&~solid
lab,n=nd.label(near); sz=nd.sum(near,lab,range(1,n+1)); keep=np.zeros(n+1,bool); keep[1:]=sz>=14
hb=np.zeros((1024,1024),bool); hb[730:756,912:945]=1; keep_no=np.zeros((1024,1024),bool); keep_no[700:722,870:892]=1; sm=nd.sum(near&hb,lab,range(1,n+1)); keep[1:]|=sm>=3
bg=keep[lab]&~keep_no
dist=nd.distance_transform_edt(~bg); fgd=((d>150)&(dist>2.5))|(dist>14)|((d>60)&(dist>3)&(im[...,2].astype(int)-im[...,0]>35))
big=nd.binary_opening(~bg,iterations=1)
tri=np.full((1024,1024),.5); tri[bg]=0
tri[fgd]=1; tri[solid|keep_no]=1
f=im[...,::-1].astype(np.float64)/255
a=estimate_alpha_cf(f,tri); a=np.clip((a-.05)/.9,0,1)
F=estimate_foreground_ml(f,a)
e=np.zeros((1024,1024),np.float32); e[370:900,:420]=1; e[640:1024,850:]=1; e=cv2.GaussianBlur(e,(0,0),6)
a=a*(1-e)+np.clip((a-.45)/.5,0,1)*e
# recolour the thin skin/phone edge from solid pixels just inside it
core=(a>.97)&(nd.distance_transform_edt(a>.5)>2.2); idx=nd.distance_transform_edt(~core,return_distances=False,return_indices=True)
G=F[idx[0],idx[1]]; w=((e>.5)&~core&(ph==0))[...,None]*cv2.GaussianBlur((e>.5).astype(np.float32),(0,0),2)[...,None]
near2=(nd.distance_transform_edt(~core)<4)[...,None]; lum=(F.mean(2)>G.mean(2)+.03)[...,None]
F=np.where(near2&lum,F*(1-w)+G*w,F)
ee=cv2.GaussianBlur((e>.5).astype(np.float32),(0,0),2)[...,None]
G2=cv2.GaussianBlur(G.astype(np.float32),(0,0),.8)
inside=np.clip((a-.9)/.1,0,1)[...,None]
Fs=np.where((ph>0)[...,None],F,F*(1-ee)+(F*inside+G2*(1-inside))*ee)
Fu=cv2.resize(Fs[...,::-1].astype(np.float32),(N,N),interpolation=cv2.INTER_LANCZOS4)
al=cv2.resize(a.astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC).clip(0,1)
eu=cv2.resize(e,(N,N)); als=cv2.GaussianBlur(al,(0,0),.9); al=(al*(1-eu)+np.clip((als-.3)/.6,0,1)*eu)[...,None]
col=(Fu+0.5*(Fu-cv2.GaussianBlur(Fu,(0,0),1.5))).clip(0,1)
cv2.imwrite('subject.png',(np.dstack([col,al])*255).round().clip(0,255).astype(np.uint8))
# finger mask over card region (fingers stay in front)
u=cv2.resize(im,(N,N),interpolation=cv2.INTER_LANCZOS4).astype(np.float32); k=N/1024
b,g,r=u[...,0],u[...,1],u[...,2]
skin=np.clip(((r-g)-2)/10,0,1)
box=np.zeros((N,N),np.float32); box[int(655*k):int(800*k),int(860*k):int(1000*k)]=1
skin*=box
lab,n=nd.label(skin>.5); s=nd.sum(skin>.5,lab,range(1,n+1)); L=1+int(np.argmax(s)); core=nd.binary_fill_holes(nd.binary_closing(lab==L,iterations=7))
skin=np.where(core,np.maximum(skin,nd.binary_erosion(core,iterations=1)),0).astype(np.float32); skin=cv2.GaussianBlur(skin,(0,0),.8)
hand=np.dstack([np.zeros((N,N,3),np.float32)+col*255,skin*255*al[...,0]])
cv2.imwrite('hand.png',hand.clip(0,255).astype(np.uint8))
bgp=np.full((N,N,3),(30,160,40),np.float32); t=(col*al+bgp/255*(1-al))[...,:3]*255
cv2.imwrite('/tmp/m.png',t.clip(0,255).astype(np.uint8))
cv2.imwrite('/tmp/m1.png',t.clip(0,255).astype(np.uint8)[420:1120,640:1400])
