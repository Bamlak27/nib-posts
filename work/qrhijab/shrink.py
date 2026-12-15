import cv2,numpy as np
S=0.86
H=np.load('st_H.npy')
sc=cv2.imread('/home/claude/repo/source/qr_proud_cut.png',cv2.IMREAD_UNCHANGED)
big=sc[...,:3].astype(np.float32);A=sc[...,3]
Hh,Ww=sc.shape[:2]
st=cv2.imread('/home/claude/repo/work/qrshop/NIB_QR_Scan.png');ins=st[266:1300,138:882].astype(np.float32)
anc=np.array([856.0,947.7])
Sm=np.array([[S,0,anc[0]*(1-S)],[0,S,anc[1]*(1-S)],[0,0,1]])
def wm_for(Hx,K=2):
    MK=np.diag([K,K,1.0])@Hx
    wp=cv2.warpPerspective(ins,MK,(Ww*K,Hh*K),flags=cv2.INTER_CUBIC)
    wm=cv2.warpPerspective(np.ones(ins.shape[:2],np.float32),MK,(Ww*K,Hh*K))
    return cv2.resize(wp,(Ww,Hh),interpolation=cv2.INTER_AREA),cv2.resize(wm,(Ww,Hh),interpolation=cv2.INTER_AREA)
wp0,wm0=wm_for(H);wp1,wm1=wm_for(Sm@H)
# fingers in front (from original)
hs=cv2.cvtColor(big.astype(np.uint8),cv2.COLOR_BGR2HSV)
skin=((hs[...,1]>70)&(hs[...,1]<165)&(hs[...,0]<18)&(hs[...,2]>90)).astype(np.uint8);skin=cv2.erode(skin,np.ones((3,3),np.uint8));skin=cv2.dilate(skin,np.ones((3,3),np.uint8))
inside=(wm0>0.5).astype(np.uint8)
n,lab,stt,_=cv2.connectedComponentsWithStats(skin);keep=np.zeros_like(skin)
for i in range(1,n):
    comp=lab==i
    if stt[i,4]>200 and (comp&(inside==0)).sum()>50 and (comp&(inside>0)).sum()>20: keep[comp]=1
box=np.zeros_like(skin);box[640:820,820:940]=1;box[850:1000,440:690]=1
keep=cv2.morphologyEx(keep*inside*box,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)).astype(np.float32)
keep=cv2.GaussianBlur(keep,(0,0),0.8)
# exposed area
old=np.zeros((Hh,Ww),np.uint8);cv2.fillPoly(old,[np.array([[531,481],[860,481],[859,950],[531,951]],np.int32)],1)
new=(wm1>0.3).astype(np.uint8)
E=(old>0)&(new==0)
ys,xs=np.where(wm0>0.5);xl,xr,yt,yb=xs.min(),xs.max(),ys.min(),ys.max();print(xl,xr,yt,yb)
base=big.copy()
# mirror fills
xl0,yt0=xl-16,yt-33
for y in range(Hh):
    for x in []:pass
ym,xm=np.mgrid[0:Hh,0:Ww]
# mirror across old top edge for yellow, across left edge for brown
src_y=np.clip(2*yt0-ym,0,Hh-1);src_x=np.clip(2*xl0-xm,0,Ww-1)
top_fill=big[src_y,xm];left_fill=big[ym,src_x]
# hem line: yellow above, brown below (hem runs from (xl,yt+70) to (xr,yt-10))
hem=yt+6+(xm-xl)*(-36.0/(xr-xl))
yellow=(ym<hem)
# brown colour per row: from left of stand
brown=np.zeros_like(big)
for y in range(Hh):
    L=np.median(big[y,max(0,xl-50):xl-20],axis=0);R=np.median(big[y,min(Ww-1,xr+30):min(Ww,xr+50)],axis=0)
    t=np.clip((np.arange(Ww)-xl)/(xr-xl),0,1)[:,None]*0.35
    brown[y]=L*(1-t)+R*t
brown=cv2.GaussianBlur(brown,(0,0),4);brown=brown+np.random.default_rng(1).normal(0,2.2,brown.shape).astype(np.float32)
fill=np.where(((ym<=yt0+10)&yellow)[...,None],top_fill,np.where((xm<xl0+15)[...,None],left_fill,brown))
fill=np.where(((ym<=yt0+10)&yellow)[...,None],top_fill,fill)
hole=(old>0).astype(np.uint8)*255
hole[keep>0.05]=0
hole=cv2.dilate(hole,np.ones((3,3),np.uint8))
ip=cv2.inpaint(np.clip(big,0,255).astype(np.uint8),hole,6,cv2.INPAINT_TELEA).astype(np.float32)
b2=np.clip(big,0,255).astype(np.uint8).copy()
hsv2=cv2.cvtColor(b2,cv2.COLOR_BGR2HSV)
yl=((hsv2[...,1]>140)&(hsv2[...,2]>150)&(hsv2[...,0]>8)&(hsv2[...,0]<30))
reg=np.zeros_like(yl);reg[380:481,525:870]=True
b2[yl&reg]=np.array([36,64,116],np.uint8)  # BGR brown
ipb=cv2.inpaint(b2,hole,6,cv2.INPAINT_TELEA).astype(np.float32)
ym2,xm2=np.mgrid[0:Hh,0:Ww]
hem2=yt-6+(xm2-xl)*(-30.0/(xr-xl))
w=cv2.GaussianBlur((ym2<hem2).astype(np.float32),(0,0),3)[...,None]
base=ip*w+ipb*(1-w)
kd=cv2.dilate((keep>0.05).astype(np.uint8),np.ones((15,15),np.uint8)).astype(np.float32)
kd=cv2.GaussianBlur(kd,(0,0),3)
# lower-left strip: brown from the abaya left of the stand (avoid skin bleed from the palm)
for y in range(760,880):
    L=np.median(big[y,xl-55:xl-20],axis=0)
    wx=np.clip((620-np.arange(Ww))/30.0,0,1)*np.clip((np.arange(Ww)-525)/6.0,0,1)
    seg=slice(525,640)
    wk=wx[seg]*(1-kd[y,seg])
    base[y,seg]=base[y,seg]*(1-wk[:,None])+L*wk[:,None]

# gain for exact stand
hsb=hs;hw=cv2.cvtColor(np.clip(wp1,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV)
sel=(wm1>0.99)&(hsb[...,1]<30)&(hsb[...,2]>190)&(hw[...,1]<25)&(hw[...,2]>200)
r=np.clip(np.median(big[sel],0)/np.median(wp1[sel],0),0.85,1.08);print('gain',r,sel.sum());wp1=wp1*r
wm=cv2.erode(wm1,np.ones((3,3),np.uint8));wm=cv2.GaussianBlur(wm,(0,0),0.7)*(1-keep)
a=wm[...,None];wp1=cv2.GaussianBlur(wp1,(0,0),0.4)
# fingers: keep original pixels in front -> base already has them at keep (old stand pixels). restore them over fill:
o=np.clip(base*(1-a)+wp1*a,0,255)
kk=keep[...,None];o=o*(1-kk)+big*kk
o=np.dstack([o.astype(np.uint8),A])
cv2.imwrite('shrunk.png',o)
bg=np.full((Hh,Ww,3),200,np.float32);al=(A/255.)[...,None];cv2.imwrite('/tmp/shr.jpg',cv2.resize((o[...,:3]*al+bg*(1-al)).astype(np.uint8),(574,686)))
cv2.imwrite('/tmp/shr_top.jpg',cv2.resize(((o[...,:3]*al+bg*(1-al)).astype(np.uint8))[380:620,480:900],(840,480)))
