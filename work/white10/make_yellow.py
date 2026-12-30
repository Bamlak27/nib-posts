# 3D plain white "10%": rounded bevel face + extruded side, lit from top-left
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
S=2; W,H=1504*S,780*S
F='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
f=ImageFont.truetype(F,620*S); f.set_variation_by_axes([900])
m=Image.new('L',(W*2,H*2),0); d=ImageDraw.Draw(m); d.text((100,100),'10%',font=f,fill=255)
m=m.crop(m.getbbox()); DEPTH=38*S
tw=W-60*S-DEPTH//2; th=round(m.height*tw/m.width)
if th>H-60*S-DEPTH: th=H-60*S-DEPTH; tw=round(m.width*th/m.height)
m=m.resize((tw,th),Image.LANCZOS)
full=Image.new('L',(W,H),0); full.paste(m,((W-tw-DEPTH//2)//2,30*S))
a=np.asarray(full,float)/255; inside=a>.5
# rounded bevel
B=34*S; dist=nd.distance_transform_edt(inside); t=np.clip(dist/B,0,1)
hgt=nd.gaussian_filter(np.sqrt(np.clip(1-(1-t)**2,0,1))*B,3*S)
gy,gx=np.gradient(hgt); n=np.dstack([-gx,-gy,np.ones_like(gx)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
L=np.array([-.45,-.62,.64]); L/=np.linalg.norm(L)
dif=np.clip(n@L,0,1); Hf=L+[0,0,1]; Hf/=np.linalg.norm(Hf); spec=np.clip(n@Hf,0,1)**40
yy=np.clip((np.arange(H)-30*S)/th,0,1)[:,None]
base=np.array([255,193,28])-yy[...,None]*np.array([8,24,12])
shade=(dif-L[2])
face=base+np.where(shade>0,shade*70,shade*110)[...,None]*np.array([.7,.95,.5])+spec[...,None]*np.array([20,48,90])
face=np.clip(face,0,255)
# extruded side: stack shifted copies, darker toward the back
out=np.zeros((H,W,4))
def over(rgb,al):
    oa=al+out[...,3]*(1-al)
    out[...,:3]=(rgb*al[...,None]+out[...,:3]*(out[...,3]*(1-al))[...,None])/np.maximum(oa,1e-6)[...,None]; out[...,3]=oa
for i in range(DEPTH,0,-1):
    al=nd.shift(a,(i,i*.45),order=1); k=i/DEPTH
    over(np.ones((H,W,3))*(np.array([205,138,10])-np.array([75,55,4])*k),al)
over(face,a)
im=Image.fromarray(np.dstack([out[...,:3],out[...,3]*255]).clip(0,255).astype(np.uint8),'RGBA').resize((1504,780),Image.LANCZOS)
im.save('source/yellow_3d_10.png')
