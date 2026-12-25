import cv2, numpy as np
src=open('work/qrf3/recolor.py').read()
src=src[:src.index('def apply(')].replace("np.save('/tmp/m.npy',np.stack([m,ap]))","")
exec(src)
from cv2.ximgproc import guidedFilter
# precise hand mask (GrabCut), so no old colour is left around the fingers
hp=poly([(968,1305),(1000,1268),(1075,1228),(1135,1180),(1185,1122),(1232,1112),(1272,1135),(1286,1180),(1262,1222),(1200,1250),(1105,1295),(1035,1325),(985,1340)])
seed=((h<=15)&(v>=130)&(sa>=60)&(sa<=200)).astype(np.uint8)*255
gc=np.full((H,W),cv2.GC_BGD,np.uint8)
gc[cv2.dilate(hp,K(17))>0]=cv2.GC_PR_BGD
gc[hp>0]=cv2.GC_PR_FGD
gc[(cv2.erode(hp,K(15))>0)&(seed>0)]=cv2.GC_FGD
gc[stand>0]=cv2.GC_BGD
cv2.setRNGSeed(1)
cv2.grabCut(im,gc,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
hand=((gc==cv2.GC_FGD)|(gc==cv2.GC_PR_FGD)).astype(np.uint8)*255
hand=cv2.morphologyEx(hand,cv2.MORPH_OPEN,K(3))
hand=cv2.erode(hand,K(5))
stand=poly([(590,912),(960,912),(950,1470),(968,1472),(950,1503),(546,1488)])
# rebuild garment masks without the old rectangular hand cut-out
apfull=poly([(1140,640),(1163,640),(1158,690),(1122,835),(1420,835),(1383,690),(1368,640),(1392,645),(1440,715),(1468,830),(1497,900),(1512,1040),(1490,1120),(1450,1180),(1400,1300),(1385,1440),(958,1440),(962,1340),(1018,1260),(1028,968),(1056,898),(1092,775)])
near=poly([(955,1080),(1330,1080),(1330,1380),(955,1380)])
yellow=(((h>=16)&(h<=40)&(sa>=150)&(v>=90))).astype(np.uint8)*255
m=m|(yellow&near&cv2.dilate(torso,K(25)))
skinlike=((h<=19)&(v>=128)).astype(np.uint8)*255
skinlike=cv2.morphologyEx(skinlike,cv2.MORPH_OPEN,K(3))
ap=((apfull>0)&(m==0)&(skinlike==0)).astype(np.uint8)*255
U=cv2.morphologyEx(m|ap,cv2.MORPH_CLOSE,K(11))
U=U|(cv2.dilate(U,K(5))&(((h>=12)&(h<=40)&(sa>=110)&(cv2.dilate(m,K(7))>0)).astype(np.uint8)*255))
U[(hand>0)|(stand>0)|(cup>0)]=0
U[(skinlike>0)&(poly([(1100,640),(1440,640),(1440,840),(1100,840)])>0)&(m==0)]=0
guide=im.astype(np.float32)/255
def gf(x,r,e): return np.clip(guidedFilter(guide,x.astype(np.float32),r,e),0,1)
A=gf(U/255.0,4,4e-4)
A=np.clip((A-0.08)/0.84,0,1)
A[cv2.erode(U,K(9))>0]=1
A*=1-gf(hand/255.0,3,1e-4)
A[cv2.erode(stand,K(3))>0]=0
A[cup>0]=0
ws=gf((m>0),3,4e-4); wa=gf((ap>0),3,4e-4); ws=ws/(ws+wa+1e-6)
ws=np.clip((ws-0.5)*1.6+0.5,0,1)
lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(np.float32); L=lab[...,0]
def lab_of(rgb): return cv2.cvtColor(np.uint8([[rgb[::-1]]]),cv2.COLOR_BGR2LAB)[0,0].astype(np.float32)
def recolour(core,rgb,contrast,light):
    t=lab_of(rgb); mean=np.median(L[core])
    d=L-mean
    out=np.empty_like(lab)
    out[...,0]=np.clip(t[0]*light+d*contrast,6,235)
    k=np.clip(0.55+0.45*out[...,0]/max(t[0],1),0.6,1.15)
    for i in (1,2): out[...,i]=128+(t[i]-128)*k
    return cv2.cvtColor(out.astype(np.uint8),cv2.COLOR_LAB2BGR).astype(np.float32)
T=recolour(cv2.erode(m,K(9))>0,(34,108,116),0.82,1.0)
C=recolour(cv2.erode(ap,K(9))>0,(56,55,58),0.95,1.0)
new=T*ws[...,None]+C*(1-ws[...,None])
# fine grain so the flat areas keep photo texture
g=L-cv2.GaussianBlur(L,(0,0),1.2)
new=np.clip(new+g[...,None]*0.35,0,255)
out=im*(1-A[...,None])+new*A[...,None]
# defringe: any leftover mustard next to the clothes becomes the new colour
o8=np.clip(out,0,255).astype(np.uint8); hh,ss,vv=cv2.split(cv2.cvtColor(o8,cv2.COLOR_BGR2HSV))
fr=((hh>=17)&(hh<=40)&(ss>=130)&(vv>=90)&(cv2.dilate(U,K(7))>0)&(cv2.dilate(m,K(9))>0)&(cup==0)&(cv2.erode(hand,K(5))==0)).astype(np.uint8)*255
fr[(poly([(546,900),(958,900),(950,1500),(546,1500)])>0)]=0
fr=cv2.GaussianBlur(cv2.dilate(fr,K(3)),(3,3),0).astype(np.float32)[...,None]/255
fr[cv2.erode(hand,K(5))>0]=0
ol=cv2.cvtColor(o8,cv2.COLOR_BGR2LAB).astype(np.float32); tl=lab_of((34,108,116))
ol[...,0]*=0.68; ol[...,1]=tl[1]; ol[...,2]=tl[2]
F=cv2.cvtColor(np.clip(ol,0,255).astype(np.uint8),cv2.COLOR_LAB2BGR).astype(np.float32)
out=out*(1-fr)+F*fr
cv2.imwrite('source/photo_qr_cafe_f3q.png',np.clip(out,0,255).astype(np.uint8))
