# Genna sheep scene: stitch 6 lossless browser captures (1:1 px) into 1254x1254
import cv2,numpy as np,glob,os
D='/tmp/claude-tool-results/401ce767-5813-52f6-bf2c-53d7280c9259/'
ids="yir3dg 2cdwkt 2fag9a 5g6x81 vltl8n 09du5s".split()
pos=[(0,0),(314,0),(0,362),(314,362),(0,724),(314,724)]
S=1254;acc=np.zeros((S,S,3),np.float32);w=np.zeros((S,S,1),np.float32);T=[]
for i in ids:
    t=cv2.imread(glob.glob(D+f'*-{i}-*')[0]);T.append(t)
for k,(x,y) in enumerate(pos):
    t=T[k].astype(np.float32)
    # align to what is already placed
    if k:
        best=None
        for dy in range(-3,4):
            for dx in range(-3,4):
                X,Y=x+dx,y+dy
                if X<0 or Y<0: continue
                h=min(t.shape[0],S-Y);ww=min(t.shape[1],S-X);o=w[Y:Y+h,X:X+ww,0]>0
                e=np.abs(acc[Y:Y+h,X:X+ww]/np.maximum(w[Y:Y+h,X:X+ww],1e-6)-t[:h,:ww]).mean(2)[o].mean()
                if best is None or e<best[0]:best=(e,X,Y)
        print(k,best);x,y=best[1:]
    h=min(t.shape[0],S-y);ww=min(t.shape[1],S-x)
    yy=np.minimum(np.arange(t.shape[0])+1,np.arange(t.shape[0])[::-1]+1);xx=np.minimum(np.arange(t.shape[1])+1,np.arange(t.shape[1])[::-1]+1)
    m=np.minimum(yy[:,None],xx[None]).clip(1,30).astype(np.float32)[:h,:ww,None]
    acc[y:y+h,x:x+ww]+=t[:h,:ww]*m;w[y:y+h,x:x+ww]+=m
bad=w[...,0]==0;print('gaps',bad.sum(),np.unique(np.nonzero(bad)[0])[-5:],np.unique(np.nonzero(bad)[1])[-5:])
im=(acc/np.maximum(w,1e-6)).clip(0,255).astype(np.uint8)
if bad.any(): im=cv2.inpaint(im,bad.astype(np.uint8),2,cv2.INPAINT_TELEA)
cv2.imwrite('scene_raw.png',im);cv2.imwrite('/tmp/ph.png',cv2.resize(im[480:740,900:1100],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC))
