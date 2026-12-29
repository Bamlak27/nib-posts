# Cuts the 7 partner hex tiles out of Bamlak's New Year reference (1280px) as transparent PNGs, 3x Lanczos
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops
r=Image.open(sys.argv[1]).convert('RGB'); out=sys.argv[2]
B={
'kacha':((180,390,362,553),[(16,245),(150,18),(400,18),(531,245),(395,473),(155,473)]),
'swift':((886,365,1065,525),[(20,243),(150,17),(395,17),(519,243),(392,464),(150,464)]),
'moneygram':((998,558,1180,722),[(10,240),(140,15),(390,15),(531,240),(405,475),(135,475)]),
'ria':((1006,778,1195,936),[(20,235),(150,17),(420,17),(547,235),(420,457),(150,457)]),
'mastercard':((915,962,1090,1120),[(18,225),(140,18),(385,18),(504,225),(385,460),(140,460)]),
'western':((186,942,358,1100),[(15,240),(145,18),(375,18),(499,240),(370,455),(145,455)]),
'dahabshiil':((94,668,270,828),[(16,250),(140,20),(390,20),(511,250),(385,460),(135,460)])}
for k,(b,p) in B.items():
    c=r.crop(b);c=c.resize((c.width*3,c.height*3),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2,70,2))
    S=4;m=Image.new('L',(c.width*S,c.height*S),0);ImageDraw.Draw(m).polygon([(x*S,y*S) for x,y in p],fill=255)
    m=m.resize(c.size,Image.LANCZOS)
    m=m.filter(ImageFilter.GaussianBlur(13)).point(lambda v:max(0,min(255,int((v-146)*12))))  # round corners + ~2px inset
    m=m.filter(ImageFilter.GaussianBlur(.8))
    c=c.convert('RGBA');c.putalpha(m);c=c.crop(m.getbbox());c.save(f'{out}/gb_{k}.png');print(k,c.size)
# MoneyGram: its wordmark touches the tile edge in the source, so set the same logo a little smaller on its own tile
b=B['moneygram'][0];c=r.crop(b);c=c.resize((c.width*3,c.height*3),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2,70,2))
tile=Image.open(f'{out}/gb_moneygram.png');a=tile.getchannel('A')
import numpy as np
ys=np.array(tile.convert('RGB')).astype(int)
col=ys[:, 330].copy(); col[160:310]=np.linspace(col[158],col[312],150)            # clean vertical column of the tile
clean=np.repeat(col[:,None,:],tile.width,1).clip(0,255).astype('uint8')
clean=Image.fromarray(clean).filter(ImageFilter.GaussianBlur(3))
logo=c.crop((26,180,532,318));bg=np.array(logo).astype(float)
base=np.median(bg[:8].reshape(-1,3),0); mul=(bg/base/.90).clip(0,1)                      # multiply layer keeps exact logo colours
lw=int(logo.width*.86);lh=int(logo.height*.86)
_m=mul.min(2)>.93;mul[_m]=1
mulI=np.array(Image.fromarray((mul*255).astype('uint8')).resize((lw,lh),Image.LANCZOS)).astype(float)/255
x=(tile.width-lw)//2;y=(tile.height-lh)//2+6
arr=np.array(clean).astype(float);arr[y:y+lh,x:x+lw]*=mulI
t=Image.fromarray(arr.clip(0,255).astype('uint8')).convert('RGBA');t.putalpha(a);t.save(f'{out}/gb_moneygram.png')
