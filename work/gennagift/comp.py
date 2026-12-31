import cv2,numpy as np
from PIL import Image
K=3
sc=cv2.imread('scene_v2.png').astype(np.float32)
H0,W0=sc.shape[:2]
def rrect_mask(w,h,r):
    m=np.zeros((h,w),np.uint8);r=int(r)
    cv2.rectangle(m,(r,0),(w-r,h),255,-1);cv2.rectangle(m,(0,r),(w,h-r),255,-1)
    for cx,cy in [(r,r),(w-r,r),(r,h-r),(w-r,h-r)]:cv2.circle(m,(cx,cy),r,255,-1)
    return m
def warp(img,mask,H):
    S=np.diag([K,K,1.0])@H
    wi=cv2.warpPerspective(img,S,(W0*K,H0*K),flags=cv2.INTER_LINEAR)
    wm=cv2.warpPerspective(mask,S,(W0*K,H0*K),flags=cv2.INTER_LINEAR)
    wi=cv2.resize(wi,(W0,H0),interpolation=cv2.INTER_AREA).astype(np.float32)
    wm=cv2.resize(wm,(W0,H0),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    return wi,wm
def poly_mask(pts,grow=0):
    m=np.zeros((H0,W0),np.uint8);cv2.fillPoly(m,[np.int32(np.round(pts))],255)
    if grow>0:m=cv2.dilate(m,np.ones((2*grow+1,2*grow+1),np.uint8))
    return m.astype(np.float32)/255
def sat(img,s,b=1.0):
    hsv=cv2.cvtColor(np.clip(img,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[...,1]=np.clip(hsv[...,1]*s,0,255);hsv[...,2]=np.clip(hsv[...,2]*b,0,255)
    return cv2.cvtColor(hsv.astype(np.uint8),cv2.COLOR_HSV2BGR).astype(np.float32)
out=sc.copy()
card_q=np.float32([[464,936.7],[649.3,911.7],[661,1033],[476.7,1033]])
card_occ=poly_mask(card_q,2)
# ---- phone UI ----
ui=cv2.imread('home_ui.png')
uh=2129;ui=ui[:uh]
ph_q=np.float32([[418,756],[536.8,743.2],[591,976],[456,986]])
H=cv2.getPerspectiveTransform(np.float32([[0,0],[1170,0],[1170,uh],[0,uh]]),ph_q)
m=rrect_mask(1170,uh,1170*0.12)
wi,wm=warp(sat(ui.astype(np.float32),1.15,1.02),m,H)
wi=cv2.GaussianBlur(wi,(0,0),0.6)
a=wm*(1-card_occ)
out=out*(1-a[...,None])+wi*a[...,None]
# ---- QR stand sheet ----
qr=cv2.imread('qr.png',cv2.IMREAD_UNCHANGED)
qrb=qr[...,:3].astype(np.float32);qa=qr[...,3:4].astype(np.float32)/255
qrb=qrb*qa+255*(1-qa)
R=np.float32([[136,264],[884,264],[270,456],[750,456],[270,880],[750,880]])
S=np.float32([[712.7,779.3],[850.7,779.3],[735,815.7],[826.7,815.7],[735,899],[826.7,898.3]])
Hq,_=cv2.findHomography(R,S,0)
sheet=np.zeros(qr.shape[:2],np.uint8);cv2.rectangle(sheet,(136,262),(884,1300),255,-1)
wi,wm=warp(sat(qrb,1.0,0.98),sheet,Hq)
# exclude button phone in front (manual outline, rounded top-right corner)
pm=np.zeros((H0,W0),np.uint8)
cv2.fillPoly(pm,[np.int32([[640,829],[727,826],[736,828],[741,833],[744,1012],[640,1012]])],255)
ph=cv2.GaussianBlur(pm.astype(np.float32)/255,(0,0),0.8)
np.save('btn_mask.npy',ph)
a=wm*(1-ph)
out=out*(1-a[...,None])+wi*a[...,None]
# ---- card ----
cf=cv2.imread('card_flat.png')
Hc=cv2.getPerspectiveTransform(np.float32([[0,0],[856,0],[856,540],[0,540]]),card_q)
m=rrect_mask(856,540,856*0.045)
wi,wm=warp(sat(cf.astype(np.float32),1.05,1.0),m,Hc)
out=out*(1-wm[...,None])+wi*wm[...,None]
cv2.imwrite('scene_comp.png',np.clip(out,0,255).astype(np.uint8))
