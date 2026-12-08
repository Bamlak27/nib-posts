import cv2,numpy as np
g=cv2.imread('gpt_b.png').astype(np.float32);H,W=g.shape[:2]
ui=cv2.imread('ui_nib.jpg')[:2440];UW=ui.shape[1]
GREY=tuple(int(v) for v in ui[1545,40])  # UI page background
print('grey',GREY)
def solid(h,col): a=np.zeros((h,UW,3),np.uint8);a[:]=col;return a
SPLIT=1545
back=ui[:SPLIT]
seat=solid(240,GREY)
ROW2END=1850
front=np.vstack([solid(100,GREY),ui[SPLIT:ROW2END],solid(60,GREY),ui[ROW2END:],solid(58,(255,255,255))])
hb=front.shape[0]-30;cv2.rectangle(front,(UW//2-170,hb-7),(UW//2+170,hb+7),(40,40,40),-1)
TL,TR=(517,172),(826,170);BBL,BBR=(424,642),(762,668);FTL,FTR=(333,699),(627,730);BL,BR=(267,1047),(576,1078)
K=3;acc=np.zeros((H*K,W*K,3),np.float32);al=np.zeros((H*K,W*K),np.float32)
def put(strip,quad,shade):
    global acc,al
    h,w=strip.shape[:2];src=np.float32([[0,0],[w,0],[w,h],[0,h]]);M=cv2.getPerspectiveTransform(src,np.float32(quad)*K)
    img=strip.astype(np.float32)*shade[:,None,None]
    wi=cv2.warpPerspective(img,M,(W*K,H*K),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
    wm=cv2.warpPerspective(np.ones((h,w),np.float32),M,(W*K,H*K),flags=cv2.INTER_LINEAR)
    acc=acc*(1-wm[...,None])+wi*wm[...,None];al=np.maximum(al,wm)
n=90
sb=np.ones(back.shape[0],np.float32);sb[-n:]=np.linspace(1,.95,n)
ss=0.92+0.02*np.sin(np.linspace(0,np.pi,seat.shape[0]))
sf=np.ones(front.shape[0],np.float32);sf[:n]=np.linspace(.95,1,n)
put(back,[TL,TR,BBR,BBL],sb);put(seat,[BBL,BBR,FTR,FTL],ss.astype(np.float32));put(front,[FTL,FTR,BR,BL],sf)
acc=cv2.resize(acc,(W,H),interpolation=cv2.INTER_AREA);al=cv2.resize(al,(W,H),interpolation=cv2.INTER_AREA)
from scipy import ndimage as ndi
scr=(ndi.binary_fill_holes(cv2.imread('gpt_b_scr.png',0)>0)*255).astype(np.uint8);cv2.imwrite('gpt_b_scr_filled.png',scr)
a=cv2.GaussianBlur((scr>0).astype(np.float32),(0,0),0.8)
miss=((scr>0)&(al<0.98)).astype(np.uint8)
acc8=cv2.inpaint(np.clip(acc,0,255).astype(np.uint8),miss,5,cv2.INPAINT_TELEA).astype(np.float32)
# keep a hint of ChatGPT's curvature shading: multiply by its low-frequency luminance ratio
lum=cv2.cvtColor(g.astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)
out=g*(1-a[...,None])+acc8*a[...,None]
cv2.imwrite('gpt_b_ui.png',np.clip(out,0,255).astype(np.uint8))
