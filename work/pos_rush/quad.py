import numpy as np, cv2, sys
from scipy import ndimage as ndi
def quad(path):
    im=cv2.imread(path,cv2.IMREAD_UNCHANGED)
    rgb=im[...,:3].astype(int); a=im[...,3] if im.shape[2]==4 else np.full(im.shape[:2],255)
    dark=(rgb.sum(2)<110)&(a>200)
    lab,n=ndi.label(dark); sizes=ndi.sum(dark,lab,range(1,n+1)); k=np.argmax(sizes)+1
    bez=lab==k
    filled=ndi.binary_fill_holes(bez)
    scr=filled&~bez
    lab2,n2=ndi.label(scr); s2=ndi.sum(scr,lab2,range(1,n2+1)); scr=lab2==(np.argmax(s2)+1)
    scr=ndi.binary_fill_holes(scr)
    cnt,_=cv2.findContours(scr.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    c=max(cnt,key=cv2.contourArea)
    ap=cv2.approxPolyDP(c,0.02*cv2.arcLength(c,True),True).reshape(-1,2)
    return ap, scr.sum()
for p in sys.argv[1:]: print(p, quad(p))
