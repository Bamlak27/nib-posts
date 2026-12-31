from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np,cv2,glob
d='../work/xmasstory/'
W,H=1656,2944
sc=Image.open(d+'scene.png').resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6,45,2))
s=np.array(sc).astype(np.float32)
small=np.array(Image.open(d+'scene.png')).astype(np.float32)
def key(x):
    g=x[:,:,1]-np.maximum(x[:,:,0],x[:,:,2]); return np.clip((g-30)/130,0,1)
a=cv2.resize(key(small),(W,H),interpolation=cv2.INTER_CUBIC)
a=np.clip((a-.15)/.7,0,1)
core=(a>.5).astype(np.uint8)
n,l,st,_=cv2.connectedComponentsWithStats(core);i=1+np.argmax(st[1:,4])
region=cv2.dilate((l==i).astype(np.uint8),np.ones((9,9),np.uint8))
a=a*region
# despill any green fringe around the screen
ring=cv2.dilate(region,np.ones((15,15),np.uint8)).astype(bool)
mx=np.maximum(s[:,:,0],s[:,:,2])
s[:,:,1]=np.where(ring&(s[:,:,1]>mx),mx,s[:,:,1])
ui=Image.open(glob.glob('/tmp/claude-tool-results/*/project-files/*Homepage_Interface.PNG')[0]).convert('RGB').crop((0,0,1170,2420))
top=ui.getpixel((500,6)); bot=ui.getpixel((60,2405))
p=Image.new('RGB',(1170,2812),bot); dr=ImageDraw.Draw(p); dr.rectangle((0,0,1170,200),fill=top); p.paste(ui,(0,200))
f=ImageFont.truetype('Poppins-600.ttf',46); ink=(60,40,20)
dr.text((95,62),'9:41',font=f,fill=ink)
for k in range(4): dr.rectangle((905+k*19,108-12-k*9,917+k*19,108),fill=ink)
dr.rounded_rectangle((1000,72,1085,110),10,outline=ink,width=4); dr.rectangle((1008,80,1068,102),fill=ink); dr.rectangle((1089,83,1095,99),fill=ink)
k=1656/941
q=np.float32([[145,624],[465,458],[864,1227],[544,1393]])
c=q.mean(0); q=(c+(q-c)*1.006)*k
S=2
M=cv2.getPerspectiveTransform(np.float32([[0,0],[1170,0],[1170,2812],[0,2812]]),q*S)
w=cv2.warpPerspective(np.array(p),M,(W*S,H*S),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
w=cv2.resize(w,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)
out=s*(1-a[...,None])+w*a[...,None]
Image.fromarray(np.clip(out,0,255).astype(np.uint8)).save('photo_xmas_story.png')
print('ok')
