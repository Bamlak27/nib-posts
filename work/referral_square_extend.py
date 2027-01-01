import numpy as np
from PIL import Image, ImageFilter
src=np.asarray(Image.open('orig.png').convert('RGB')).astype(np.float32)
H,W,_=src.shape; EXT=320
def interp_bg(a,box):
    x0,y0,x1,y1=box
    L=a[y0:y1,x0-1][:,None,:]; R=a[y0:y1,x1][:,None,:]
    t=np.linspace(0,1,x1-x0)[None,:,None]
    return L*(1-t)+R*t
def fg_mask(patch,bg,th=28):
    d=np.abs(patch-bg).sum(2)
    m=Image.fromarray(((d>th)*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.5))
    return np.asarray(m).astype(np.float32)[...,None]/255
base=src.copy()
boxes={'logo':(720,40,916,132),'sign':(722,1146,918,1256)}
patches={}
for k,b in boxes.items():
    x0,y0,x1,y1=b
    bg=interp_bg(src,b); p=src[y0:y1,x0:x1].copy()
    patches[k]=(p,fg_mask(p,bg))
    base[y0:y1,x0:x1]=bg
# canvas
can=np.zeros((H,W+EXT,3),np.float32); can[:,:W]=base
col=src[:,952:960].mean(1)
for i in range(EXT):
    f=1-0.10*(i/EXT)**1.5
    can[:,W+i]=col*f
def feather(h,w,f=6):
    yy=np.minimum(np.arange(h),np.arange(h)[::-1]); xx=np.minimum(np.arange(w),np.arange(w)[::-1])
    return (np.clip(np.minimum(yy[:,None],xx[None,:])/f,0,1))[...,None]
def addpaste(delta,x,y):
    h,w,_=delta.shape; can[y:y+h,x:x+w]+=delta*feather(h,w)
for k,b in boxes.items():
    x0,y0,x1,y1=b
    addpaste(src[y0:y1,x0:x1]-interp_bg(src,b),x0+EXT,y0)
# extra coins in the new area
def coin(box,dst,scale=1.0,flip=False):
    x0,y0,x1,y1=box
    d=src[y0:y1,x0:x1]-interp_bg(src,box)
    if flip: d=d[:,::-1]
    if scale!=1:
        h,w,_=d.shape; nh,nw=int(h*scale),int(w*scale)
        d=np.stack([np.asarray(Image.fromarray(d[...,c]).resize((nw,nh),Image.LANCZOS)) for c in range(3)],2)
    addpaste(d,*dst)
coin((858,515,940,600),(1130,300),0.8,True)
coin((858,515,940,600),(1160,880),1.05,False)
out=Image.fromarray(np.clip(can,0,255).astype(np.uint8)).resize((1654,1654),Image.LANCZOS)
out.save('nib_referral_square.png',optimize=True)
out.resize((827,827)).save('preview.png')
