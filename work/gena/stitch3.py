import cv2,numpy as np,glob
D='/tmp/claude-tool-results/7199812c-2f65-5ace-9f74-a04ca4a4676a/'
ids="fxm3nt 5u3ljt on1opz p18dvv i64qo3 65fpk2 h4vzvf 26d50r txgliu 4tv7cj netyh7 hzohg7 ennt4w iuo778 x6mtid q013jz ga4jb1 bpjrjt".split()
T=[cv2.imread(glob.glob(D+f'*-{i}-*')[0]) for i in ids]
print([t.shape[:2] for t in T])
base=[(0,0),(960,0),(0,455),(960,455),(1554,0),(1554,455)]
exp=[(x,y+dy) for dy in(0,900,1602) for x,y in base]
S=2508;acc=np.zeros((S+20,S+20,3),np.float32);w=np.zeros((S+20,S+20),np.float32)
for k,(x,y) in enumerate(exp):
    t=T[k].astype(np.float32);h,wd=t.shape[:2];hh=min(h,S+20-y);ww=min(wd,S+20-x)
    m=np.minimum(np.minimum(np.arange(wd)+1,np.arange(wd)[::-1]+1)[None],np.minimum(np.arange(h)+1,np.arange(h)[::-1]+1)[:,None]).clip(1,8).astype(np.float32)
    if x==1554:m[:,948:]=0
    o=(w[y:y+hh,x:x+ww]>0)&(m[:hh,:ww]>0)
    if o.sum()>50:print(k,'overlap diff',round(float(np.abs(acc[y:y+hh,x:x+ww]/np.maximum(w[y:y+hh,x:x+ww],1e-6)[...,None]-t[:hh,:ww]).mean(2)[o].mean()),2))
    acc[y:y+hh,x:x+ww]+=(t*m[...,None])[:hh,:ww];w[y:y+hh,x:x+ww]+=m[:hh,:ww]
bad=(w<=0);print('gaps rows',np.unique(np.nonzero(bad[:S,:2490])[0])[:20],'cols',np.unique(np.nonzero(bad[:2490,:S])[1])[:20])
im=(acc/np.maximum(w,1e-6)[...,None]).clip(0,255).astype(np.uint8)
im=cv2.inpaint(im,bad.astype(np.uint8),2,cv2.INPAINT_TELEA) if bad[:2500,:2500].sum()<9000 else im
im=im[:2500,:2500];cv2.imwrite('gena3_raw.png',im)
cv2.imwrite('/tmp/v.jpg',cv2.resize(im,(1254,1254),interpolation=cv2.INTER_AREA));cv2.imwrite('/tmp/ph.png',im[760:1140,1280:1640])
