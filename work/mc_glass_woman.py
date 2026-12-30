# transparent woman: ChatGPT Remove BG alpha (white/black matting) + original scene pixels inside
import cv2,numpy as np,sys
D=sys.argv[1]; P='mcp-claude-in-chrome-blob-'
def tiles(tl,tr,br,bl):
    o=np.zeros((1710,1710,3),np.float32)
    for n,(y,x) in zip((tl,tr,br,bl),((0,0),(0,855),(855,855),(855,0))): o[y:y+855,x:x+855]=cv2.imread(f'{D}/{P}{n}.png')[:855,:855,:3]
    return o
w=tiles('1798621137182-d784kj-e9b75b3f','1798621137183-cuo76n-c44f4d7b','1798621137184-bcms3a-ac255312','1798621137185-hw8799-80d064f5')
k=tiles('1798621137182-ifvz5c-51eefbdd','1798621137183-hzny0x-73da50f5','1798621137184-ex07y8-256f7015','1798621137184-vo4ouu-d6280a73')
al=np.clip(1-(w-k).mean(2)/255,0,1); al=np.where(al<.03,0,al); F=np.where(al[...,None]>.02,k/np.maximum(al[...,None],.02),0).clip(0,255)
raw=cv2.imread('source/mc_glass_raw.png')
s=cv2.SIFT_create(6000); g=lambda i:cv2.cvtColor(i.astype(np.uint8),cv2.COLOR_BGR2GRAY)
k1,d1=s.detectAndCompute(g(F),(al>.95).astype(np.uint8)*255); k2,d2=s.detectAndCompute(g(raw),None)
m=[a for a,b in cv2.BFMatcher().knnMatch(d1,d2,k=2) if a.distance<.7*b.distance]
A,inl=cv2.estimateAffinePartial2D(np.float32([k1[a.queryIdx].pt for a in m]),np.float32([k2[a.trainIdx].pt for a in m]),ransacReprojThreshold=4)
print(len(m),inl.sum(),A)
S=(1710,1710); a2=cv2.warpAffine(al,A,S,flags=cv2.INTER_AREA); F2=cv2.warpAffine(F*al[...,None],A,S,flags=cv2.INTER_AREA)/np.maximum(a2[...,None],.02)
# extend the alpha to the bottom edge, then follow the small non-rigid differences with dense flow
last=max(y for y in range(1500,1710) if (a2[y]>.9).sum()>700)-14
a2[last:]=a2[last]; F2[last:]=F2[last]
comp=raw*(1-a2[...,None])+F2*a2[...,None]
lab=lambda i:cv2.GaussianBlur(cv2.cvtColor(i.clip(0,255).astype(np.uint8),cv2.COLOR_BGR2LAB)[...,LC],(0,0),1.5)
yy,xx=np.mgrid[0:1710,0:1710].astype(np.float32); fx=np.zeros((1710,1710),np.float32); fy=fx.copy()
for LC in (2,0,2):
    cur=cv2.remap(comp.astype(np.float32),xx+fx,yy+fy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setFinestScale(1)
    fl=d.calc(lab(raw),lab(cur),None); fl=cv2.GaussianBlur(fl,(0,0),7)
    fx+=fl[...,0]; fy+=fl[...,1]
a3=cv2.remap(a2,xx+fx,yy+fy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
F3=cv2.remap(F2.astype(np.float32),xx+fx,yy+fy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
print('flow',np.abs(fx).max(),np.abs(fy).max(),'resid',np.abs(F3-raw).mean(2)[a3>.97].mean())
np.savez_compressed('/home/claude/work/a.npz',a=a3,F=F3)
inner=np.clip(cv2.GaussianBlur(cv2.erode((a3>.97).astype(np.float32),np.ones((15,15))),(0,0),3)*1.5-.5,0,1)[...,None]
out=raw*inner+F3*(1-inner)
cv2.imwrite('source/mc_glass_woman.png',np.dstack([out,a3*255]).clip(0,255).astype(np.uint8))
