import cv2,numpy as np
im=cv2.imread('scene_big.png')
hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV).astype(np.float32)
H,S,V=hsv[...,0],hsv[...,1],hsv[...,2]
m=np.clip((H-15)/2,0,1)*np.clip((28-H)/2,0,1)*np.clip((S-120)/25,0,1)*np.clip((V-150)/20,0,1)
m=cv2.GaussianBlur(m,(0,0),1.2)
w=m>0.9
print('mask px',w.sum(),'meanHSV',H[w].mean(),S[w].mean(),V[w].mean())
tH,tS,tV=21.3,236.0,253.0
dH=tH-H[w].mean(); gS=tS/S[w].mean(); gV=tV/V[w].mean()
print(dH,gS,gV)
yy=np.mgrid[0:H.shape[0],0:H.shape[1]][0]
m2=np.clip((H-8)/2,0,1)*np.clip((28-H)/2,0,1)*np.clip((S-100)/20,0,1)*np.clip((V-175)/20,0,1)*np.clip((yy-1500)/10,0,1)
prot=np.zeros_like(m2);prot[1500:1610,225:405]=1;prot=cv2.GaussianBlur(prot,(0,0),6)
m2=cv2.GaussianBlur(m2,(0,0),1.5)*(1-prot)
m2=np.maximum(m2-m,0)
H2=(H+dH*m)*(1-m2)+tH*m2; m=np.maximum(m,m2); S2=np.clip(S*(1+(gS-1)*m),0,255); V2=np.clip(V*(1+(gV-1)*m),0,255)
out=cv2.cvtColor(np.dstack([H2,S2,V2]).astype(np.uint8),cv2.COLOR_HSV2BGR)
rgb=out[w][:,::-1].mean(0);print('wall mean RGB',rgb.astype(int),'#%02x%02x%02x'%tuple(rgb.astype(int)))
cv2.imwrite('scene_rc.png',out)
cv2.imwrite('/tmp/mask.png',(m*255).astype(np.uint8))
cv2.imwrite('/tmp/rc_prev.png',cv2.resize(out,(1000,1000),interpolation=cv2.INTER_AREA))
