import cv2,numpy as np
g=cv2.imread('gpt1.png');ui=cv2.imread('ui_halal.jpg')
H,W=g.shape[:2];UH,UW=ui.shape[:2]
scr=(cv2.imread('gpt_scr.png',0)>0).astype(np.uint8)
scrf=cv2.GaussianBlur(scr.astype(np.float32),(0,0),0.7)
sift=cv2.SIFT_create(8000)
gg=cv2.cvtColor(g,cv2.COLOR_BGR2GRAY);ug=cv2.cvtColor(ui,cv2.COLOR_BGR2GRAY)
s=0.45;ugs=cv2.resize(ug,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
k1,d1=sift.detectAndCompute(ugs,None);k2,d2=sift.detectAndCompute(gg,scr)
m=cv2.BFMatcher().knnMatch(d1,d2,k=2);good=[a for a,b in m if a.distance<0.75*b.distance]
P1=np.float32([k1[a.queryIdx].pt for a in good])/s;P2=np.float32([k2[a.trainIdx].pt for a in good])
def homog(x0,y0,x1,y1,pad=140):
    sel=(P1[:,0]>x0-pad)&(P1[:,0]<x1+pad)&(P1[:,1]>y0-pad)&(P1[:,1]<y1+pad)
    Hm,inl=cv2.findHomography(P1[sel],P2[sel],cv2.RANSAC,2.5);return Hm
def content_mask(img,kind,valid=None):
    f=img.astype(np.int32)
    if kind=='white':
        lum=f.mean(2);sat=f.max(2)-f.min(2)
        ref=np.percentile(lum[valid>0] if valid is not None else lum,90)
        return ((sat>20)|(lum<ref-16)).astype(np.uint8)
    bg=cv2.medianBlur(img,101)
    d=np.abs(f-bg.astype(np.int32)).max(2)
    return (d>28).astype(np.uint8)
K=3
def warp(img,Hm,border=0):
    S=np.diag([K,K,1.0])@Hm
    bv=(border,border,border) if img.ndim==3 else border
    w=cv2.warpPerspective(img,S,(W*K,H*K),flags=cv2.INTER_LINEAR,borderValue=bv)
    return cv2.resize(w,(W,H),interpolation=cv2.INTER_AREA)
out=g.copy().astype(np.float32)
regions=[('send_nib',330,1400,565,1520,'white'),('promo',182,1966,1002,2262,'white')]
for name,x0,y0,x1,y1,kind in regions:
    Hm=homog(x0,y0,x1,y1)
    # ratio map in UI space: UI / UI-with-content-removed
    sub=ui[y0:y1,x0:x1].copy();cm=content_mask(sub,kind)
    cm=cv2.dilate(cm,np.ones((5,5),np.uint8))
    subbg=cv2.inpaint(sub,cm,7,cv2.INPAINT_TELEA)
    R=np.ones((UH,UW,3),np.float32)
    R[y0:y1,x0:x1]=np.clip((sub.astype(np.float32)+1)/(subbg.astype(np.float32)+1),0,1.6)
    if name=='promo':
        yy,xx=np.mgrid[0:UH,0:UW]
        wheel=((xx-425)**2+(yy-2117)**2)<=131**2
        u=ui.astype(int);r_,g_,b_=u[...,2],u[...,1],u[...,0]
        navlike=(g_>r_+20)|((r_>185)&(g_>115)&(g_<190)&(b_<150))
        R[(yy>2200)&~wheel&navlike]=1.0
    region=np.zeros((UH,UW),np.float32);region[y0+2:y1-2,x0+2:x1-2]=1
    Rw=warp(R,Hm,1.0);Mw=warp(region,Hm,0)
    # remove ChatGPT's own content inside the region, then apply the real content
    reg8=(Mw>0.01).astype(np.uint8)
    gsub=np.clip(out,0,255).astype(np.uint8)
    ys,xs=np.where(reg8>0);bb=(ys.min(),ys.max()+1,xs.min(),xs.max()+1)
    gcm=np.zeros_like(reg8);gcm[bb[0]:bb[1],bb[2]:bb[3]]=content_mask(gsub[bb[0]:bb[1],bb[2]:bb[3]],kind,(reg8&scr)[bb[0]:bb[1],bb[2]:bb[3]])
    gcm=gcm&reg8&scr
    gcm=cv2.dilate(gcm,np.ones((5,5),np.uint8))&reg8
    ginp=cv2.inpaint(gsub,gcm,7,cv2.INPAINT_TELEA).astype(np.float32)
    newv=ginp*Rw
    a=(cv2.GaussianBlur(Mw,(0,0),1.0)*scrf)[...,None]
    out=out*(1-a)+newv*a
    print(name,'ok')
# yellow carousel card: paste the real card fragment directly
src=np.float32([[0,1995],[122,1995],[122,2245],[0,2245]])
dst=np.float32([[609,865],[656,865],[655,956],[622,956]])
Hy=cv2.getPerspectiveTransform(src,dst)
card=np.zeros((UH,UW),np.float32);card[1995:2246,0:123]=1
cw=warp(ui.astype(np.float32),Hy);mw=warp(card,Hy)
a=(cv2.GaussianBlur(mw,(0,0),0.6)*scrf)[...,None]
out=out*(1-a)+cw*a
cv2.imwrite('gpt_fixed.png',np.clip(out,0,255).astype(np.uint8))
