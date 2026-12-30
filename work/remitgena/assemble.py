# stitches the six 940x519 captures of the 1254 ChatGPT image; args: capture dir, out, six capture keys in order
import sys,numpy as np
from PIL import Image
d,out=sys.argv[1:3]
keys=sys.argv[3].split(',')
t=[(k,x,y) for k,(x,y) in zip(keys,[(0,0),(314,0),(0,480),(314,480),(0,735),(314,735)])]
import glob
W=np.zeros((1254,1254,3),np.uint8);m=np.zeros((1254,1254),bool)
for k,x,y in t:
    a=np.array(Image.open(glob.glob(f'{d}/*{k}*.png')[0]).convert('RGB'));h,w=a.shape[:2]
    best=None
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            yy,xx=y+dy,x+dx
            y0,x0=max(yy,0),max(xx,0);y1,x1=min(yy+h,1254),min(xx+w,1254)
            s=a[y0-yy:y1-yy,x0-xx:x1-xx];o=m[y0:y1,x0:x1]
            e=np.abs(s[o].astype(int)-W[y0:y1,x0:x1][o]).mean() if o.any() else abs(dy)+abs(dx)
            if best is None or e<best[0]:best=(e,y0,y1,x0,x1,s.copy(),dy,dx)
    e,y0,y1,x0,x1,s,dy,dx=best;print(k,'overlap err %.2f'%e,dy,dx)
    o=m[y0:y1,x0:x1];W[y0:y1,x0:x1][~o]=s[~o];m[y0:y1,x0:x1]=True
print('uncovered',(~m).sum(), np.where(~m)[0].min() if (~m).any() else '')
im=Image.fromarray(W);im.save(out)
