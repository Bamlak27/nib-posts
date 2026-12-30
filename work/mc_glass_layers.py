import cv2,numpy as np,sys
D=sys.argv[1]; r=lambda n:cv2.imread(f'{D}/mcp-claude-in-chrome-blob-{n}.png')[:855,:855,:3]
o=np.zeros((1140,1710,3),np.uint8)
o[285:,855:]=r('1798621330406-8xud8a-7071a122'); o[285:,:855]=r('1798621330407-n666b4-58eefbce')
o[:855,:855]=r('1798621330404-b0bnm4-5d2009ee'); o[:855,855:]=r('1798621330404-15jwuq-a6d87216')
# true offset of the second row (300 css px = 270 device px)
o2=np.zeros((1125,1710,3),np.uint8); o2[270:,855:]=r('1798621330406-8xud8a-7071a122'); o2[270:,:855]=r('1798621330407-n666b4-58eefbce'); o2[:855]=o[:855]
s=cv2.absdiff(r('1798621330407-n666b4-58eefbce')[:500],o[270:770,:855]).mean(); print('tile overlap diff',s)
# blank the tiny red rooftop sign and calm its red reflection
q=o2[528:560,1475:1525].astype(np.float32); rd=cv2.GaussianBlur(np.clip((q[...,2]-q[...,1]-60)/40,0,1),(0,0),1.5)[...,None]; o2[528:560,1475:1525]=(q*(1-rd)+np.array([92,72,58],np.float32)*rd)
h=cv2.cvtColor(o2,cv2.COLOR_BGR2HSV).astype(np.float32); z=np.zeros(o2.shape[:2],np.float32); z[812:,1330:]=1; z=cv2.GaussianBlur(z,(0,0),6)
off=(((h[...,0]<9)|(h[...,0]>150)|((h[...,0]>85)&(h[...,0]<135))).astype(np.float32)); off=cv2.GaussianBlur(off,(0,0),3)*z
h[...,1]*=1-.75*off; o2=cv2.cvtColor(h.clip(0,255).astype(np.uint8),cv2.COLOR_HSV2BGR)
cv2.imwrite('source/photo_mc_glass_city.jpg',o2,[1,95])
w=cv2.imread('source/mc_glass_woman.png',-1); a=w[...,3].astype(np.float32)/255; H,W=a.shape
yy=np.mgrid[0:H,0:W][0]; head=np.clip((985-yy)/60,0,1)
hs=cv2.cvtColor(w[...,:3],cv2.COLOR_BGR2HSV); b=w[...,0].astype(int); 
hand=np.zeros((H,W),np.uint8); y0,y1,x0,x1=955,1325,1338,1552
gc=np.full((y1-y0,x1-x0),cv2.GC_PR_BGD,np.uint8); c=w[y0:y1,x0:x1,:3]; sk=(hs[y0:y1,x0:x1,1]<175)&(c[...,2]>90)
gc[sk]=cv2.GC_PR_FGD; gc[cv2.erode(sk.astype(np.uint8),np.ones((9,9)))>0]=cv2.GC_FGD; gc[hs[y0:y1,x0:x1,1]>225]=cv2.GC_BGD
cv2.grabCut(c.copy(),gc,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
f=((gc==1)|(gc==3)).astype(np.uint8); f=cv2.morphologyEx(cv2.morphologyEx(f,cv2.MORPH_OPEN,np.ones((5,5))),cv2.MORPH_CLOSE,np.ones((9,9)))
n,l,st,_=cv2.connectedComponentsWithStats(f); f=(l==1+st[1:,4].argmax()).astype(np.uint8)*255; hand[y0:y1,x0:x1]=f
hand=cv2.GaussianBlur(hand,(0,0),1.2).astype(np.float32)/255
hn=w.copy(); hn[...,3]=(a*hand*255).astype(np.uint8); cv2.imwrite('source/mc_glass_woman_hand.png',hn)
fr=w.copy(); fr[...,3]=(a*head*255).astype(np.uint8); cv2.imwrite('source/mc_glass_woman_front.png',fr)
