import cv2, numpy as np
W='/home/claude/work/'
D0=cv2.imread(W+'plate_clean_1080.png')            # design with text erased (1080)
Dorig=cv2.imread('/mnt/user-data/uploads/5681144c-image.jpg')
B=cv2.imread(W+'base_rope.png'); N=cv2.imread(W+'ribbon.png')
Mb=np.load(W+'T_base2design.npy')
H=1080
def hsv(img): return cv2.cvtColor(img,cv2.COLOR_BGR2HSV)
# ---------- phone left edge in base/N coords (x of gold frame start per row)
def frame_left(img):
    h=hsv(img); g=(h[...,1]>120)&(h[...,2]>120)&(h[...,0]>=12)&(h[...,0]<=30)
    xs=np.full(img.shape[0],9999.)
    for y in range(img.shape[0]):
        r=np.where(g[y,780:])[0]
        if len(r): xs[y]=780+r[0]
    return xs
fl=frame_left(B)
# robust: rows where rope crosses give wrong values; smooth with median over valid rows
yy=np.arange(1254); ok=fl<9999
from scipy.ndimage import median_filter
flb=np.interp(yy,yy[ok],median_filter(fl[ok],31,mode='nearest'))
sel=ok&((yy<470)|(yy>790))&(yy>120)&(yy<1080)
pp=np.polyfit(yy[sel],fl[sel],4)
mid=(yy>=470)&(yy<=790)
flb[mid]=np.polyval(pp,yy[mid])
print('frame fit resid',np.abs(fl[sel]-np.polyval(pp,yy[sel])).max())
np.save(W+'frameleft.npy',flb)
X=np.arange(1254)[None,:].repeat(1254,0)
phone_b=X>=flb[:,None]-2
# ---------- old subject mask (base coords)
hb=hsv(B)
fg_b=((hb[...,1]>40)|(hb[...,2]<175))
fg_b&=~phone_b
# old rope on phone (tan, moderate sat) in rope band
rope_b=(hb[...,1]>35)&(hb[...,1]<160)&(hb[...,2]>110)&(hb[...,0]>=8)&(hb[...,0]<=28)&phone_b
band=np.zeros_like(rope_b); band[480:760]=True; rope_b&=band
old=(fg_b|rope_b).astype(np.uint8)*255
old=cv2.morphologyEx(old,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
oldD=cv2.warpAffine(old,Mb,(H,H),flags=cv2.INTER_LINEAR)
oldD=(cv2.dilate(oldD,np.ones((9,9),np.uint8))>40).astype(np.uint8)
# old shoe shadows (design coords): darker-than-wave pixels near old shoes
hd=hsv(Dorig)
shadow=np.zeros((H,H),np.uint8)
for (x0,x1,y0,y1) in [(240,450,850,965),(690,880,850,980)]:
    reg=hd[y0:y1,x0:x1]; m=((reg[...,2]<245)|(reg[...,1]<200))&~(oldD[y0:y1,x0:x1]>0)
    # only those that are yellowish-dark (shadow) not pale bg
    m&=(reg[...,0]>=10)&(reg[...,0]<=30)&(reg[...,1]>120)
    shadow[y0:y1,x0:x1]=m
shadow=cv2.dilate(shadow,np.ones((7,7),np.uint8))
phone_pre=cv2.warpAffine(phone_b.astype(np.uint8)*255,Mb,(H,H))>127
shadow[phone_pre]=0
hole=((oldD>0)|(shadow>0))
phone_pre_b=phone_b.astype(np.uint8)*255
strip=np.zeros((1254,1254),np.uint8)
for y in range(520,780): strip[y,int(flb[y])-40:int(flb[y])+2]=255
stripD=cv2.warpAffine(strip,Mb,(H,H))>60
hole|=stripD
hole[780:875,132:276]=False  # protect app badges
cv2.imwrite(W+'c/hole.png',hole.astype(np.uint8)*255)
# ---------- phone region in design coords
phone_d=cv2.warpAffine(phone_b.astype(np.uint8)*255,Mb,(H,H))>127
# also right part beyond image border considered phone
# ---------- classify known pixels: yellow wave vs pale
hp=hsv(D0)
yel=(hp[...,1]>150)&(hp[...,2]>200)&(hp[...,0]>=12)&(hp[...,0]<=28)&~phone_d
# wave top boundary per column (x<820), from known pixels only
xs=[];ys=[]
for x in range(0,830,3):
    col=yel[:,x]&~hole[:,x]
    r=np.where(col[600:990])[0]
    if len(r):
        y=600+r[0]
        if not hole[max(y-3,0):y+3,x].any() and y<960: xs.append(x);ys.append(y)
xs=np.array(xs);ys=np.array(ys)
# exclude badge columns region (badges are on yellow but boundary above them is fine)
p=np.polyfit(xs,ys,4); res=ys-np.polyval(p,xs); keep=np.abs(res)<6
p=np.polyfit(xs[keep],ys[keep],4)
print('wave fit rms',np.sqrt(np.mean((ys[keep]-np.polyval(p,xs[keep]))**2)))
np.save(W+'wavefit.npy',p)
Y=np.arange(H)[:,None].repeat(H,1); Xd=np.arange(H)[None,:].repeat(H,0)
sd=Y-np.polyval(p,Xd)              # >0 below boundary (yellow)
ayel=np.clip(sd+0.5,0,1)
def normconv(img,valid,s):
    v=valid.astype(np.float32)
    num=cv2.GaussianBlur(img.astype(np.float32)*v[...,None],(0,0),s)
    den=cv2.GaussianBlur(v,(0,0),s)[...,None]
    return num/np.maximum(den,1e-4)
known=~hole
pale_known=known&~yel&~phone_d&(hp[...,1]<40)
yel_known=known&yel
paleF=normconv(D0,pale_known,18); paleF2=normconv(D0,pale_known,60)
denp=cv2.GaussianBlur(pale_known.astype(np.float32),(0,0),18)
paleF=np.where(denp[...,None]>0.02,paleF,paleF2)
yelF=normconv(D0,yel_known,25)
fill=paleF*(1-ayel[...,None])+yelF*ayel[...,None]
out=D0.astype(np.float32).copy()
hl=hole&~phone_d
# feather hole edge
hf=cv2.GaussianBlur(hl.astype(np.float32),(0,0),1.2)
hf=np.maximum(hf,hl.astype(np.float32))
out=out*(1-hf[...,None])+fill*hf[...,None]
# hole on phone (old rope over frame/screen): Telea
hph=(hole&phone_d).astype(np.uint8)*255
out=out.clip(0,255).astype(np.uint8)
out=cv2.inpaint(out,hph,7,cv2.INPAINT_TELEA)
scrb=np.zeros((1254,1254),np.uint8)
for y in range(520,780): scrb[y,int(flb[y])+92:]=255
scrD=cv2.warpAffine(scrb,Mb,(H,H))>127
ho=hsv(out)
rows=(Y>=488)&(Y<=597)
icon=(Y<540)&(Xd>950)
wset=scrD&rows&~icon
out[wset]=255
# shift app badges 22px left (flat yellow behind)
bx0,bx1,by0,by1=136,272,784,871
blk=out[by0:by1,bx0:bx1].copy()
out[by0:by1,bx0:bx1]=(41,190,254)
out[by0:by1,bx0-22:bx1-22]=blk
cv2.imwrite(W+'c/plate_nosubject_ribbon_1080.png',out)
# ================= new subject layer =================
S=1654/H
hn=hsv(N)
fln=frame_left(N)
okn=fln<9999
fln=flb.copy()
phone_n=X>=fln[:,None]-2
bgc=(hn[...,1]<28)&(hn[...,2]>195)&~phone_n
bgN=normconv(N,cv2.erode(bgc.astype(np.uint8),np.ones((9,9),np.uint8))>0,20)
bgN2=normconv(N,bgc,60)
den=cv2.GaussianBlur(cv2.erode(bgc.astype(np.uint8),np.ones((9,9),np.uint8)).astype(np.float32),(0,0),20)
bgN=np.where(den[...,None]>0.05,bgN,bgN2)
dist=np.linalg.norm(N.astype(np.float32)-bgN,axis=2)
a=np.clip((dist-7)/(28-7),0,1)
core=cv2.erode((dist>28).astype(np.uint8),np.ones((5,5),np.uint8))>0
a[core]=1
# floor shadows out: low-sat greyish near floor
flo=(Y2:=np.arange(1254)[:,None].repeat(1254,1))>1080
shad=flo&(hn[...,1]<45)&(hn[...,2]>110)
a[shad]=0
low=np.arange(1254)[:,None]>1060

from scipy.ndimage import binary_fill_holes
# GrabCut refinement for the floor zone (shoes, coil)
y0g=1060
sub=N[y0g:,:850].copy()
gm=np.full(sub.shape[:2],cv2.GC_PR_BGD,np.uint8)
aa=a[y0g:,:850]
gm[aa>0.5]=cv2.GC_PR_FGD
gm[cv2.erode((aa>0.9).astype(np.uint8),np.ones((9,9),np.uint8))>0]=cv2.GC_FGD
gm[(dist[y0g:,:850]<10)]=cv2.GC_BGD
gm[:40][aa[:40]>0.5]=cv2.GC_FGD
bgm=np.zeros((1,65),np.float64); fgm=np.zeros((1,65),np.float64)
cv2.grabCut(sub,gm,None,bgm,fgm,6,cv2.GC_INIT_WITH_MASK)
gfg=((gm==cv2.GC_FGD)|(gm==cv2.GC_PR_FGD)).astype(np.uint8)
gfg=cv2.morphologyEx(gfg,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
hs=hn[y0g:,:850]
g0=gfg.copy()
gfg[(hs[...,2]>140)&(hs[...,1]<75)]=0
gfg=cv2.morphologyEx(gfg,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
gcl=cv2.morphologyEx(gfg,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))&g0
gfg[:,195:]=gcl[:,195:]
filled=binary_fill_holes(gfg)
holes=(filled&~gfg.astype(bool)).astype(np.uint8)
nh,lh,sth,_=cv2.connectedComponentsWithStats(holes)
small=np.zeros(nh,bool); small[1:]=sth[1:,4]<60
gfg=(gfg.astype(bool)|small[lh]).astype(np.float32)
gfg=cv2.GaussianBlur(gfg,(0,0),0.9)
a[y0g:,:850]=gfg
solid=binary_fill_holes(a>0.5); solid[1060:]=False
a[solid]=1
a[phone_n]=0
# keep only large components (remove specks)
m8=(a>0.3).astype(np.uint8)
nl,lab,st,_=cv2.connectedComponentsWithStats(m8)
keepc=np.zeros(nl,bool); keepc[1:]=st[1:,4]>800
a*=keepc[lab]|(a<=0.3)&cv2.dilate((keepc[lab]).astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)
# rope on phone (tan)
rope_n=(hn[...,1]>35)&(hn[...,1]<165)&(hn[...,2]>100)&(hn[...,0]>=8)&(hn[...,0]<=28)&phone_n
bandn=np.zeros_like(rope_n); bandn[540:760]=True; rope_n&=bandn
rope_n=cv2.morphologyEx(rope_n.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)).astype(bool)
# exclude the gold frame (high sat) handled above; frame patch in band & shoe corner
frame_patch=np.zeros_like(rope_n)
for y in range(520,780): frame_patch[y,int(fln[y])-2:int(fln[y])+90]=True
for y in range(1080,1254): frame_patch[y,int(fln[y])-4:int(fln[y])+140]=True
ar=cv2.GaussianBlur(rope_n.astype(np.float32),(0,0),0.8)
afp=cv2.GaussianBlur(frame_patch.astype(np.float32),(0,0),0.8)
# frame patch only where it's frame (not screen): screen is white low sat
scr=(hn[...,1]<30)&(hn[...,2]>215)&phone_n
afp[scr]=0
bandreg=np.zeros((1254,1254),np.float32)
for y in range(500,800): bandreg[y,int(fln[y])-2:int(fln[y])+92]=1
ribscr=np.zeros((1254,1254),np.float32)
for y in range(500,800): ribscr[y,int(fln[y])+80:]=1
ribscr*=(((hn[...,1]>55)|(hn[...,2]<185)).astype(np.float32))
ribscr=cv2.morphologyEx(ribscr,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
ribscr=cv2.morphologyEx(ribscr,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
ribscr=cv2.GaussianBlur(ribscr,(0,0),0.8)
# icon zone in N coords: design y<540 & x>950  -> N coords
iy=(540-Mb[1,2])/Mb[1,1]; ix=(950-Mb[0,2])/Mb[0,0]
bandreg[:int(iy)+1,int(ix):]=0
# soft vertical edges of band region on screen only
fr=np.zeros_like(bandreg)
for y in range(1254): fr[y,int(fln[y])-2:int(fln[y])+92]=1
bandreg=np.where(fr>0,cv2.GaussianBlur(bandreg,(0,0),9),cv2.GaussianBlur(bandreg,(0,0),1.0))
bandreg=np.maximum(bandreg*(fr>0),np.where(fr>0,0,bandreg))
# frame part must stay full where rope covers

A_all=np.maximum.reduce([a,afp,bandreg,ribscr])
np.save(W+'c/a.npy',a); np.save(W+'c/afp.npy',afp)
# decontaminate
F=N.astype(np.float32).copy()
ed=(a>0.02)&(a<0.98)
F[ed]=np.clip((N[ed]-(1-a[ed,None])*bgN[ed])/a[ed,None],0,255)
# screen shadow multiply (N screen vs white), near rope band only
scrmul=np.ones_like(N,np.float32)
bandw=np.zeros_like(bandn); bandw[500:820]=True
sm=scr&bandw
white=np.percentile(N[scr].reshape(-1,3),95,axis=0)
scrmul[sm]=np.clip(N[sm]/white,0,1)
# ----- warp to 1654
A=np.vstack([Mb,[0,0,1]])@np.array([[1,0,0],[0,1,0],[0,0,1]],np.float64)
A=(np.diag([S,S,1])@A)[:2]
O=1654
plate=cv2.imread(W+'c/plate_nosubject_ribbon_1080.png')
big=cv2.resize(plate,(O,O),interpolation=cv2.INTER_LANCZOS4)
bl=cv2.GaussianBlur(big,(0,0),1.2); big=cv2.addWeighted(big,1.35,bl,-0.35,0).astype(np.float32)
Fw=cv2.warpAffine(F*A_all[...,None],A,(O,O),flags=cv2.INTER_CUBIC)
Aw=cv2.warpAffine(A_all,A,(O,O),flags=cv2.INTER_CUBIC).clip(0,1)
Mw=cv2.warpAffine(scrmul,A,(O,O),flags=cv2.INTER_LINEAR,borderValue=(1,1,1))
big=big*Mw
# floor shadows (N coords ellipses) -> warp
sh=np.zeros((1254,1254),np.float32)
cv2.ellipse(sh,(240,1212),(70,16),0,0,360,1,-1)
cv2.ellipse(sh,(555,1215),(110,18),0,0,360,1,-1)
cv2.ellipse(sh,(105,1158),(95,18),0,0,360,0.8,-1)
sh=cv2.GaussianBlur(sh,(0,0),9)
shw=cv2.warpAffine(sh,A,(O,O)).clip(0,1)*0.6
tint=np.array([0.30,0.36,0.55])   # BGR multiply at full shadow (dark warm)
big=big*(1-shw[...,None]*(1-tint))
outb=Fw+big*(1-Aw[...,None])
cv2.imwrite(W+'c/composite_ribbon_1654.png',outb.clip(0,255).astype(np.uint8))
