# phone + plinth only, enlarged, on a clean background with honeycomb at the sides (run from source/)
from PIL import Image, ImageDraw, ImageFilter
import numpy as np, cv2, math
src=Image.open('ntvend_scene_ui.png').convert('RGB')
bg=tuple(int(v) for v in np.median(np.array(src)[20:200,20:1230].reshape(-1,3),axis=0))
box=(418,268,838,1066); c=src.crop(box)
m=Image.new('L',c.size,0); ImageDraw.Draw(m).rectangle((18,14,c.width-19,c.height-19),fill=255)
m=m.filter(ImageFilter.GaussianBlur(7))
S=1.1; size=(round(c.width*S),round(c.height*S))
c=c.resize(size,Image.LANCZOS).filter(ImageFilter.UnsharpMask(1,40,2)); m=m.resize(size,Image.LANCZOS)
out=Image.new('RGB',(1254,1254),bg)
out.paste(c,(round(627-(627-box[0])*S),round(312-(292-box[1])*S)),m)
a=np.array(out).astype(np.float32)
free=cv2.erode((np.abs(a-np.array(bg)).max(axis=2)<7).astype(np.uint8),np.ones((17,17),np.uint8))
free=cv2.GaussianBlur(free.astype(np.float32),(0,0),3)
K=4; lay=Image.new('L',(1254*K,1254*K),0); d=ImageDraw.Draw(lay); R=52
for side,cx,step in ((0,0,1),(1254,1254,-1)):
    for i in range(7):
        for j in range(11):
            x=cx+step*i*R*1.5; y=170+j*R*1.732+(i%2)*R*.866
            op=max(0,.6*(1-math.hypot((x-side)*1.05,(y-640)*.62)/440))
            if op<=.03 or y>1100: continue
            d.line([((x+(R-4)*math.cos(math.pi/3*k))*K,(y+(R-4)*math.sin(math.pi/3*k))*K) for k in range(8)],fill=int(op*255),width=4*K,joint='curve')
al=(np.array(lay.resize((1254,1254),Image.LANCZOS))/255.0*free)[...,None]
Image.fromarray((a*(1-al)+np.array([253,185,19])*al).clip(0,255).astype(np.uint8)).save('ntvend_scene_v2.png')
