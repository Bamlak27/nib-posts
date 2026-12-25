import cv2, numpy as np, sys
files=sys.argv[1:5]
t=[cv2.imread(f) for f in files]
gem=np.vstack([np.hstack(t[:2]),np.hstack(t[2:])])
gem=cv2.resize(gem,(1654,1654),interpolation=cv2.INTER_AREA)
cv2.imwrite('work/qrf3/scene_gem_clothes.png',gem)
src=open('work/qrf3/recolor2.py').read()
src=src[:src.index('lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB)')]
_gem=gem.copy(); exec(src); gem=_gem
# align Gemini to the original using everything except the clothes
a=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); b=cv2.cvtColor(gem,cv2.COLOR_BGR2GRAY)
keep=(cv2.dilate(U,K(31))==0).astype(np.uint8)
M=np.eye(2,3,dtype=np.float32)
cc,M=cv2.findTransformECC(a,b,M,cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,200,1e-7),keep,5)
gem=cv2.warpAffine(gem,M,(W,H),flags=cv2.INTER_LANCZOS4|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
print('cc',round(cc,4),M.round(4).tolist())
# take Gemini only where the clothes changed
diff=np.abs(cv2.GaussianBlur(gem,(0,0),2).astype(np.int16)-cv2.GaussianBlur(im,(0,0),2)).max(2)
near=cv2.dilate(U,K(21))>0
R=(((diff>28)&near)|(U>0)).astype(np.uint8)*255
R=cv2.morphologyEx(R,cv2.MORPH_CLOSE,K(9)); R=cv2.dilate(R,K(5))
R[(cv2.erode(stand,K(3))>0)|(cv2.erode(cup,K(5))>0)]=0
al=cv2.GaussianBlur(R,(0,0),2).astype(np.float32)[...,None]/255
al[cv2.erode(stand,K(3))>0]=0
out=im*(1-al)+gem*al
cv2.imwrite('source/photo_qr_cafe_f3r.png',np.clip(out,0,255).astype(np.uint8))
