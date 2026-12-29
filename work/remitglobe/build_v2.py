# nibtera-remit-globe scene: v2 (phone faces her, no screen overlay): lift 104px + ease the globe down to fill the bottom
import cv2,numpy as np,os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../source'))
im=cv2.imread('photo_remit_globe_v2_raw.png')
Z=2;big=cv2.resize(im,None,fx=Z,fy=Z,interpolation=cv2.INTER_CUBIC);N=1254*Z
# lift
HH=N;UP=104*Z;y=np.arange(HH,dtype=np.float32);b0=900*Z;yy=b0-UP;n=HH-1-yy;t=np.clip((y-yy)/n,0,1);D=HH-1-b0
src=np.where(y>yy,b0+n*t+(D-n)*t*t,y+UP).astype(np.float32)
mx,my=np.meshgrid(np.arange(N,dtype=np.float32),src)
cv2.imwrite('photo_remit_globe.png',cv2.remap(big,mx,my,cv2.INTER_CUBIC))
