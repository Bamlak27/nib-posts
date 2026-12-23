import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
K=2
card=cv2.imread('id_new_base.png').astype(np.float32)
H,W=card.shape[:2]
# SEX value: Male -> Female
c8=np.clip(card,0,255).astype(np.uint8)
reg=(727*K,341*K,792*K,391*K); sub=c8[reg[1]:reg[3],reg[0]:reg[2]]
dark=(cv2.cvtColor(sub,cv2.COLOR_BGR2GRAY)<120).astype(np.uint8)*255
mk=np.zeros((H,W),np.uint8); mk[reg[1]:reg[3],reg[0]:reg[2]]=cv2.dilate(dark,np.ones((9,9),np.uint8))
c8=cv2.inpaint(c8,mk,4,cv2.INPAINT_TELEA)
im=Image.fromarray(c8[...,::-1]);d=ImageDraw.Draw(im)
am=ImageFont.truetype('/home/claude/nib-posts/source/NokiaBold.ttf',22*K)
import glob
en=ImageFont.truetype([f for f in glob.glob('/usr/share/fonts/truetype/google-fonts/*') if f.endswith(('Urbanist-Bold.ttf','Outfit-Bold.ttf','Poppins-Bold.ttf'))][0],20*K)
d.text((733*K,353*K),'ሴት',font=am,fill=(12,12,12),anchor='lm'); d.text((732*K,378*K),'Female',font=en,fill=(12,12,12),anchor='lm')
im.save('id_lucy2.png'); print(im.size,en.getname())
