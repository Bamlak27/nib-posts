# Rebuild a transparent PNG from screen tiles captured on black and on white.
# usage: assemble.py W H out.png "x,y" ... -- black tiles... -- white tiles...
import sys,numpy as np,cv2
a=sys.argv[1:];W,H=int(a[0]),int(a[1]);out=a[2];r=a[3:]
i=r.index('--');org=[tuple(map(int,o.split(','))) for o in r[:i]];r=r[i+1:];i=r.index('--');B,Wt=r[:i],r[i+1:]
def stitch(files,bg):
    acc=np.zeros((H,W,3),np.float64);wt=np.zeros((H,W,1))
    for f,(x,y) in zip(files,org):
        t=cv2.imread(f).astype(np.float64);h=min(t.shape[0]-3,H-y);w=min(t.shape[1]-3,W-x);t=t[:h,:w]
        if wt[y:y+h,x:x+w].any():   # measure misalignment on the overlap
            m=wt[y:y+h,x:x+w,0]>0;ex=acc[y:y+h,x:x+w]/np.maximum(wt[y:y+h,x:x+w],1e-9)
            print(f[-14:],'overlap err',round(np.abs(ex-t)[m].mean(),2))
        k=np.minimum(np.minimum(np.arange(w)+1,w-np.arange(w))[None],np.minimum(np.arange(h)+1,h-np.arange(h))[:,None]).astype(float)**2
        acc[y:y+h,x:x+w]+=t*k[...,None];wt[y:y+h,x:x+w,0]+=k
    v=wt[...,0]>0;im=np.full((H,W,3),float(bg));im[v]=(acc/np.maximum(wt,1e-9))[v];return im
b,w=stitch(B,0),stitch(Wt,255)
al=np.clip(1-(w-b).mean(2)/255,0,1);al[al<.03]=0;al[al>.985]=1
c=np.where(al[...,None]>0,b/np.maximum(al[...,None],1e-3),0).clip(0,255)
im=np.dstack([c,al*255]).round().astype(np.uint8)
n,l,s,_=cv2.connectedComponentsWithStats((al>.05).astype(np.uint8))
for k in range(1,n):
    if s[k,4]<150: im[l==k]=0
ys,xs=np.where(im[...,3]>8);im=im[ys.min():ys.max()+1,xs.min():xs.max()+1];cv2.imwrite(out,im);print(im.shape)
