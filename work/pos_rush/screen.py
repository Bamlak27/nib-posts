import numpy as np, cv2
from scipy import ndimage as ndi
src=cv2.imread('source/pos_src.png',cv2.IMREAD_UNCHANGED)
dst=cv2.imread('work/pos_rush/pos_cut.png',cv2.IMREAD_UNCHANGED)
S=np.float32([[235,531],[735,534],[713,1421],[220,1412]])
D=np.float32([[163,505],[679,557],[593,1410],[84,1367]])
K=3
H=cv2.getPerspectiveTransform(S,D*K)
h,w=dst.shape[:2]
war=cv2.warpPerspective(src[...,:3],H,(w*K,h*K),flags=cv2.INTER_LINEAR)
war=cv2.resize(war,(w,h),interpolation=cv2.INTER_AREA)
# screen mask in dst
rgb=dst[...,:3].astype(int);a=dst[...,3]
dark=(rgb.sum(2)<110)&(a>200)
lab,n=ndi.label(dark);k=np.argmax(ndi.sum(dark,lab,range(1,n+1)))+1;bez=lab==k
scr=ndi.binary_fill_holes(bez)&~bez
lab2,n2=ndi.label(scr);scr=lab2==(np.argmax(ndi.sum(scr,lab2,range(1,n2+1)))+1);scr=ndi.binary_fill_holes(scr)
scr=ndi.binary_dilation(scr,iterations=1)
m=cv2.GaussianBlur(scr.astype(np.float32),(0,0),0.7)[...,None]
out=dst.copy()
out[...,:3]=(war*m+dst[...,:3]*(1-m)).astype(np.uint8)
cv2.imwrite('source/rush_pos.png',out)
bg=np.full((h,w,3),(211,231,243),np.uint8);al=out[...,3:4]/255.
cv2.imwrite('/tmp/scr_prev.jpg',(out[...,:3]*al+bg*(1-al)).astype(np.uint8))
