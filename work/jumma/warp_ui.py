import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
S=2.5
ui=cv2.imread('ui_halal.jpg');UW=ui.shape[1]
GREY=(244,244,244)
def solid(h,col): a=np.zeros((h,UW,3),np.uint8);a[:]=col[::-1];return a
# --- status bar: replicate top row, draw time / signal / battery
SB=113
sb=cv2.copyMakeBorder(ui[:1,:],SB-1,0,0,0,cv2.BORDER_REPLICATE)
pil=Image.fromarray(sb[:,:,::-1]);d=ImageDraw.Draw(pil)
dk=(29,29,29)
ft=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',50)
d.text((96,SB//2+4),"9:41",font=ft,fill=dk,anchor='lm')
sb=np.array(pil)[:,:,::-1].copy()
SPLIT=1562
back=np.vstack([sb,ui[:SPLIT]])
seat=solid(260,GREY)
GAPROW=1862  # grey gap between grid row 2 and "Promo"
front=np.vstack([solid(110,GREY),ui[SPLIT:GAPROW],solid(60,GREY),ui[GAPROW:],solid(47,(255,255,255))])
# home indicator
hb=front.shape[0]-52;cv2.rectangle(front,(UW//2-180,hb-7),(UW//2+180,hb+7),(40,40,40),-1)
cv2.imwrite('strip_back.png',back);cv2.imwrite('strip_front.png',front)
print('rows back',back.shape[0],'front',front.shape[0])
# --- quads in source px
TL,TR=(256,119),(431,117)
BBL,BBR=(302,404),(479,386)
FTL,FTR=(363,432),(529,417)
BL=(397,620)
# BR: intersect right front line with bottom line
# right line x=535+0.154(y-452); bottom y=620-0.16(x-397)
x=535;
for _ in range(50): y=620-0.16*(x-397); x=535+0.154*(y-452)
BR=(x,y);print('BR',BR)
chair=cv2.imread('chair_recol.png').astype(np.float32);BH,BW=chair.shape[:2]
K=2
acc=np.zeros((BH*K,BW*K,3),np.float32);al=np.zeros((BH*K,BW*K),np.float32)
def put(strip,quad,shade=None):
    h,w=strip.shape[:2]
    src=np.float32([[0,0],[w,0],[w,h],[0,h]]);dst=np.float32(quad)*S*K
    M=cv2.getPerspectiveTransform(src,dst)
    img=strip.astype(np.float32)
    if shade is not None: img=img*shade[:,None,None]
    wimg=cv2.warpPerspective(img,M,(BW*K,BH*K),flags=cv2.INTER_AREA if False else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    wm=cv2.warpPerspective(np.ones((h,w),np.float32),M,(BW*K,BH*K),flags=cv2.INTER_LINEAR)
    global acc,al
    acc=acc*(1-wm[...,None])+wimg*wm[...,None];al=np.maximum(al,wm)
# shading: darken towards bends
hb_=back.shape[0];sh_b=np.ones(hb_,np.float32);n=90;sh_b[-n:]=np.linspace(1,0.955,n)
hs=seat.shape[0];sh_s=0.93+0.02*np.sin(np.linspace(0,np.pi,hs))
hf=front.shape[0];sh_f=np.ones(hf,np.float32);sh_f[:n]=np.linspace(0.95,1,n)
put(back,[TL,TR,BBR,BBL],sh_b)
put(seat,[BBL,BBR,FTR,FTL],sh_s)
put(front,[FTL,FTR,BR,BL],sh_f)
acc=cv2.resize(acc,(BW,BH),interpolation=cv2.INTER_AREA);al=cv2.resize(al,(BW,BH),interpolation=cv2.INTER_AREA)
# screen alpha from original whiteness (soft edge matching the bezel AA)
src=cv2.imread('chair_src.png');mn=src.min(2).astype(np.float32)
scr=cv2.imread('scr_mask.png',0)
reg=cv2.dilate(scr,np.ones((3,3),np.uint8))>0
a_small=np.clip((mn-110)/(232-110),0,1)*reg
a=cv2.resize(a_small,(BW,BH),interpolation=cv2.INTER_LINEAR)
# cover any pixel of the screen the quads missed
miss=((a>0.02)&(al<0.98)).astype(np.uint8)
acc8=np.clip(acc,0,255).astype(np.uint8)
acc8=cv2.inpaint(acc8,miss,5,cv2.INPAINT_TELEA)
A=(a>0.5).astype(np.uint8)
rg=cv2.dilate(A,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11))).astype(np.float32)
rg=np.clip(cv2.GaussianBlur(rg,(0,0),1.0)-cv2.GaussianBlur(A.astype(np.float32),(0,0),0.6),0,1)[...,None]
chair=chair*(1-rg)+np.float32([18,20,24])*rg
out=chair*(1-a[...,None])+acc8.astype(np.float32)*a[...,None]
cv2.imwrite('chair_ui.png',np.clip(out,0,255).astype(np.uint8))
