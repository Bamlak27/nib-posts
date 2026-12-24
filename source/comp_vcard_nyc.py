# scene + exact NIB Virtual Card screen (green key), plus blurred plate and cut-out for the card-window effect
import cv2,numpy as np
S='source/'
raw=cv2.imread(S+'vcard_nyc_raw.png'); K=2
im=cv2.resize(raw,None,fx=K,fy=K,interpolation=cv2.INTER_LANCZOS4)
f=im.astype(np.float32); b,g,r=f[...,0],f[...,1],f[...,2]
key=np.clip((g-np.maximum(r,b)-15)/95,0,1)
box=np.zeros(key.shape,np.float32); box[255*K:597*K,724*K:891*K]=1; key*=box
x0,x1,y0,y1=732*K-2,883*K+2,264*K-2,588*K+2; w,h=x1-x0,y1-y0
ui=cv2.imread('../in/vcard_ui.jpg')[:1086]                      # Android nav bar cropped
need=int(round(540*h/w))-ui.shape[0]
pad=np.full((need,540,3),ui[6,270],np.uint8); ui=np.vstack([pad,ui])  # status-bar space so the notch clears the title
print('pad',need)
ui=cv2.resize(ui,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)
lay=f.copy(); lay[y0:y1,x0:x1]=ui
f[...,1]=np.where(box>0,np.minimum(g,np.maximum(r,b)*1.02),g)    # despill
out=(f*(1-key[...,None])+lay*key[...,None]).clip(0,255).astype(np.uint8)
cv2.imwrite(S+'photo_vcard_nyc.png',out)
m=cv2.imread('../up/mask.png',0)
m[255*K:597*K,724*K:891*K]=np.maximum(m[255*K:597*K,724*K:891*K],(key[255*K:597*K,724*K:891*K]*255).astype(np.uint8))
# phone + hand: the auto mask drops them, so use the phone outline and GrabCut for hand/forearm
cx0,cy0,cx1,cy1=1330,440,1990,2048
crop=out[cy0:cy1,cx0:cx1]; phone=np.zeros(m.shape,np.uint8)
def rr(im,x0,y0,x1,y1,R,v):
    cv2.rectangle(im,(x0+R,y0),(x1-R,y1),v,-1); cv2.rectangle(im,(x0,y0+R),(x1,y1-R),v,-1)
    for x,y in((x0+R,y0+R),(x1-R,y0+R),(x0+R,y1-R),(x1-R,y1-R)): cv2.circle(im,(x,y),R,v,-1,cv2.LINE_AA)
M=cv2.getPerspectiveTransform(np.float32([[0,0],[342,0],[342,683],[0,683]]),np.float32([[1445,512],[1780,512],[1786,1193],[1448,1193]]))
big=np.zeros((684,343),np.uint8); rr(big,0,0,342,683,52,255); phone=cv2.warpPerspective(big,M,(2048,2048),flags=cv2.INTER_LINEAR)
hsv=cv2.cvtColor(crop,cv2.COLOR_BGR2HSV); B,G,R=[crop[...,i].astype(int) for i in range(3)]
gc=np.full(crop.shape[:2],cv2.GC_BGD,np.uint8)
yy,xx=np.mgrid[cy0:cy1,cx0:cx1]
zone=((xx>1770)&(xx<1850)&(yy>765)&(yy<1130))|((yy>1150)&(yy<1640)&(xx<1720))|((yy>=1600)&(xx<1420))
gc[zone]=cv2.GC_PR_BGD
skin=(R-B>62)&(hsv[...,1]>85)&zone; gc[skin]=cv2.GC_PR_FGD
gc[cv2.erode(skin.astype(np.uint8),np.ones((13,13)))>0]=cv2.GC_FGD
gc[(m[cy0:cy1,cx0:cx1]>235)]=cv2.GC_FGD
gc[phone[cy0:cy1,cx0:cx1]>128]=cv2.GC_FGD
cv2.grabCut(crop,gc,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
fg=((gc==1)|(gc==3)).astype(np.uint8)
fg=cv2.morphologyEx(cv2.morphologyEx(fg,cv2.MORPH_OPEN,np.ones((5,5))),cv2.MORPH_CLOSE,np.ones((7,7)))
n,l,st,_=cv2.connectedComponentsWithStats(fg)
fg=np.isin(l,[i for i in range(1,n) if st[i,4]>3000]).astype(np.uint8)*255
fg=cv2.GaussianBlur(cv2.erode(fg,np.ones((3,3))),(0,0),1.6)
m=np.clip((m.astype(np.float32)-70)/130*255,0,255).astype(np.uint8)
m[cy0:cy1,cx0:cx1]=np.maximum(m[cy0:cy1,cx0:cx1],fg); m=np.maximum(m,phone)
cv2.imwrite(S+'photo_vcard_nyc_cut.png',np.dstack([out,m]))
sm=cv2.resize(out,(512,512),interpolation=cv2.INTER_AREA); mm=cv2.dilate((cv2.resize(m,(512,512))>20).astype(np.uint8)*255,np.ones((15,15)))
pl=cv2.inpaint(sm,mm,7,cv2.INPAINT_TELEA)
pl=cv2.copyMakeBorder(pl,160,0,60,60,cv2.BORDER_REFLECT); pl=cv2.GaussianBlur(pl,(0,0),4)
cv2.imwrite(S+'photo_vcard_nyc_plate.jpg',cv2.resize(pl,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC),[1,93])
