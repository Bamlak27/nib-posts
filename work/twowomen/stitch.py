import cv2,numpy as np,glob
d='/tmp/claude-tool-results/6bcb3c5d-ccad-5f6e-94ed-f580806e92e7/mcp-claude-in-chrome-blob-1798028190%s.png'
f=lambda s:cv2.imread(glob.glob(d%(s+'*'))[0])
rows=[('863','864',0.),('865','866',975.),('867-45','867-im',487.5)]
R=[(np.hstack([f(a),f(b)])[:,:1881],y) for a,b,y in rows]
print([r[0].shape for r in R])
S=1881
out=np.zeros((S,S,3),np.uint8)
mid=cv2.warpAffine(R[2][0],np.float32([[1,0,0],[0,1,487.5]]),(S,S),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
out[:900]=R[0][0][:900]; out[980:1881]=R[1][0][5:906]
out[700:1180]=mid[700:1180]
# soft seams
for y0,src in ((680,R[0][0]),):
    for i in range(40):
        a=i/39; y=y0+i; out[y]=(src[y]*(1-a)+mid[y]*a).astype(np.uint8)
for i in range(40):
    a=i/39; y=1160+i; out[y]=(mid[y]*(1-a)+R[1][0][y-975]*a).astype(np.uint8)
cv2.imwrite('gen.png',out)
o=cv2.imread('orig.png')
g1,g2=[cv2.cvtColor(x,cv2.COLOR_BGR2GRAY) for x in (o,out)]
s=cv2.SIFT_create(9000);k1,d1=s.detectAndCompute(g1,None);k2,d2=s.detectAndCompute(g2,None)
m=[a for a,b in cv2.BFMatcher().knnMatch(d1,d2,k=2) if a.distance<.72*b.distance]
p=np.float32([k1[i.queryIdx].pt for i in m]);q=np.float32([k2[i.trainIdx].pt for i in m])
A,inl=cv2.estimateAffinePartial2D(p,q,ransacReprojThreshold=4)
r=np.linalg.norm((p@A[:,:2].T+A[:,2])-q,axis=1)[inl.ravel()>0]
print(A,len(m),inl.sum(),np.median(r),np.percentile(r,90))
w=cv2.warpAffine(o,A,(S,S),flags=cv2.INTER_AREA)
cv2.imwrite('orig_al.png',w)
def pr(x0,y0,x1,y1,n): cv2.imwrite(n,np.hstack([out[y0:y1,x0:x1],w[y0:y1,x0:x1]]))
pr(480,620,1320,1240,'cmp_faces.png'); pr(700,1200,1250,1700,'cmp_hands.png')
