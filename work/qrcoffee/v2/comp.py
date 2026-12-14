import cv2,numpy as np
S=1654/1254;W=1654
st=cv2.imread('../../qrshop/NIB_QR_Scan.png');ins=st[266:1300,138:882].astype(np.float32)
sc=cv2.imread('scene.png');H=np.load('H.npy')
big=cv2.resize(sc,(W,W),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
K=2;MK=np.diag([K*S,K*S,1.0])@H
wp=cv2.warpPerspective(ins,MK,(W*K,W*K),flags=cv2.INTER_CUBIC)
wm=cv2.warpPerspective(np.ones(ins.shape[:2],np.float32),MK,(W*K,W*K))
wp=cv2.resize(wp,(W,W),interpolation=cv2.INTER_AREA);wm=cv2.resize(wm,(W,W),interpolation=cv2.INTER_AREA)
wm=cv2.erode(wm,np.ones((3,3),np.uint8),iterations=2)
hs=cv2.cvtColor(big.astype(np.uint8),cv2.COLOR_BGR2HSV);hw=cv2.cvtColor(np.clip(wp,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV)
sel=(wm>0.99)&(hs[...,1]<30)&(hs[...,2]>190)&(hw[...,1]<25)&(hw[...,2]>200)
r=np.median(big[sel],0)/np.median(wp[sel],0);print('gain',r,sel.sum());wp=wp*r
wm=cv2.GaussianBlur(wm,(0,0),0.8)
a=wm[...,None];wp=cv2.GaussianBlur(wp,(0,0),0.45)
o=np.clip(big*(1-a)+wp*a,0,255).astype(np.uint8)
cv2.imwrite('../../../source/photo_qr_coffee2.png',o)
cv2.imwrite('/tmp/cc.jpg',o[int(540*S):int(1060*S),int(480*S):int(850*S)])
