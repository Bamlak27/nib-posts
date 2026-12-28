import cv2,glob,numpy as np
D=glob.glob('/tmp/claude-tool-results/*/')[0]
g=lambda k:cv2.imread(glob.glob(D+'*'+k+'*.png')[0])
def st(a,b,c,d): return np.vstack([np.hstack([g(a),g(b)]),np.hstack([g(c),g(d)])])
v1=st('j9323m','2ub5x4','elysea','f3fv3g'); v2=st('uuira7','nwl9ul','w5om0h','pqofg4')
cv2.imwrite('v1.png',v1);cv2.imwrite('v2.png',v2)
s=cv2.SIFT_create(6000);k1,d1=s.detectAndCompute(cv2.cvtColor(v1,6),None);k2,d2=s.detectAndCompute(cv2.cvtColor(v2,6),None)
m=[a for a,b in cv2.BFMatcher().knnMatch(d1,d2,k=2) if a.distance<.75*b.distance]
p=np.float32([k1[a.queryIdx].pt for a in m]);q=np.float32([k2[a.trainIdx].pt for a in m])
M,i=cv2.estimateAffinePartial2D(p,q,ransacReprojThreshold=5)
print(len(m),i.sum(),M,'scale',np.hypot(M[0,0],M[1,0]))
r=q-(p@M[:,:2].T+M[:,2]);print(np.percentile(np.hypot(*r.T),[25,50,75,90]))
np.save('M.npy',M)
# wall mask v1
hsv=cv2.cvtColor(v1,40).astype(int);lab=cv2.cvtColor(v1,cv2.COLOR_BGR2LAB)
H,S,V=hsv[...,0],hsv[...,1],hsv[...,2]
print('wall hsv',hsv[1000,200],hsv[30,900],'shadow',hsv[900,600],hsv[400,8],'map',hsv[420,850])
