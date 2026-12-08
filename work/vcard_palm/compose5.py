import sys
from PIL import Image, ImageDraw, ImageChops
base=Image.open(sys.argv[1]).convert('RGB'); out=sys.argv[2]
F=2; SS=2; W,H=base.size
big=base.resize((W*F,H*F),Image.LANCZOS).convert('RGBA')
CW=204; CY=782
def rounded(im,r):
    m=Image.new('L',im.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,im.width-1,im.height-1),r,fill=255)
    im=im.convert('RGBA'); im.putalpha(ImageChops.multiply(im.getchannel('A'),m)); return im
def card(path,angle):
    im=Image.open(path).convert('RGBA'); w=CW*F*SS; h=round(w*im.height/im.width)
    im=rounded(im.resize((w,h),Image.LANCZOS),int(w*.045))
    im=im.rotate(angle,resample=Image.BICUBIC,expand=True)
    return im.resize((im.width//SS,im.height//SS),Image.LANCZOS)
def phone(ph_w,angle=0):
    S=F*SS
    ui=Image.open('../../source/vcard_ui.jpg').convert('RGB').crop((0,0,540,1088))
    bz=5.0                      # bezel px (1x)
    sw=ph_w-2*bz; sh=sw*ui.height/ui.width
    pw=int(ph_w*S); ph=int((sh+2*bz)*S)
    body=Image.new('RGBA',(pw,ph),(0,0,0,0)); d=ImageDraw.Draw(body)
    R=int(ph_w*.15*S)
    d.rounded_rectangle((0,0,pw-1,ph-1),R,fill=(190,128,8,255))          # darker honey edge
    d.rounded_rectangle((int(1.2*S),int(1.2*S),pw-1-int(1.2*S),ph-1-int(1.2*S)),R-int(1.2*S),fill=(253,185,25,255))
    d.rounded_rectangle((int(2.8*S),int(2.8*S),pw-1-int(2.8*S),ph-1-int(2.8*S)),R-int(2.8*S),fill=(12,12,14,255))
    scr=ui.resize((int(sw*S),int(sh*S)),Image.LANCZOS)
    scr=rounded(scr,int(ph_w*.11*S))
    body.alpha_composite(scr,(int(bz*S),int(bz*S)))
    d=ImageDraw.Draw(body); cx=pw//2; cy=int((bz+5.5)*S); r=int(2.4*S)
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(10,10,12,255))
    # side buttons
    d.rounded_rectangle((pw-1,int(ph*.22),pw+int(1.2*S)-1,int(ph*.30)),2,fill=(70,70,74,255)) if False else None
    body=body.rotate(angle,resample=Image.BICUBIC,expand=True)
    return body.resize((body.width//SS,body.height//SS),Image.LANCZOS)
cx_mid=470; step=205
items=[(card('../../source/elite_card.png',6),cx_mid-step,CY+10),
       (phone(142),cx_mid,CY-4),
       (card('../../source/mc_card.png',-6),cx_mid+step,CY+10)]
for im,cx,cy in items:
    big.alpha_composite(im,(int(cx*F-im.width/2),int(cy*F-im.height/2)))
big.convert('RGB').save(out); print(out)
