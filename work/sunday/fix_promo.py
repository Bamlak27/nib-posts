import cv2,numpy as np
src=open('fix_c.py').read()
exec(src.split("out=g.copy()")[0])
out=g.astype(np.float32)
x0,y0,x1,y1=300,2016,882,2186
Hm=homog(x0,y0,x1,y1)
sub=ui[y0:y1,x0:x1].copy();f=sub.astype(np.float32);lum=f.mean(2)
cm=(lum<165)&(f[...,2]<205)
yy=np.arange(y0,y1)[:,None]
xx=np.arange(x0,x1)[None,:]
cm|=((yy>=2018)&(yy<=2050)&(xx>=500)&(xx<=680)&(lum<215))   # logo wordmark incl. yellow 'Bank'
cm=cv2.dilate(cm.astype(np.uint8),np.ones((5,5),np.uint8))
subbg=cv2.inpaint(sub,cm,7,cv2.INPAINT_TELEA)
R=np.ones((UH,UW,3),np.float32);R[y0:y1,x0:x1]=np.clip((f+1)/(subbg.astype(np.float32)+1),0,1.6)
cmU=np.zeros((UH,UW),np.float32);cmU[y0:y1,x0:x1]=cm
Rw=warp(R,Hm,1.0);cmw=warp(cmU,Hm,0)
reg=np.zeros((UH,UW),np.float32);reg[y0:y1,x0:x1]=1;regw=warp(reg,Hm,0)>0.5
gl=cv2.cvtColor(g,cv2.COLOR_BGR2GRAY)
gb=g.astype(int);gm=((cmw>0.05)|((gl<140)&(gb[...,2]<205)&regw)).astype(np.uint8)
gm=cv2.dilate(gm,np.ones((5,5),np.uint8))&regw.astype(np.uint8)&scr
ginp=cv2.inpaint(g,gm,7,cv2.INPAINT_TELEA).astype(np.float32)
new=ginp*Rw
a=cv2.GaussianBlur(regw.astype(np.float32),(0,0),1.0)[...,None]*scrf[...,None]
out=out*(1-a)+new*a
cv2.imwrite('gpt_c_fixed.png',np.clip(out,0,255).astype(np.uint8))
