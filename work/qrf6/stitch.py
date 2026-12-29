import cv2,numpy as np,glob
f=lambda k:cv2.imread(glob.glob('/tmp/claude-tool-results/*/*'+k+'.png')[0])
t=[f(k) for k in ['oh86d2-5fb1c19c','ur9efd-40aa342e','y3ndkt-b74c5afe','ogema3-03705be4','1yyowr-bd6e6478','ktfg27-2399bfe2']]
sc=np.vstack([np.hstack(t[i:i+2]) for i in (0,2,4)]);print(sc.shape);cv2.imwrite('scene.png',sc)
top=cv2.imread('m6top.png')
a=cv2.resize(top[150:700,400:900],(600,660));b=cv2.resize(sc[200:530,365:665],(600,660),interpolation=cv2.INTER_CUBIC)
h=cv2.resize(sc[660:840,730:970],(960,720),interpolation=cv2.INTER_CUBIC)
cv2.imwrite('/tmp/fc.png',np.hstack([a,b,h[:660]]))
def lab(p):return np.median(cv2.cvtColor(p.reshape(1,-1,3).astype(np.float32)/255,cv2.COLOR_BGR2LAB)[0],0)
print('orig cheek/forehead',lab(top[480:530,500:530]),lab(top[220:280,580:660]));print('scene',lab(sc[375:400,430:455]),lab(sc[250:285,480:530]))
