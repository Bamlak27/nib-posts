# foreground cut-out (hand + phone) so string ends can pass behind it
import cv2,numpy as np
im=cv2.imread('../work/xmasstory/scene45.png');h,w=im.shape[:2]
lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(int);b,g,r=[im[:,:,i].astype(int) for i in range(3)]
m=np.full((h,w),cv2.GC_PR_BGD,np.uint8)
m[(b>75)]=cv2.GC_PR_FGD
q=np.array([[296,448],[590,322],[640,350],[925,975],[900,1010],[620,1120],[585,1090]],np.int32)
m[:300]=0; m[:,:230]=0; m[:560,:290]=0; m[:,935:]=0; m[:440,780:]=0; m[1130:,660:]=0
t=np.zeros((h,w),np.uint8);cv2.fillPoly(t,[np.array([[309,460],[606,324],[908,970],[612,1108]],np.int32)],1);m[t==1]=1
cv2.grabCut(im,m,None,np.zeros((1,65)),np.zeros((1,65)),8,cv2.GC_INIT_WITH_MASK)
a=((m==1)|(m==3)).astype(np.uint8)
n,l,s,_=cv2.connectedComponentsWithStats(a);a=(l==1+np.argmax(s[1:,4])).astype(np.uint8)
a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((3,3)))
A=cv2.GaussianBlur(cv2.resize(a.astype(np.float32),(1656,2069),interpolation=cv2.INTER_CUBIC),(0,0),1.6);A=np.clip((A-.35)/.5,0,1)
p=cv2.imread('photo_xmas_45.png')
cv2.imwrite('xmas45_fg.png',np.dstack([p,(A*255).astype(np.uint8)]))
v=(p*A[...,None]+np.array([200,60,200])*(1-A[...,None])).astype(np.uint8);cv2.imwrite('/home/claude/pv.png',cv2.resize(v[400:1500,300:1450],None,fx=.8,fy=.8))
