# splits the approved still into layers: phone screen (kept bright), bee-line dots
from PIL import Image,ImageDraw,ImageFilter
import numpy as np,cv2,json
from scipy import ndimage as nd
W,H=1656,2069;k=1656/1122
q=np.float32([[309,460.2],[606,324.2],[908,969.6],[612.3,1107.8]])*k
ph=Image.open('photo_xmas_45.png').convert('RGB')
sc=np.array(Image.open('../work/xmasstory/scene45.png')).astype(np.float32)
g=sc[:,:,1]-np.maximum(sc[:,:,0],sc[:,:,2]);a=np.clip((g-30)/130,0,1)
a=np.clip((cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC)-.15)/.7,0,1)
n,l,st,_=cv2.connectedComponentsWithStats((a>.5).astype(np.uint8));i=1+np.argmax(st[1:,4])
a=a*cv2.dilate((l==i).astype(np.uint8),np.ones((9,9),np.uint8))
o=np.dstack([np.array(ph),(a*255).astype(np.uint8)]);Image.fromarray(o).save('anim45/screen.png')
ph.save('anim45/photo.jpg',quality=95)
im=np.array(Image.open('c_arc_y.png'));lab,n=nd.label(im[:,:,3]>60)
c=[]
for j,s in enumerate(nd.find_objects(lab)):
    ar=int((lab[s]==j+1).sum());c.append((ar,s[1].start,s[0].start,s[1].stop,s[0].stop))
c.sort(reverse=True);print(im.shape,n,c[:14],c[-6:])
