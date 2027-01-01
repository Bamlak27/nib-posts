# Virtual Card phone: the supplied "NIB Virtual Card page.jpg" screen in the same frame as the app phone
from PIL import Image, ImageDraw
import numpy as np
def rr(w,h,r,ss=2):
    m=Image.new('L',(w*ss,h*ss),0);ImageDraw.Draw(m).rounded_rectangle((0,0,w*ss-1,h*ss-1),r*ss,fill=255);return m.resize((w,h),Image.LANCZOS)
u=Image.open('vc_page.jpg').convert('RGBA');u=u.crop((0,0,540,1090)) # drop the black Android key bar only
u=u.resize((1170,round(1090*1170/540)),Image.LANCZOS);w,h=u.size;B=34;R=150;W,H=w+2*B,h+2*B
fr=Image.new('RGBA',(W+16,H),(0,0,0,0));d=ImageDraw.Draw(fr)
for y,l in ((560,150),(760,260),(1060,260)):d.rounded_rectangle((0,y,20,y+l),8,fill=(70,62,56,255))
d.rounded_rectangle((W-6,820,W+15,1200),8,fill=(70,62,56,255))
g=np.linspace(0,1,W);g=(120-70*np.abs(np.sin(g*9))).astype(np.uint8);g=np.repeat(g[None],H,0)
m=Image.fromarray(np.dstack([g,(g*.93).astype(np.uint8),(g*.86).astype(np.uint8)])).convert('RGBA');m.putalpha(rr(W,H,R+B));fr.alpha_composite(m,(8,0))
k=Image.new('RGBA',(W-16,H-16),(12,11,10,255));k.putalpha(rr(W-16,H-16,R+B-8));fr.alpha_composite(k,(16,8))
u.putalpha(rr(w,h,R));fr.alpha_composite(u,(B+8,B))
fr.resize((round(fr.width*900/fr.height),900),Image.LANCZOS).save('/home/claude/nib-posts/source/gg_vcard.png',optimize=True)
