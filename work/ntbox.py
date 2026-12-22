import cv2,numpy as np,re
def line(a,b):
    return np.cross([*a,1],[*b,1])
def X(l,m):
    p=np.cross(l,m);return p[:2]/p[2]
T=line((450,161),(1450,89));L=line((245,300),(90,920));R=line((1665,250),(1540,880));B=line((300,1112),(1300,1163))
q=np.float32([X(T,L),X(T,R),X(B,R),X(B,L)])/3+np.float32([340,420])
W,H,K=1600,1130,3
col=cv2.imread('nt_online_logo.png')[2,2]
ui=np.full((H,W,3),col,np.uint8)
honey=(19,185,253);brown=(29,72,129)
for flip in (0,1):
    xs_=np.linspace(0,W,200)
    edge=190+70*np.sin(xs_/W*np.pi*1.3+.4) if not flip else H-(170+60*np.sin(xs_/W*np.pi*1.2+1.6))
    base=0 if not flip else H
    pts=np.int32(np.vstack([[0,base],np.c_[xs_,edge],[W,base]]))
    cv2.fillPoly(ui,[pts],honey,cv2.LINE_AA)
    cv2.polylines(ui,[np.int32(np.c_[xs_,edge+(34 if not flip else -34)])],False,brown,12,cv2.LINE_AA)
from PIL import Image
lg=np.array(Image.open('nt_online_logo.png').convert('RGBA'))[...,[2,1,0,3]]
ys,xs=np.where(lg[...,3]>10);lg=lg[ys.min():ys.max()+1,xs.min():xs.max()+1]
w=1100;h=int(lg.shape[0]*w/lg.shape[1]);lg=cv2.resize(lg,(w,h),interpolation=cv2.INTER_AREA)
x0,y0=(W-w)//2,(H-h)//2;a=lg[...,3:]/255.
ui[y0:y0+h,x0:x0+w]=(ui[y0:y0+h,x0:x0+w]*(1-a)+lg[...,:3]*a).astype(np.uint8)
m=np.zeros((H,W),np.uint8);rad=110
cv2.rectangle(m,(rad,0),(W-rad,H),255,-1);cv2.rectangle(m,(0,rad),(W,H-rad),255,-1)
for c in [(rad,rad),(W-rad,rad),(rad,H-rad),(W-rad,H-rad)]: cv2.circle(m,c,rad,255,-1,cv2.LINE_AA)
sc=cv2.imread('ntbox_scene.png')
M=cv2.getPerspectiveTransform(np.float32([[0,0],[W,0],[W,H],[0,H]]),q*K)
S=1254*K
wu=cv2.resize(cv2.warpPerspective(ui,M,(S,S),flags=cv2.INTER_LINEAR),(1254,1254),interpolation=cv2.INTER_AREA)
wm=cv2.resize(cv2.warpPerspective(m,M,(S,S)),(1254,1254),interpolation=cv2.INTER_AREA)[...,None]/255.
cv2.imwrite('ntbox_scene2.png',(sc*(1-wm)+wu*wm).astype(np.uint8))
# exact NIB ATM photo over the generated miniature one (keeps its lettering true)
at=cv2.imread('atm_real.png',-1)
if at.shape[2]==3: at=cv2.cvtColor(at,cv2.COLOR_BGR2BGRA)
if at[...,3].min()==255:
    bg=(np.abs(at[...,:3].astype(int)-at[3,3,:3].astype(int)).max(2)<14).astype(np.uint8)
    n,lab=cv2.connectedComponents(bg,connectivity=4)
    at[...,3]=np.where(lab==lab[3,3],0,255)
    at[...,3]=cv2.erode(at[...,3],np.ones((3,3),np.uint8))
ys,xs=np.where(at[...,3]>40);at=at[ys.min():ys.max()+1,xs.min():xs.max()+1]
big=cv2.imread('ntbox_scene2.png')
h=162;w=round(at.shape[1]*h/at.shape[0])+6
x=815-w//2;y=988-h
pm=at.astype(np.float32);pm[...,:3]*=pm[...,3:]/255
s=cv2.resize(pm,(w,h),interpolation=cv2.INTER_AREA);a=s[...,3:]/255
sh=np.zeros(big.shape[:2],np.float32);cv2.ellipse(sh,(815,987),(int(w*.62),7),0,0,360,.38,-1);sh=cv2.GaussianBlur(sh,(0,0),3)[...,None]
big=(big*(1-sh)+np.array([30,70,120])*sh).astype(np.float32)
big[y:y+h,x:x+w]=big[y:y+h,x:x+w]*(1-a)+s[...,:3]*np.float32([.93,.97,1.0])
cv2.imwrite('ntbox_scene2.png',big.clip(0,255).astype(np.uint8));print(w,h,x,y)
