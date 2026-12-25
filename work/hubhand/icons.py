# exact app icons cut from the NIBtera home screen, enlarged with clean edges
import cv2, numpy as np
u=cv2.imread('ui_home.png')
U=8
for n,(x,y,w,h) in {'send':(172,821,104,100),'telebirr':(420,821,90,100),'cardless':(654,831,104,90),'nibtap':(903,827,86,88)}.items():
    c=cv2.resize(u[y:y+h,x:x+w],(w*U,h*U),interpolation=cv2.INTER_CUBIC).astype(np.float32)
    dist=(255-c).max(2)
    ref=cv2.dilate(cv2.GaussianBlur(dist,(0,0),1),np.ones((41,41)));ref=np.maximum(ref,120)
    a=np.clip((dist/ref-.5)*4+.5,0,1)
    solid=(dist>.93*ref)
    _,lab=cv2.distanceTransformWithLabels((~solid).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
    idx=np.zeros((lab.max()+1,3),np.float32);idx[lab[solid]]=c[solid]
    col=np.where(solid[...,None],c,idx[lab])
    cv2.imwrite(f'../../source/ic_app_{n}.png',np.dstack([col,a*255]).clip(0,255).astype(np.uint8))
