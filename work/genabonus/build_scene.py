# Stitches the ChatGPT Genna star (1254px) and sets it on the exact NIB brown honeycomb at 1654px
import cv2,numpy as np,glob,os
if not os.path.exists('star_raw.png'):
    D='/tmp/claude-tool-results/9a0da44c-5140-548d-9e7e-bf3b70e39c46/'
    I=lambda i:cv2.imread(glob.glob(D+f'*-{i}-*')[0])
    im=np.zeros((1254,1254,3),np.uint8)
    for i,x,y in(('xwl0z7',0,0),('qz1rzd',960,0),('qax4jx',0,455),('u5nbww',960,455),('5ys5dz',0,720),('9ppdt1',960,720),('hgqucq',0,1175),('206ttv',960,1175)):
        t=I(i);h=min(t.shape[0],1254-y);w=min(t.shape[1],1254-x)
        if y==720:
            o=im[720:905,x:x+w].astype(int);d=[np.abs(o[:150]-t[s:s+150,:w].astype(int)).mean() for s in range(0,4)];print(i,'shift diffs',[round(v,2) for v in d])
        im[y:y+h,x:x+w]=t[:h,:w]
    cv2.imwrite('star_raw.png',im)
raw=cv2.imread('star_raw.png').astype(np.float32)/255
print('bg',(np.median(raw[5:200,5:200].reshape(-1,3),0)*255)[::-1])
# brand brown: lift G/B of the dark-brown range so the surface is #81481d
bg=np.array([7,54,128],np.float32)/255;tg=np.array([0x1d,0x48,0x81],np.float32)/255
R=raw[...,2];w=np.clip((.78-R)/.24,0,1);w=w*w*(3-2*w);w=w*np.clip(R/bg[2],0,1)
im=raw+(tg-bg)*w[...,None]
# extend the honeycomb outwards by its own period (156.5 x 86 px)
PX,PY=100,172
c=np.zeros((1254+PY,1254+2*PX,3),np.float32);c[PY:,PX:PX+1254]=im
f=24;ramp=np.linspace(0,1,f)[None,:,None]
c[PY:,:PX+f]=np.where(np.arange(PX+f)[None,:,None]<PX,im[:,157-PX:157-PX+PX+f],im[:,157-PX:157-PX+PX+f]*(1-np.concatenate([np.zeros((1,PX,1)),ramp],1))+c[PY:,:PX+f]*np.concatenate([np.zeros((1,PX,1)),ramp],1))
s=1254-f-156;src=im[:,s:s+PX+f];r2=np.concatenate([ramp,np.ones((1,PX,1))],1)
c[PY:,PX+1254-f:]=c[PY:,PX+1254-f:]*(1-r2)+src*r2
src=c[PY:PY+172+f].copy();r3=np.concatenate([np.ones((172,1,1)),ramp[0][::-1][:,None]],0)
c[:PY+f]=src*r3+c[:PY+f]*(1-r3)
# place: star centre (raw 627,723) -> canvas (627,CY) at scale Z, output 1654
import sys
Z,CY=float(sys.argv[1]),float(sys.argv[2]);K=1654/1254
M=np.array([[Z*K,0,(627-(627+PX)*Z)*K],[0,Z*K,(CY-(723+PY)*Z)*K]],np.float32)
out=cv2.warpAffine(c.astype(np.float32),M,(1654,1654),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT)
b=cv2.GaussianBlur(out,(0,0),1.1);out=(out+(out-b)*.45)
cv2.imwrite('../../source/photo_genabonus.png',(out.clip(0,1)*255+.5).astype(np.uint8))
