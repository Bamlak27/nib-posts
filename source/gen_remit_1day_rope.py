import cv2,numpy as np,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
SRC,OUT=sys.argv[1],sys.argv[2]
S=1654/1080
img=Image.open(SRC).convert('RGB')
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
top=186; G=14; HS=150
for t in ['ከተፍ','እያልን','ነው!']:
    line2(t,HS,X+2,top+3,(129,72,29,90),dd=ds)
    w,h=line2(t,HS,X,top,B); top+=h+G
P='/home/claude/nib-posts/source/Poppins-600.ttf'
ny=top-G+20
line2('NIBtera Remit',42,X+1.5,ny+2,(129,72,29,120),font=P,dd=ds)
sh=sh.filter(ImageFilter.GaussianBlur(6*SS))
sh.alpha_composite(lay); lay=sh; d=ImageDraw.Draw(lay)
w2,h2=line2('NIBtera Remit',42,X,ny,Y,font=P)
print('nibtera line',X,ny,w2,h2)
# pill
f=ImageFont.truetype(N,int(40*S*SS)); bb=f.getbbox('1 ቀን ብቻ!')
tw=(bb[2]-bb[0])/(S*SS); th=(bb[3]-bb[1])/(S*SS)
px,py=24,14; pt=ny+h2+18; ph=th+2*py; pw=tw+2*px
d.rounded_rectangle([X*S*SS,pt*S*SS,(X+pw)*S*SS,(pt+ph)*S*SS],radius=int(ph/2*S*SS),fill=Y)
d.text(((X+px)*S*SS-bb[0],(pt+py)*S*SS-bb[1]),'1 ቀን ብቻ!',font=f,fill=B,stroke_width=int(0.6*S*SS),stroke_fill=B)
print('pill',X,pt,pw,ph)
lay=lay.resize((1654,1654),Image.LANCZOS)
img=img.convert('RGBA'); img.alpha_composite(lay); img.convert('RGB').save(OUT)
