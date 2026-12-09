import cv2,numpy as np
S=1654/1254
sc0=cv2.imread('scene_new.png')
sc=cv2.resize(sc0,(1654,1654),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
st=cv2.imread('NIB_QR_Scan.png')            # 1024x1536 original, full resolution
paper=st[266:1300,138:882]                    # 744x1034 insert
pc=np.median(paper[960:1020,20:120].reshape(-1,3),0)
CW=744;CH=int(744/0.556)
ph=int(1034*1.12)
pp=cv2.resize(paper,(CW,ph),interpolation=cv2.INTER_CUBIC)
card=np.zeros((CH,CW,3),np.uint8);card[:]=pc;y0=(CH-ph)//2;card[y0:y0+ph]=pp
q=np.float32([[416,849],[559,849],[564,1105],[422,1106]])*S
K=2;H=W=1654
src=np.float32([[0,0],[CW,0],[CW,CH],[0,CH]])
M=cv2.getPerspectiveTransform(src,q*K)
wp=cv2.warpPerspective(card,M,(W*K,H*K),flags=cv2.INTER_AREA)
wm=cv2.warpPerspective(np.ones((CH,CW),np.float32),M,(W*K,H*K))
wp=cv2.resize(wp,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)
wm=cv2.resize(wm,(W,H),interpolation=cv2.INTER_AREA)
ref=np.median(sc[int(880*S):int(900*S),int(430*S):int(470*S)].reshape(-1,3),0)
wp=wp*(ref/np.maximum(pc.astype(np.float32),1))*0.97
gy=np.arange(H,dtype=np.float32)[:,None,None]
wp=wp*(1-0.05*np.clip((gy-849*S)/(257*S),0,1))
a=wm[...,None];o=sc*(1-a)+wp*a
cv2.imwrite('scene_comp2.png',o.clip(0,255).astype(np.uint8))
cv2.imwrite('crop2.png',o.clip(0,255).astype(np.uint8)[int(810*S):int(1160*S),int(380*S):int(620*S)])
