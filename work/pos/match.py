import cv2, numpy as np, sys, json
src=cv2.imread('/home/claude/up/nibtera_pos.png',cv2.IMREAD_UNCHANGED)
srcc=src[...,:3].copy(); a=src[...,3]; srcc[a<10]=255
dst=cv2.imread('source/pos_scene.png')
def H_for(sbox,dbox,name):
    x0,y0,x1,y1=sbox; S=cv2.cvtColor(srcc[y0:y1,x0:x1],cv2.COLOR_BGR2GRAY)
    X0,Y0,X1,Y1=dbox; D=cv2.cvtColor(dst[Y0:Y1,X0:X1],cv2.COLOR_BGR2GRAY)
    # scale source down to approx dest scale for matching
    sift=cv2.SIFT_create(4000)
    k1,d1=sift.detectAndCompute(S,None); k2,d2=sift.detectAndCompute(D,None)
    m=cv2.BFMatcher().knnMatch(d1,d2,k=2); g=[a for a,b in m if a.distance<0.75*b.distance]
    p1=np.float32([k1[a.queryIdx].pt for a in g])+[x0,y0]; p2=np.float32([k2[a.trainIdx].pt for a in g])+[X0,Y0]
    H,mask=cv2.findHomography(p1,p2,cv2.RANSAC,3.0)
    print(name,len(g),int(mask.sum()))
    return H
H=H_for((180,460,780,1480),(230,480,640,880),'screen')
np.save('work/pos/H_screen.npy',H)
c=np.float32([[226,532],[722,532],[722,1418],[226,1418]]).reshape(-1,1,2)
print(cv2.perspectiveTransform(c,H).reshape(-1,2).round(1).tolist())
