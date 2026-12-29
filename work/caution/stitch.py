import glob,os,numpy as np,cv2
D='/tmp/claude-tool-results/edd1acc3-65d7-5aa9-afb0-e77525a637b7/'
A=['8c0b6i-50d14940','axnd9w-ab72e802','bpkk49-0c5b54b1','zm3abh-20fa6a16','67y1eu-34a2f908','xqndfy-e9e8c28e','6eodi1-ac7b6d0a','mt97ek-996d8e42','5e8650-71ee7209','0k0ykp-12fd8b8d','0ltgmq-7fd5acb4','i3wzya-69793606','svhcg5-52431c00','kct0hg-1a45dca1','lndq11-419c0b83','64jmt8-e73e2c2b','r8x0rx-e1f95d26','wjp31y-a63f4adc']
o=np.zeros((2508,2508,3),np.uint8)
for i,k in enumerate(A):
    im=cv2.imread(glob.glob(D+'*'+k+'.png')[0]);assert im.shape[:2]==(418,836),(k,im.shape)
    o[i//3*418:i//3*418+418,i%3*836:i%3*836+836]=im
cv2.imwrite('work/caution/scene_v1.png',o)
# phone screen -> exact brand brown / honey (keeps the generated shapes and edges)
f=o[:,:,::-1].astype(np.float32)
B=np.median(f[1000:1200,1000:1200].reshape(-1,3),0);Y=np.median(f[1540:1580,960:1040].reshape(-1,3),0);print(B,Y)
B2=np.array([129,72,29.]);Y2=np.array([253,185,19.])
d=Y-B;t=((f-B)@d)/(d@d);res=np.linalg.norm(f-B-t[...,None]*d,axis=2)
tc=np.clip(t,0,1)
lum=(f@[.3,.59,.11])/(B@[.3,.59,.11]);new=B2+(Y2-B2)*tc[...,None]

m=np.zeros(o.shape[:2],np.uint8);cv2.fillPoly(m,[np.array([[838,926],[1335,924],[1346,2044],[843,2050]])],255)
a=np.clip((44-res)/18,0,1)*np.clip((t+.13)/.08,0,1)*(m>0)
# only the connected screen area
k=(a>.5).astype(np.uint8);n,l,s,_=cv2.connectedComponentsWithStats(k);big=(l==1+np.argmax(s[1:,4])).astype(np.uint8)
big=cv2.morphologyEx(big,cv2.MORPH_CLOSE,np.ones((5,5)));reg=cv2.dilate(big,np.ones((5,5)))
a=cv2.GaussianBlur((a*reg).astype(np.float32),(0,0),1.0)[...,None]
f=f*(1-a)+new*a
out=np.clip(f,0,255).astype(np.uint8)[:,:,::-1]
cv2.imwrite('work/caution/scene_brand.png',out)
cv2.imwrite('source/photo_caution_cafe.png',out)
cv2.imwrite('work/caution/_p.jpg',np.hstack([cv2.resize(out[850:2100,740:1440],None,fx=.8,fy=.8,interpolation=3)]))
cv2.imwrite('work/caution/_s.jpg',cv2.resize(out,(1000,1000),interpolation=3))
