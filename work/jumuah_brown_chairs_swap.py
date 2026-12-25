import cv2, numpy as np
d=cv2.imread('/mnt/user-data/uploads/e134acf2-image.jpg')
n=cv2.imread('/mnt/user-data/uploads/e37ba801-image.png',cv2.IMREAD_UNCHANGED)
M=np.load('M.npy')
w=cv2.warpAffine(n,M,(2000,2000),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
a=w[:,:,3:4].astype(np.float32)/255
out=(w[:,:,:3]*a+d*(1-a)).astype(np.uint8)
# leftover old-chair pixels check (dark, below y=1000, not covered)
di=d.astype(int); lum=di.sum(2)
left=(lum<250)&(a[...,0]<0.5); left[:1000]=False; left[1783:]=False
print('leftover dark px',left.sum())
lm=cv2.dilate((left*255).astype(np.uint8),np.ones((9,9),np.uint8))
cover=cv2.dilate(((a[...,0]>0.02)*255).astype(np.uint8),np.ones((9,9),np.uint8))
q=cv2.resize(d,(500,500),interpolation=cv2.INTER_AREA)
qm=cv2.resize(cv2.bitwise_or(cover,lm),(500,500),interpolation=cv2.INTER_NEAREST)
qm=cv2.dilate(qm,np.ones((3,3),np.uint8))
bg=cv2.resize(cv2.inpaint(q,qm,7,cv2.INPAINT_TELEA),(2000,2000),interpolation=cv2.INTER_CUBIC)
base=d.copy(); base[lm>0]=bg[lm>0]
out=(w[:,:,:3]*a+base*(1-a)).astype(np.uint8)
# footer: rows >=1789 from original, inpaint dark chair bits in strip
foot=d.copy()
fm=np.zeros(d.shape[:2],np.uint8)
strip=(lum<550); strip[:1789]=False; strip[1796:]=False
fm[strip]=255; fm=cv2.dilate(fm,np.ones((3,3),np.uint8))
fm[:1789]=0; fm[1796:]=0
foot=cv2.inpaint(foot,fm,5,cv2.INPAINT_TELEA)
out[1789:]=foot[1789:]
# dotted line rows 1783-1788, period 10
y0,y1=1783,1789
def clean(x): return x+10<=2000 and d[y0:y1,x+6:x+10].astype(int).sum(2).min()>650 and d[y0-4:y0,x:x+10].astype(int).sum(2).min()>650
cells=list(range(0,2000,10)); ok=[c for c in cells if clean(c)]
for c in cells:
    src=c if c in ok else min(ok,key=lambda k:abs(k-c))
    seg=d[y0:y1,src:src+10]; ww=min(10,2000-c); seg=seg[:,:ww]
    # alpha from darkness relative to white
    al=np.clip((255*3-seg.astype(np.float32).sum(2,keepdims=True))/ (255*3-360),0,1)
    # dot colour: darkest in the cell
    flat=seg.reshape(-1,3); col=flat[flat.astype(int).sum(1).argmin()].astype(np.float32)
    region=out[y0:y1,c:c+ww].astype(np.float32)
    out[y0:y1,c:c+ww]=(col*al+region*(1-al)).astype(np.uint8)
# arc + plane
r=di[1640:1790,1600:1950]; b,g,rr=r[...,0],r[...,1],r[...,2]
m=((g-rr>25)&(g-b>10)&(g>70)).astype(np.uint8)*255
m=cv2.dilate(m,np.ones((3,3),np.uint8)); m=cv2.GaussianBlur(m,(3,3),0).astype(np.float32)[...,None]/255
sub=out[1640:1790,1600:1950].astype(np.float32)
out[1640:1790,1600:1950]=(d[1640:1790,1600:1950]*m+sub*(1-m)).astype(np.uint8)
cv2.imwrite('NIB Jumuah Mubarak brown chairs.jpg',out,[cv2.IMWRITE_JPEG_QUALITY,95])
cv2.imwrite('chk1.png',out[1580:1860,1450:2000]); cv2.imwrite('chk2.png',out[1580:1860,0:600])
cv2.imwrite('chk3.png',out[1500:1860,600:1300])
