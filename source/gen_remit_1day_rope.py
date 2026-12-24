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
N='/home/claude/nib-posts/source/NokiaBold.ttf'
sh=Image.new('RGBA',lay.size,(0,0,0,0)); ds=ImageDraw.Draw(sh)
def line2(t,size,x,top,col,font=F,dd=None,stroke=0):
    f=ImageFont.truetype(font,int(size*S*SS)); bb=f.getbbox(t)
    (dd or d).text((x*S*SS-bb[0],top*S*SS-bb[1]),t,font=f,fill=col,stroke_width=int(stroke*S*SS),stroke_fill=col)
    return (bb[2]-bb[0])/(S*SS),(bb[3]-bb[1])/(S*SS)
top=186; G=16; HS=160
for t in ['ከተፍ','እያልን','ነው!']:
    line2(t,HS,X+2,top+3,(129,72,29,110),dd=ds)
    w,h=line2(t,HS,X,top,Y); top+=h+G
sh=sh.filter(ImageFilter.GaussianBlur(6*SS))
sh.alpha_composite(lay); lay=sh; d=ImageDraw.Draw(lay)
f=ImageFont.truetype(N,int(44*S*SS)); bb=f.getbbox('1 ቀን ቀረው!')
tw=(bb[2]-bb[0])/(S*SS); th=(bb[3]-bb[1])/(S*SS)
px,py=26,15; pt=top-G+22; ph=th+2*py; pw=tw+2*px
d.rounded_rectangle([X*S*SS,pt*S*SS,(X+pw)*S*SS,(pt+ph)*S*SS],radius=int(ph/2*S*SS),fill=B)
d.text(((X+px)*S*SS-bb[0],(pt+py)*S*SS-bb[1]),'1 ቀን ቀረው!',font=f,fill=(255,255,255),stroke_width=int(0.6*S*SS),stroke_fill=(255,255,255))
print('pill',X,pt,pw,ph)
lay=lay.resize((1654,1654),Image.LANCZOS)
img=img.convert('RGBA'); img.alpha_composite(lay); img.convert('RGB').save(OUT)
