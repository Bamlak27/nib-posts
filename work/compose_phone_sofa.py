# usage: compose_phone_sofa.py fixed.png bg.png out.png
import sys, cv2, numpy as np
im=cv2.imread(sys.argv[1]); bg=cv2.imread(sys.argv[2])
s,tx,ty=0.80,14,82
# backdrop = near-white connected to the border, plus large enclosed white gaps
nw=((im.min(axis=2)>=182)&((im.max(axis=2).astype(int)-im.min(axis=2))<14)).astype(np.uint8)
ff=np.zeros_like(nw)
_,lab,st,_=cv2.connectedComponentsWithStats(nw,4)
ids=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
back=np.isin(lab,list(ids)).astype(np.uint8)*255
# shoes are pale and must stay solid
SHOES=([[806,1150],[822,1128],[840,1096],[880,1092],[900,1100],[915,1140],[945,1188],[940,1212],[885,1214],[830,1185],[806,1168]],[[1040,1158],[1062,1150],[1080,1118],[1108,1100],[1135,1112],[1185,1160],[1220,1188],[1217,1212],[1150,1220],[1060,1215],[1040,1200]])
# keep the phone screen out of the backdrop
cv2.fillPoly(back,[np.array([[121,68],[478,105],[655,1070],[297,1050]])],0)
# floor shadow: every pale pixel in the floor strip belongs to the backdrop
floor=(im.min(axis=2)>=165).astype(np.uint8)*255; floor[:1000]=0
floor[:1060,:345]=0
floor[:,:230]=back[:,:230]
back=np.maximum(back,floor)
for poly in SHOES: cv2.fillPoly(back,[np.array(poly)],0)
back=cv2.GaussianBlur(back,(0,0),1.0).astype(np.float32)[...,None]/255
M=np.float32([[s,0,tx],[0,s,ty]])
w=cv2.warpAffine(im,M,(1254,1254),flags=cv2.INTER_AREA,borderValue=(255,255,255))
a=cv2.warpAffine(back,M,(1254,1254),borderValue=1.0)[...,None]
white=np.clip(w.astype(np.float32)*(255/239),0,255)
out=w*(1-a)+(white*bg/255)*a
cv2.imwrite(sys.argv[3],out.round().astype(np.uint8))
