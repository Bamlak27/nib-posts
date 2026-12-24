import cv2,numpy as np,sys
from PIL import Image,ImageOps
P='/home/claude/nib-posts/work/qrjuice/'
ref=cv2.cvtColor(np.array(ImageOps.exif_transpose(Image.open('/mnt/user-data/uploads/ca7144ba-image.jpg')).convert('RGB')),cv2.COLOR_RGB2BGR)
sc=cv2.imread(P+'scene4.png')
def med(im,pts,r):
    return np.median(np.vstack([im[y-r:y+r,x-r:x+r].reshape(-1,3) for x,y in pts]),0)
t=med(ref,[(1520,560),(1373,787),(1640,773),(1507,1080),(933,1600),(1973,2000)],16)
s=med(sc,[(520,290),(445,440),(610,440),(520,610),(300,1030),(640,1065)],8)
print('ref',t[::-1],'scene',s[::-1])
roi=np.zeros(sc.shape[:2],np.uint8)
for poly in ([(385,250),(520,212),(610,255),(668,330),(675,420),(625,520),(585,570),(600,650),(555,745),(520,775),(485,745),(435,640),(440,560),(395,470),(362,365),(390,345)],
             [(500,890),(720,875),(805,895),(805,935),(760,945),(890,995),(885,1030),(700,1040),(560,1030)],
             [(150,1040),(255,978),(420,1005),(560,1015),(700,1032),(800,1090),(800,1135),(640,1130),(520,1112),(330,1108),(300,1066),(200,1060),(150,1058)]):
    cv2.fillPoly(roi,[np.int32(poly)],255)
cv2.fillPoly(roi,[np.int32([(505,975),(562,955),(595,1028),(510,1024)])],255)
h,sat,v=cv2.split(cv2.cvtColor(sc,cv2.COLOR_BGR2HSV))
skin=(((h>=3)&(h<=23))&(sat>48)&(v>60)).astype(np.uint8)*255
m=cv2.morphologyEx(skin&roi,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
cv2.ellipse(m,(526,485),(50,23),0,0,360,0,-1)  # keep her lipstick as generated
a=cv2.GaussianBlur(m,(0,0),1.6).astype(np.float32)[...,None]/255
# match in LAB: depth by gamma on L (highlights stay), colour moved only part way (the outdoor shade in the original is cool)
k=float(sys.argv[1]) if len(sys.argv)>1 else .85
kc=float(sys.argv[2]) if len(sys.argv)>2 else .5
lab=lambda v:cv2.cvtColor(np.uint8([[v]]),cv2.COLOR_BGR2LAB)[0,0].astype(np.float32)
T,S0=lab(t),lab(s);print('LAB ref',T,'scene',S0)
L=cv2.cvtColor(sc,cv2.COLOR_BGR2LAB).astype(np.float32)
g=np.log((S0[0]+(T[0]-S0[0])*k)/255)/np.log(S0[0]/255)
L[...,0]=255*(L[...,0]/255)**g
L[...,1:]+=(T[1:]-S0[1:])*kc
dark=cv2.cvtColor(np.clip(L,0,255).astype(np.uint8),cv2.COLOR_LAB2BGR)
o=np.clip(sc*(1-a)+dark*a,0,255).astype(np.uint8)
cv2.imwrite(P+'scene4t.png',o)
cv2.imwrite('/tmp/mask.png',np.where(m[...,None]>0,(0,255,0),sc).astype(np.uint8))
cmp=lambda im:cv2.resize(im[200:760,330:720],(585,840))
r=cv2.resize(ref[350:1470,1110:1890],(585,840),interpolation=cv2.INTER_AREA)
cv2.imwrite('/tmp/cmp.png',np.hstack([r,cmp(sc),cmp(o)]))
