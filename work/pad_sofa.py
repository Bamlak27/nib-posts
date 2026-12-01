import cv2, numpy as np
s=cv2.imread('/home/claude/work/scene_sofa_ui.png')
sc=.86;n=int(round(1254*sc))
r=cv2.resize(s,(n,n),interpolation=cv2.INTER_AREA)
ox,oy=150,85
canvas=cv2.copyMakeBorder(r,oy,1254-oy-n,ox,1254-ox-n,cv2.BORDER_REPLICATE)
cv2.imwrite('source/photo_sofa.png',canvas);print(canvas.shape)
