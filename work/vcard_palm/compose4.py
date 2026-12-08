import sys
from PIL import Image, ImageDraw, ImageChops, ImageFilter
base=Image.open(sys.argv[1]).convert('RGB'); out=sys.argv[2]
F=2; W,H=base.size
big=base.resize((W*F,H*F),Image.LANCZOS).convert('RGBA')
cards=[('../../source/virtual_card_flat.png',6),('../../source/elite_card.png',0),('../../source/mc_card.png',-6)]
CW=204; GAP=10; cy_mid=790; cx_mid=470; dy={6:9,0:0,-6:9}; SS=2
step=CW+GAP+6
def make(path,angle):
    im=Image.open(path).convert('RGBA')
    w=CW*F*SS; h=round(w*im.height/im.width)
    im=im.resize((w,h),Image.LANCZOS)
    r=int(w*0.045)
    m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),r,fill=255)
    im.putalpha(ImageChops.multiply(im.getchannel('A'),m))
    im=im.rotate(angle,resample=Image.BICUBIC,expand=True)
    return im.resize((im.width//SS,im.height//SS),Image.LANCZOS)
for i,(p,a) in enumerate(cards):
    c=make(p,a)
    x=int((cx_mid+(i-1)*step)*F-c.width/2); y=int((cy_mid+dy[a])*F-c.height/2)
    big.alpha_composite(c,(x,y))
big.convert('RGB').save(out); print(out)
