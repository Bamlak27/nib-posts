import cv2,numpy as np
S=1654/1254;W=1654;P='/home/claude/nib-posts/'
sc=cv2.imread(P+'work/qrnat/scene.png');ins=cv2.imread(P+'work/qrnat/insert.png');h,w=ins.shape[:2]
H=np.load(P+'work/qrnat/H.npy')
big=cv2.resize(sc,(W,W),interpolation=cv2.INTER_LANCZOS4)
K=2;M=np.diag([K*S,K*S,1.])@H
msk=np.zeros((h,w),np.uint8);r=6
cv2.rectangle(msk,(r,0),(w-r,h),255,-1);cv2.rectangle(msk,(0,r),(w,h),255,-1)
for cx in (r,w-r): cv2.circle(msk,(cx,r),r,255,-1,cv2.LINE_AA)
wp=cv2.resize(cv2.warpPerspective(ins,M,(W*K,W*K),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE),(W,W),interpolation=cv2.INTER_AREA).astype(np.float32)
wm=cv2.resize(cv2.warpPerspective(msk,M,(W*K,W*K)),(W,W),interpolation=cv2.INTER_AREA).astype(np.float32)/255
hs=cv2.cvtColor(big,cv2.COLOR_BGR2HSV);hw=cv2.cvtColor(np.clip(wp,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV)
sel=(wm>.99)&(hs[...,1]<30)&(hs[...,2]>170)&(hw[...,1]<25)&(hw[...,2]>200)
g=np.median(big[sel],0)/np.median(wp[sel],0);print('gain',g,sel.sum());wp*=np.clip(g,.8,1.1)
a=cv2.GaussianBlur(wm,(0,0),.7)[...,None]
wp=cv2.GaussianBlur(wp,(0,0),.45)
o=np.clip(big*(1-a)+wp*a,0,255).astype(np.uint8)
cv2.imwrite(P+'source/photo_qr_honey.png',o)
cv2.imwrite('/tmp/st2.png',cv2.resize(o[int(690*S):int(1070*S),int(620*S):int(920*S)],None,fx=1.8,fy=1.8,interpolation=cv2.INTER_CUBIC))
