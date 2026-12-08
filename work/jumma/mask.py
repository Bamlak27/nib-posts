import cv2,numpy as np
im=cv2.imread('chair_src.png');H,W=im.shape[:2]
white=(im.min(2)>235).astype(np.uint8)
n,lab=cv2.connectedComponents(white)
border=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))
sizes=[(lab==i).sum() if i not in border and i>0 else 0 for i in range(n)]
k=int(np.argmax(sizes));scr=(lab==k).astype(np.uint8)*255
print('screen px',sizes[k])
cv2.imwrite('scr_mask.png',scr)
ys,xs=np.where(scr>0);print('bbox',xs.min(),xs.max(),ys.min(),ys.max())
for y in range(ys.min(),ys.max()+1,10):
    r=np.where(scr[y]>0)[0];print(y,r.min(),r.max())
