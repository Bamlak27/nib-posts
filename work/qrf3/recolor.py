import cv2, numpy as np
im=cv2.imread('source/photo_qr_cafe_f3n.png'); H,W=im.shape[:2]; s=W/1654
def poly(p):
    m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[(np.array(p)*s).astype(np.int32)],255); return m
hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); h,sa,v=cv2.split(hsv)
K=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
stand=poly([(590,912),(964,912),(955,1470),(968,1472),(950,1503),(546,1488)])
cup=poly([(1372,1330),(1385,1320),(1430,1315),(1540,1315),(1585,1322),(1598,1335),(1585,1430),(1570,1450),(1562,1470),(1320,1470),(1325,1385),(1350,1370),(1372,1372)])
for c,ax in (((1484,1332),(114,18)),((1486,1500),(176,56))):
    cv2.ellipse(cup,(int(c[0]*s),int(c[1]*s)),(int(ax[0]*s),int(ax[1]*s)),0,0,360,255,-1)
# sweater: mustard yellow inside the torso
torso=poly([(1100,668),(1190,700),(1370,700),(1440,672),(1570,715),(1640,800),(1654,1000),(1654,1240),(1590,1350),(1400,1340),(1300,1290),(1200,1240),(1000,1340),(955,1340),(955,915),(876,915),(890,830),(940,730),(1030,690)])
m=((h>=14)&(h<=34)&(sa>=165)&(v>=60)).astype(np.uint8)*255
m=cv2.bitwise_and(m,torso); m[(stand>0)|(cup>0)]=0
# fill knit shadows, keep big pieces
m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,K(11))
soft=((h>=12)&(h<=36)&(sa>=130)).astype(np.uint8)*255
m=cv2.bitwise_and(m,soft|cv2.erode(m,K(5)))
n,l,st,_=cv2.connectedComponentsWithStats(m)
m=(np.isin(l,[i for i in range(1,n) if st[i,4]>1500])*255).astype(np.uint8)
gc=np.full((H,W),cv2.GC_BGD,np.uint8)
gc[cv2.dilate(m,K(41))>0]=cv2.GC_PR_BGD
gc[(cv2.dilate(m,K(9))>0)]=cv2.GC_PR_FGD
gc[cv2.erode(m,K(9))>0]=cv2.GC_FGD
gc[(stand>0)|(cup>0)]=cv2.GC_BGD
cv2.setRNGSeed(1)
cv2.grabCut(im,gc,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK)
g=(((gc==cv2.GC_FGD)|(gc==cv2.GC_PR_FGD))&(h>=12)&(h<=40)&(sa>=90)).astype(np.uint8)*255
g=cv2.morphologyEx(g,cv2.MORPH_CLOSE,K(5))
m=g|m
for _ in range(3): m=m|(cv2.dilate(m,K(3))&(((h>=14)&(h<=40)&(sa>=100)).astype(np.uint8)*255))
m[(stand>0)|(cup>0)]=0
nohand=poly([(960,1335),(975,1285),(1070,1230),(1130,1180),(1180,1110),(1240,1100),(1258,1150),(1245,1225),(1190,1255),(1090,1305),(985,1345)])
m[nohand>0]=0
# apron
ap=poly([(1140,640),(1163,640),(1158,690),(1122,835),(1420,835),(1383,690),(1368,640),(1392,645),(1440,715),(1468,830),(1497,900),(1512,1040),(1490,1120),(1450,1180),(1400,1300),(1375,1440),(958,1440),(962,1340),(1018,1260),(1028,968),(1056,898),(1092,775)])
hand=poly([(972,1300),(1000,1275),(1070,1240),(1130,1190),(1180,1125),(1235,1120),(1272,1142),(1282,1180),(1250,1225),(1190,1245),(1100,1290),(1030,1320),(985,1335)])
skin=((h<=16)&(v>=110)&(sa>=80)).astype(np.uint8)*255
ap[(stand>0)|(cup>0)|(m>0)]=0
ap[(hand>0)&(skin>0)]=0
ap[(skin>0)&(v>150)]=0
ap[nohand>0]&=np.where(((h<=20)&(v>=95))[nohand>0],0,255).astype(np.uint8)
np.save('/tmp/m.npy',np.stack([m,ap]))
def apply(img,mask,hue,sm,vm):
    a=cv2.GaussianBlur(mask,(3,3),0).astype(np.float32)[...,None]/255
    x=cv2.cvtColor(img,cv2.COLOR_BGR2HSV).astype(np.float32)
    if hue is not None: x[...,0]=hue
    x[...,1]*=sm; x[...,2]*=vm
    y=cv2.cvtColor(np.clip(x,0,255).astype(np.uint8),cv2.COLOR_HSV2BGR)
    return np.clip(img*(1-a)+y*a,0,255).astype(np.uint8)
out=apply(im,m,94,0.78,0.66)
out=apply(out,ap,110,0.14,0.85)
cv2.imwrite('source/photo_qr_cafe_f3p.png',out)
