import cv2,numpy as np
from scipy import ndimage as ndi
sc=cv2.imread('scene.png').astype(np.float32)
st=cv2.imread('NIB_QR_Scan.png')
H,W=sc.shape[:2];K=3
src=np.float32([[138,266],[882,266],[882,1300],[138,1300]])
q=np.float32([[420,748],[542.5,739.5],[577,943],[463.8,953]])
M=cv2.getPerspectiveTransform(src,q*K)
wp=cv2.warpPerspective(st,M,(W*K,H*K),flags=cv2.INTER_CUBIC)
mk=np.zeros(st.shape[:2],np.float32);mk[266:1300,138:882]=1
wm=cv2.warpPerspective(mk,M,(W*K,H*K))
wp=cv2.resize(wp,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)
wm=cv2.resize(wm,(W,H),interpolation=cv2.INTER_AREA)
# match tone: slight warmth & brightness of scene paper
hsv=cv2.cvtColor(wp.clip(0,255).astype(np.uint8),cv2.COLOR_BGR2HSV).astype(np.float32)
hsv[...,1]*=1.12;wp=cv2.cvtColor(hsv.clip(0,255).astype(np.uint8),cv2.COLOR_HSV2BGR).astype(np.float32)
wp=wp*np.array([0.97,0.99,1.02])*0.98
wp=cv2.GaussianBlur(wp,(0,0),0.6)
# fingers: skin mask
b,g,r=sc[...,0],sc[...,1],sc[...,2]
skin=((r-g)>=12)&((g-b)<1.6*(r-g)+10)&(r>70)&(r>b+20)&(r<205)&((r+g+b)<520)
skin=ndi.binary_closing(skin,np.ones((3,3)))
box=np.zeros_like(skin);box[840:965,385:478]=1;skin&=box.astype(bool)
qmask=wm>0.5
lab,n=ndi.label(skin);keep=np.zeros_like(skin)
out_q=~ndi.binary_dilation(qmask,iterations=2)
for i in range(1,n+1):
    c=lab==i
    if c.sum()>2500 and (c&out_q).any(): keep|=c
fing=ndi.binary_fill_holes(keep)&qmask
fing=cv2.GaussianBlur(fing.astype(np.float32),(0,0),0.8)
a=(wm*(1-fing))[...,None]
o=sc*(1-a)+wp*a
cv2.imwrite('scene_comp.png',o.clip(0,255).astype(np.uint8))
cv2.imwrite('fing.png',(fing*255).astype(np.uint8))
