from PIL import Image, ImageDraw, ImageFilter
import numpy as np, cv2
S='/home/claude/nib-posts/source/'
def rr(w,h,r,ss=4):
    m=Image.new('L',(w*ss,h*ss),0);ImageDraw.Draw(m).rounded_rectangle((0,0,w*ss-1,h*ss-1),r*ss,fill=255);return m.resize((w,h),Image.LANCZOS)
# QR stand
q=cv2.imread('qr.png')
src=np.float32([[134,204],[882,204],[896,1340],[128,1340]]);W,H=760,1136
f=cv2.warpPerspective(q,cv2.getPerspectiveTransform(src,np.float32([[0,0],[W,0],[W,H],[0,H]])),(W,H),flags=cv2.INTER_CUBIC)
im=Image.fromarray(f[:,:,::-1]).convert('RGBA');im.putalpha(rr(W,H,14));im.save('it_qr.png')
# card, flattened
c=np.array(Image.open('card.png').convert('RGBA'))[:,:,:3]
src=np.float32([[11,91],[511,9],[509,466],[15,388]]);W,H=1000,631
f=cv2.warpPerspective(c,cv2.getPerspectiveTransform(src,np.float32([[0,0],[W,0],[W,H],[0,H]])),(W,H),flags=cv2.INTER_CUBIC)
bl=cv2.GaussianBlur(f,(0,0),2);f=cv2.addWeighted(f,1.5,bl,-.5,0)
im=Image.fromarray(f).convert('RGBA');im.putalpha(rr(W,H,46));im.save('it_card.png')
# smartphone with the real home screen
u=Image.open('home_ui.png').convert('RGBA').crop((0,0,1170,2426));w,h=u.size;B=34;R=150
W,H=w+2*B,h+2*B
fr=Image.new('RGBA',(W+16,H),(0,0,0,0))
d=ImageDraw.Draw(fr)
for y,l in ((560,150),(760,260),(1060,260)):d.rounded_rectangle((0,y,20,y+l),8,fill=(70,62,56,255))
d.rounded_rectangle((W-6,820,W+15,1200),8,fill=(70,62,56,255))
g=np.linspace(0,1,W);g=(120-70*np.abs(np.sin(g*9))).astype(np.uint8);g=np.repeat(g[None],H,0)
metal=Image.fromarray(np.dstack([g,(g*.93).astype(np.uint8),(g*.86).astype(np.uint8)])).convert('RGBA');metal.putalpha(rr(W,H,R+B,2));fr.alpha_composite(metal,(8,0))
k=Image.new('RGBA',(W-16,H-16),(12,11,10,255));k.putalpha(rr(W-16,H-16,R+B-8,2));fr.alpha_composite(k,(16,8))
u.putalpha(rr(w,h,R,2));fr.alpha_composite(u,(B+8,B))
fr.save('it_phone.png')
p=Image.open(S+'pos_src.png').convert('RGBA');a=np.array(p)[:,:,3];ys,xs=np.where(a>20);p.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1)).save('it_pos.png')
m=Image.new('RGBA',(1500,560),(200,165,140,255));x=20
for n in ('phone','card','pos','qr','button'):
    i=Image.open(f'it_{n}.png');print(n,i.size);s=(500/i.height) if n!='card' else 340/i.width;i=i.resize((int(i.width*s),int(i.height*s)),Image.LANCZOS);m.alpha_composite(i,(x,(560-i.height)//2));x+=i.width+30
m.save('/tmp/items.png')
