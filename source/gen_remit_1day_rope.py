import cv2,numpy as np,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
SRC,OUT=sys.argv[1],sys.argv[2]
im=cv2.imread(SRC)
y0,y1=178,615
a=im.astype(int); sat=(a.max(-1)-a.min(-1)>22)|(a.sum(-1)<600)
H,W=sat.shape; xx=np.arange(W)[None,:].repeat(H,0); yy=np.arange(H)[:,None].repeat(W,1)
band=(yy>=y0)&(yy<y1)
text=(sat&band&(xx>=36)&(xx<=320)).astype(np.uint8)*255
man=(sat&(yy>=y0-40)&(yy<y1+40)&(xx>320)&(xx<380)).astype(np.uint8)*255
text=cv2.dilate(text,np.ones((7,7),np.uint8)); text[:, 323:]=0
mand=cv2.dilate(man,np.ones((5,5),np.uint8))
clean=cv2.inpaint(im,cv2.bitwise_or(text,mand),9,cv2.INPAINT_TELEA)
keep=(mand>0)&(text==0)
clean[keep]=im[keep]
cv2.imwrite('plate_clean_1080.png',clean)
S=1654/1080
big=cv2.resize(clean,(1654,1654),interpolation=cv2.INTER_LANCZOS4)
bl=cv2.GaussianBlur(big,(0,0),1.2); big=cv2.addWeighted(big,1.35,bl,-0.35,0)
img=Image.fromarray(cv2.cvtColor(big,cv2.COLOR_BGR2RGB))
F='/home/claude/nib-posts/source/AZALKMAR.ttf'
Y=(253,185,19); B=(129,72,29)
SS=2
lay=Image.new('RGBA',(1654*SS,1654*SS),(0,0,0,0)); d=ImageDraw.Draw(lay)
def line(t,size,x,top,col):
    f=ImageFont.truetype(F,int(size*S*SS)); bb=f.getbbox(t)
    d.text((x*S*SS-bb[0],top*S*SS-bb[1]),t,font=f,fill=col)
    return (bb[3]-bb[1])/(S*SS)
X=54
h=line('ከተፍ እያልን',92,X,192,Y)
line('ነው!',92,X,192+h+14,Y)
t2=192+2*h+14+32
h2=line('1 ቀን',170,X,t2,B)
line('ቀረው!',170,X,t2+h2+26,B)
lay=lay.resize((1654,1654),Image.LANCZOS)
img=img.convert('RGBA'); img.alpha_composite(lay); img.convert('RGB').save(OUT)
print('brown bottom',t2+2*h2+26)
