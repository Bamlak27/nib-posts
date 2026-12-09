import cv2,numpy as np,sys
sc=cv2.imread('scene.png').astype(np.float32)
st=cv2.imread('NIB_QR_Scan.png')
paper=st[266:1300,138:882]
pc=np.median(paper[960:1020,20:120].reshape(-1,3),0)
CW,CH=744,int(744/0.556)
card=np.zeros((CH,CW,3),np.uint8);card[:]=pc
y0=int(sys.argv[1]) if len(sys.argv)>1 else 30
ph=int(1034*1.12);pp=cv2.resize(paper,(744,ph),interpolation=cv2.INTER_CUBIC);y0=(CH-ph)//2;card[y0:y0+ph]=pp
H,W=sc.shape[:2];K=3
q=np.float32([[416,849],[559,849],[564,1105],[422,1106]])
src=np.float32([[0,0],[CW,0],[CW,CH],[0,CH]])
M=cv2.getPerspectiveTransform(src,q*K)
wp=cv2.warpPerspective(card,M,(W*K,H*K),flags=cv2.INTER_CUBIC)
mk=np.ones((CH,CW),np.float32)
wm=cv2.warpPerspective(mk,M,(W*K,H*K))
wp=cv2.resize(wp,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)
wm=cv2.resize(wm,(W,H),interpolation=cv2.INTER_AREA)
# tone: match warm light of scene card (sample scene card white)
ref=np.median(sc[880:900,430:470].reshape(-1,3),0);print('scene white',ref,'paper',pc)
gain=ref/np.maximum(pc.astype(np.float32),1)
wp=wp*gain*0.97
gy=np.linspace(0,1,H)[:,None,None];wp=wp*(1-0.05*np.clip((gy*H-849)/257,0,1))
wp=cv2.GaussianBlur(wp,(0,0),0.6)
a=wm[...,None]
o=sc*(1-a)+wp*a
cv2.imwrite('scene_comp.png',o.clip(0,255).astype(np.uint8))
