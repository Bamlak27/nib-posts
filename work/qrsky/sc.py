import cv2,numpy as np,sys
# usage: standcomp.py scene.png H.npy out.png  (scene may be RGBA; output same size)
sc_path,Hp,out=sys.argv[1:4]
st=cv2.imread('/home/claude/nib-posts/work/qrshop/NIB_QR_Scan.png');ins=st[266:1300,138:882].astype(np.float32)
sc=cv2.imread(sc_path,cv2.IMREAD_UNCHANGED);H=np.load(Hp)
Hh,Ww=sc.shape[:2];big=sc[...,:3].astype(np.float32)
K=2;MK=np.diag([K,K,1.0])@H
wp=cv2.warpPerspective(ins,MK,(Ww*K,Hh*K),flags=cv2.INTER_CUBIC)
wm=cv2.warpPerspective(np.ones(ins.shape[:2],np.float32),MK,(Ww*K,Hh*K))
wp=cv2.resize(wp,(Ww,Hh),interpolation=cv2.INTER_AREA);wm=cv2.resize(wm,(Ww,Hh),interpolation=cv2.INTER_AREA)
wm=cv2.erode(wm,np.ones((3,3),np.uint8),iterations=1)
hs=cv2.cvtColor(big.astype(np.uint8),cv2.COLOR_BGR2HSV);hw=cv2.cvtColor(np.clip(wp,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV)
sel=(wm>0.99)&(hs[...,1]<30)&(hs[...,2]>190)&(hw[...,1]<25)&(hw[...,2]>200)
r=np.median(big[sel],0)/np.median(wp[sel],0);r=np.clip(r,0.85,1.08);print('gain',r,sel.sum());wp=wp*r
# fingers in front: skin in original within the stand area, connected to outside
hsv=hs;skin=((hsv[...,1]>50)&((hsv[...,0]<22)|(hsv[...,0]>170))&(hsv[...,2]>60)).astype(np.uint8)
inside=(wm>0.5).astype(np.uint8)
n,lab,stt,_=cv2.connectedComponentsWithStats(skin)
keep=np.zeros_like(skin)
outside=1-inside
for i in range(1,n):
    comp=(lab==i)
    if stt[i,4]>200 and (comp&(outside>0)).sum()>50 and (comp&(inside>0)).sum()>20: keep[comp]=1
keep=keep*inside
keep=cv2.morphologyEx(keep,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
f=cv2.GaussianBlur(keep.astype(np.float32),(0,0),0.8)
wm=cv2.GaussianBlur(wm,(0,0),0.7)*(1-f)
a=wm[...,None];wp=cv2.GaussianBlur(wp,(0,0),0.4)
o=np.clip(big*(1-a)+wp*a,0,255).astype(np.uint8)
if sc.shape[2]==4: o=np.dstack([o,sc[...,3]])
cv2.imwrite(out,o)
print('fingers px',int(keep.sum()))
