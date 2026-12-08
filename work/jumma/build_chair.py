import cv2,numpy as np
S=2.5
src=cv2.imread('chair_src.png');H,W=src.shape[:2]
f=src.astype(np.float32); b,g,r=f[...,0],f[...,1],f[...,2]
mn=f.min(2);mx=f.max(2);sat=(mx-mn)
scr=cv2.imread('scr_mask.png',0)>0
# background = near-white connected to border
wh=(mn>228).astype(np.uint8);n,lab=cv2.connectedComponents(wh)
bl=np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]);bg=np.isin(lab,bl[bl>0]) if True else None
bg=np.isin(lab,[i for i in bl if wh.flat[np.argmax(lab.flat==i)]]) 
green=(g>r+8)&(g>=b)&~scr
gold=(r>g+6)&(g>b+12)&(sat>40)&~scr&~green
near=cv2.dilate(scr.astype(np.uint8),np.ones((45,45),np.uint8))>0
lum0=cv2.cvtColor(src,cv2.COLOR_BGR2GRAY)
phone=near&~bg&~scr&~green&~gold&(sat<60)&(lum0<190)&((g-r)<7)
yy,xx=np.mgrid[0:H,0:W]
# left edge of screen per row
sl=np.full(H,9999);
for y in range(H):
    rr=np.where(scr[y])[0]
    if len(rr): sl[y]=rr.min()
side=near&(yy<440)&(xx<sl[:,None])&~bg&(sat<75)&(lum0<228)&(lum0>60)&((g-r)<10)&~gold
phone|=side
# cut floor shadow below the phone's dark bottom edge
for x in range(300,600):
    col=np.where((lum0[:,x]<110)&near[:,x]&(np.arange(H)>440))[0]
    if len(col): phone[col.max()+2:,x]=False
phone=cv2.morphologyEx(phone.astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2),np.uint8))>0
# notch + thin inner black glass border stay black
ring=(cv2.dilate(scr.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))>0)&~scr
notch=np.zeros_like(scr);notch[115:142,300:415]=True;notch&=(mx<90)&~scr
keepblack=(ring|notch)&phone
phone_gold=phone&~keepblack
allow=~bg&~scr&~gold&((g-r)<10)&(lum0<205)&near&~keepblack
for _ in range(2):
    phone_gold=(cv2.dilate(phone_gold.astype(np.uint8),np.ones((3,3),np.uint8))>0)&allow
for nm,m in [('m_green',green),('m_gold',gold),('m_phone',phone_gold),('m_bg',bg)]:cv2.imwrite(nm+'.png',m.astype(np.uint8)*255)
# upscale
BW,BH=int(W*S),int(H*S)
big=cv2.resize(src,(BW,BH),interpolation=cv2.INTER_LANCZOS4)
bl_=cv2.GaussianBlur(big,(0,0),1.2);big=cv2.addWeighted(big,1.35,bl_,-.35,0)
def up(m):
    x=cv2.GaussianBlur(cv2.resize(m.astype(np.float32),(BW,BH),interpolation=cv2.INTER_LINEAR),(0,0),2.0)
    x=np.clip((x-0.3)/0.4,0,1);x=x*x*(3-2*x)
    return cv2.GaussianBlur(x,(0,0),0.6)[...,None]
lab_=cv2.cvtColor(big,cv2.COLOR_BGR2LAB).astype(np.float32)
def target(rgb):
    return cv2.cvtColor(np.uint8([[rgb[::-1]]]),cv2.COLOR_BGR2LAB)[0,0].astype(np.float32)
def recolor(mask_small,rgb,Lgain=1.0):
    m=up(mask_small);mb=cv2.resize(mask_small.astype(np.uint8),(BW,BH),interpolation=cv2.INTER_NEAREST)>0
    t=target(rgb);L=lab_[...,0];A=lab_[...,1]-128;B=lab_[...,2]-128
    Lm=L[mb].mean();ch=np.sqrt(A**2+B**2);chm=ch[mb].mean()
    tA,tB=t[1]-128,t[2]-128
    k=np.clip(ch/(chm+1e-3),0.3,1.1)
    out=np.stack([np.clip(t[0]*(L/Lm)**Lgain,0,255),128+tA*k,128+tB*k],-1)
    return out,m
res=lab_.copy()
o,m=recolor(green,(10,85,42),1.0);res=res*(1-m)+o*m
o,m=recolor(gold,(220,161,93),1.0);res=res*(1-m)+o*m
out=cv2.cvtColor(np.clip(res,0,255).astype(np.uint8),cv2.COLOR_LAB2BGR).astype(np.float32)
# phone frame -> gold ramp from luminance
lum=cv2.cvtColor(big,cv2.COLOR_BGR2GRAY).astype(np.float32)
t=np.clip(lum/165.,0,1)**0.75
stops=np.array([[0,(118,78,30)],[0.30,(168,114,52)],[0.62,(220,161,93)],[1.0,(244,214,152)]],dtype=object)
xs=[s[0] for s in stops];cols=np.array([s[1] for s in stops],np.float32)
ramp=np.stack([np.interp(t,xs,cols[:,c]) for c in (2,1,0)],-1)
m=up(phone_gold)*(1-up(cv2.dilate(scr.astype(np.uint8),np.ones((3,3),np.uint8))));out=out*(1-m)+ramp*m
cv2.imwrite('chair_recol.png',np.clip(out,0,255).astype(np.uint8))
np.save('scale.npy',np.array([S]))
