# tree phone: exact NIBtera home elements in the tree screen + exact app icons on the balls
import cv2,numpy as np
S=2
# in-app brown logo, keyed from the header
u=cv2.imread('ui_home.png')[372:512,730:1088]
c=cv2.resize(u,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC).astype(np.float32)
a=np.clip((158-c[...,1])/60,0,1);a[:, :]*=1;a[-40:,:]*=0 if (c[-1,-200:,2].mean()<120) else 1
cv2.imwrite('logo_brown.png',np.dstack([np.full_like(c,1)*np.float32([38,78,129]),a*255]).astype(np.uint8))
import subprocess;subprocess.run(['python3','r.py','ui.html','ui.png','4'],check=True)
im=cv2.imread('scene_raw.png')
# cushion: rust -> NIB brown
h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV).astype(np.float32)
m=np.zeros(im.shape[:2],np.float32);R=(slice(712,882),slice(0,175))
f=im.astype(np.float32);ratio=(f[...,2]-f[...,1])/np.maximum(f[...,2],1)
mm=((h[...,0]<13)&(ratio>.36)&(f[...,2]>50)).astype(np.uint8);mm=cv2.morphologyEx(cv2.morphologyEx(mm,cv2.MORPH_OPEN,np.ones((5,5))),cv2.MORPH_CLOSE,np.ones((9,9)));m[R]=mm[R]
n,l,s,_=cv2.connectedComponentsWithStats(m.astype(np.uint8));m=(l==1+s[1:,4].argmax()).astype(np.uint8)
m=(cv2.dilate(m,np.ones((13,13)))&(h[...,0]<15)&(ratio>.26)).astype(np.float32)
m=cv2.GaussianBlur(m,(0,0),1)[...,None]
lum=f@np.float32([.114,.587,.299]);t=lum/lum[m[...,0]>.9].mean()
br=np.float32([36,76,132])*t[...,None]
im=(f*(1-m)+br.clip(0,255)*m).astype(np.uint8)
big=cv2.resize(im,None,fx=S,fy=S,interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
f=im.astype(np.float32);mg=np.minimum(f[...,2],f[...,0])-f[...,1]
core=(mg>25).astype(np.uint8);n,l,s,_=cv2.connectedComponentsWithStats(core);core=(l==1+s[1:,4].argmax()).astype(np.uint8)
hard=cv2.dilate(core,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)))
A=cv2.GaussianBlur(cv2.resize(hard.astype(np.float32),None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC),(0,0),3.2).clip(0,1)
A=np.clip((A-.46)*4.2+.5,0,1)
# clean the ring outside the screen: replace magenta-tinted pixels by nearest clean pixel
ring=cv2.dilate(hard,np.ones((9,9)))>0
bad=ring&((f[...,0]-f[...,1]>4)|(hard>0))
_,lab=cv2.distanceTransformWithLabels(bad.astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
idx=np.zeros((lab.max()+1,3),np.float32);idx[lab[~bad]]=f[~bad]
cl=np.where(bad[...,None],idx[lab],f);cl=cv2.resize(cl.clip(0,255).astype(np.uint8),None,fx=S,fy=S,interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
rg=cv2.GaussianBlur(cv2.resize(cv2.dilate(hard,np.ones((7,7))).astype(np.float32),None,fx=S,fy=S),(0,0),2).clip(0,1)[...,None]
cl=cl*(1-rg)+cv2.GaussianBlur(cl,(0,0),2.2)*rg
ui=cv2.resize(cv2.imread('ui.png'),(1254*S,1254*S),interpolation=cv2.INTER_AREA).astype(np.float32)
# screen depth: soft inner shadow at the bezel and a faint window glare
d=cv2.distanceTransform((A>.5).astype(np.uint8),cv2.DIST_L2,5)/S
ui*=(1-.22*np.exp(-d/5))[...,None]
yy,xx=np.mgrid[0:1254*S,0:1254*S]/S
g=np.clip(1-np.abs((xx-830)*.8+(yy-300)*.55+95)/62,0,1)*.10
ui=ui+(255-ui)*g[...,None]
out=ui*A[...,None]+cl*(1-A[...,None])
# camera: clean punch hole
cv2.circle(ui0:=out.astype(np.uint8).copy(),(int(832*S*8),int(155*S*8)),int(10.6*S*8),(26,24,24),-1,cv2.LINE_AA,3)
cv2.circle(ui0,(int(832*S*8),int(155*S*8)),int(6*S*8),(48,40,38),-1,cv2.LINE_AA,3);cv2.circle(ui0,(int(832*S*8),int(155*S*8)),int(3.6*S*8),(20,14,12),-1,cv2.LINE_AA,3)
cv2.circle(ui0,(int(830.1*S*8),int(153.1*S*8)),int(1.3*S*8),(190,170,160),-1,cv2.LINE_AA,3);out=ui0.astype(np.float32)
# balls
B=[('telebirr',672.5,324.5,46),('banking',604.5,528,52),('cardless',567.5,706,52),('airtime',533,874,52),
   ('nibtap',985,320,49),('banks',1030,522,53),('card',1066.5,707,54),('wallet',1096.5,884,54)]
W={'telebirr':1.02,'send':1.08,'cardless':1.16,'airtime':1.0,'nibtap':1.04,'banks':1.02,'card':1.1,'wallet':1.02,'banking':1.08}
for n,cx,cy,r in B:
    ic=cv2.imread(f'ic_{n}.png',-1).astype(np.float32)
    # richer icon colour: solid brand brown for line icons, deeper saturation for coloured ones
    if n in ('banking','cardless','card','airtime','wallet'):
        ic[...,:3]=(29,72,129)
        ic[...,3]=np.clip(cv2.dilate(ic[...,3],np.ones((3,3)))*1.35,0,255)
    else:
        hs=cv2.cvtColor(ic[...,:3].astype(np.uint8),cv2.COLOR_BGR2HSV).astype(np.float32)
        hs[...,1]=np.clip(hs[...,1]*1.35,0,255);hs[...,2]*=.93
        ic[...,:3]=cv2.cvtColor(hs.astype(np.uint8),cv2.COLOR_HSV2BGR)
        ic[...,3]=np.clip(ic[...,3]*1.4,0,255)
    w=W[n]*r*1.1;k=ic.shape[1]/w
    R_=int(r*S);X,Y=int(round(cx*S)),int(round(cy*S))
    v,uq=np.mgrid[-R_:R_+1,-R_:R_+1].astype(np.float32)/S
    rr=np.sqrt(uq*uq+v*v)/r;th=np.arcsin(np.minimum(rr,.999))/np.maximum(rr,1e-4)  # sphere bulge
    th=np.maximum(th,1.)
    # prefilter for clean downscale
    sig=max(.1,k/S*.42);p=ic.copy();p[...,:3]*=p[...,3:]/255;p=cv2.copyMakeBorder(p,40,40,40,40,cv2.BORDER_CONSTANT);p=cv2.GaussianBlur(p,(0,0),sig)
    mx=(uq*th)*k+ic.shape[1]/2+40;my=((v-2)*th)*k+ic.shape[0]/2+40
    q=cv2.remap(p,mx,my,cv2.INTER_LINEAR);al=q[...,3:]/255
    roi=out[Y-R_:Y+R_+1,X-R_:X+R_+1]
    L=roi@np.float32([.114,.587,.299]);ref=np.percentile(L[rr<.7],50)
    # white ball base, keeping the original shading and glints
    wb=np.float32([250,253,255])*np.clip(1+(L/ref-1)*.6,.76,1.0)[...,None]
    wt=np.clip((.99-rr)/.06,0,1)[...,None]*.92
    roi[:]=roi*(1-wt)+wb*wt
    col=q[...,:3]*np.clip(L/ref,.88,1.0)[...,None]
    hi=np.clip((L-ref*1.075)/14,0,1)[...,None]*.25
    al=al*(rr<.97)[...,None]
    roi[:]=roi*(1-al)+col*(1-hi)+roi*al*hi
out=out.clip(0,255).astype(np.uint8)
cv2.imwrite('../../source/photo_tree_phone.png',out)
cv2.imwrite('/tmp/a.png',out[240:1960,940:2400])
