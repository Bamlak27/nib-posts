import cv2,numpy as np
S=1654/1254;W=1654;P='/home/claude/nib-posts/'
sc=cv2.imread('scene.png');ins=cv2.imread('insert.png')
# ChatGPT's stand is a little taller than the real paper: lengthen only blank paper bands so the QR stays square
def st(a,n):return cv2.resize(a,(a.shape[1],n),interpolation=cv2.INTER_CUBIC)
b=ins[622:670].copy();ins[622:670]=cv2.GaussianBlur(cv2.medianBlur(b,31),(0,0),18)
ins=np.vstack([ins[:624],st(ins[624:668],100),ins[668:1008],st(ins[1008:],80)]);h,w=ins.shape[:2];print(w,h)
q=np.float32([[989.6,585.4],[1149.8,585.4],[1150.6,831.6],[990.2,831.6]])
H=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),q);np.save('H.npy',H)
big=cv2.resize(sc,(W,W),interpolation=cv2.INTER_LANCZOS4)
K=2;M=np.diag([K*S,K*S,1.])@H
msk=np.full((h,w),255,np.uint8)
wp=cv2.resize(cv2.warpPerspective(ins,M,(W*K,W*K),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE),(W,W),interpolation=cv2.INTER_AREA).astype(np.float32)
wm=cv2.resize(cv2.warpPerspective(msk,M,(W*K,W*K)),(W,W),interpolation=cv2.INTER_AREA).astype(np.float32)/255
hs=cv2.cvtColor(big,cv2.COLOR_BGR2HSV);hw=cv2.cvtColor(np.clip(wp,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV)
sel=(wm>.99)&(hs[...,1]<30)&(hs[...,2]>170)&(hw[...,1]<25)&(hw[...,2]>200)
g=np.median(big[sel],0)/np.median(wp[sel],0);print('gain',g,sel.sum());wp*=np.clip(g,.8,1.1)
a=cv2.GaussianBlur(wm,(0,0),.7)[...,None];wp=cv2.GaussianBlur(wp,(0,0),.4)
o=np.clip(big*(1-a)+wp*a,0,255).astype(np.uint8)
# lift the photo and lengthen the plain counter front so it runs under the footer with no seam
up=int(round(56*S));y0=int(940*S);pan=cv2.resize(o[y0:],(W,W-y0+up),interpolation=cv2.INTER_CUBIC)
f=np.vstack([o[up:y0],pan]);print(f.shape);cv2.imwrite(P+'source/photo_qr_genna.png',f)
cv2.imwrite('/home/claude/w/st2.png',cv2.resize(o[int(560*S):int(860*S),int(780*S):int(1180*S)],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC))
