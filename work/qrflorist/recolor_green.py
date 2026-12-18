import cv2,numpy as np,sys
hexc=sys.argv[1] if len(sys.argv)>1 else '0a552c'
r,g_,b=[int(hexc[i:i+2],16) for i in (0,2,4)]
TH,TS,TV=[float(x) for x in cv2.cvtColor(np.uint8([[[b,g_,r]]]),cv2.COLOR_BGR2HSV)[0,0]];print('target hsv',TH,TS,TV)
sc=cv2.imread('scene_book_v1.png');hsv=cv2.cvtColor(sc,cv2.COLOR_BGR2HSV).astype(np.float32)
g=((hsv[...,0]>40)&(hsv[...,0]<88)&(hsv[...,1]>70)&(hsv[...,2]>18)).astype(np.uint8)
g[:,800:]=0;g[:340,600:]=0
n,lab,st,_=cv2.connectedComponentsWithStats(cv2.morphologyEx(g,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)))
keep=np.zeros_like(g)
for i in range(1,n):
    if st[i,4]>1500: keep[lab==i]=1
poly=np.array([(135,548),(200,490),(262,420),(250,330),(262,230),(310,170),(420,168),(480,212),(492,320),(470,392),(520,470),(595,540),(612,590),(560,640),(255,640),(255,612)],np.int32)
hz=np.zeros_like(g);cv2.fillPoly(hz,[poly],1)
strap=np.zeros_like(g);strap[470:640,250:305]=1;strap[500:640,500:562]=1
V=hsv[...,2]
hij=(keep>0)&(hz>0)&~((strap>0)&(V<70));apr=(keep>0)&~hij
tail=((hsv[...,0]>40)&(hsv[...,0]<88)&(hsv[...,1]>50)&(hsv[...,2]>12)).astype(np.uint8);tail[:900]=0;tail[:,300:]=0
apr=apr|(tail>0)
out=hsv.copy()
for m in (hij,apr):
    medV=np.median(V[m]);medS=np.median(hsv[...,1][m]);gv=TV/medV
    out[...,0][m]=TH;out[...,1][m]=np.clip(hsv[...,1][m]*(TS/medS),0,255);out[...,2][m]=np.clip(V[m]*gv,0,TV*1.5)
res=cv2.cvtColor(out.astype(np.uint8),cv2.COLOR_HSV2BGR)
M=(hij|apr).astype(np.uint8)
inner=cv2.erode(M,np.ones((5,5),np.uint8)).astype(np.float32)
a=np.maximum(cv2.GaussianBlur(inner,(0,0),1.0),0.55*cv2.GaussianBlur(M.astype(np.float32),(0,0),1.0))[...,None]
o=np.clip(sc*(1-a)+res*a,0,255).astype(np.uint8)
cv2.imwrite('scene_book.png',o)
for m,nm in((hij,'hijab'),(apr,'apron')): print(nm,'#%02x%02x%02x'%tuple(int(v) for v in np.median(o[m],0)[::-1]))
