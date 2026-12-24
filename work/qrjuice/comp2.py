import cv2,numpy as np
S=1654/1254;W=1654;P='/home/claude/nib-posts/'
sc=cv2.imread(P+'work/qrjuice/scene3.png');ins=cv2.imread(P+'work/qrjuice/insert.png');h,w=ins.shape[:2]
q=np.float32([[912.4000244140625, 819.2000122070312], [1114.9000244140625, 819.2000122070312], [1112.0999755859375, 1100.300048828125], [923.0999755859375, 1098.5999755859375]])
H=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),q.astype(np.float32))
big=cv2.resize(sc,(W,W),interpolation=cv2.INTER_LANCZOS4)
K=2;M=np.diag([K*S,K*S,1.])@H
wp=cv2.resize(cv2.warpPerspective(ins,M,(W*K,W*K),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE),(W,W),interpolation=cv2.INTER_AREA).astype(np.float32)
wm=cv2.resize(cv2.warpPerspective(np.full((h,w),255,np.uint8),M,(W*K,W*K)),(W,W),interpolation=cv2.INTER_AREA).astype(np.float32)/255
hs=cv2.cvtColor(big,cv2.COLOR_BGR2HSV);hw=cv2.cvtColor(np.clip(wp,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV)
sel=(wm>.99)&(hs[...,1]<30)&(hs[...,2]>190)&(hw[...,1]<25)&(hw[...,2]>200)
g=np.median(big[sel],0)/np.median(wp[sel],0);print('gain',g);wp*=np.clip(g,.85,1.1)
a=cv2.GaussianBlur(wm,(0,0),.7)[...,None]
o=np.clip(big*(1-a)+wp*a,0,255).astype(np.uint8)
cv2.imwrite(P+'source/photo_qr_juice2.png',o)
cv2.imwrite('/tmp/st2.png',cv2.resize(o[int(700*S):int(1070*S),int(870*S):int(1140*S)],None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC))
# lift the photo 60 grid px so the yellow footer and bee line clear the hand and stand; the counter front is reflected under the footer
d=int(60*S)
o=np.vstack([o[d:],o[-d:][::-1]])
cv2.imwrite(P+'source/photo_qr_juice2.png',o);print(o.shape)
