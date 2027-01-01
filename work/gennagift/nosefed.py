# keep scene_v5 pixels; take only the three sefed wall patches from ChatGPT's edit (scene_v6_gpt.png)
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
old=np.array(Image.open('scene_v5.png').convert('RGB'),float)
new=np.array(Image.open('scene_v6_gpt.png').convert('RGB'),float)
out=old.copy()
for cx,cy,r in [(190,308,92),(1015,333,86),(963,462,68)]:
    yy,xx=np.mgrid[:1254,:1254]; dist=np.hypot(xx-cx,yy-cy)
    ring=(dist>r-4)&(dist<r+6)&((old-new).__abs__().sum(2)<30)
    off=np.median((old-new)[ring],axis=0)
    m=np.clip((r+6-dist)/14,0,1)[...,None]
    out=out*(1-m)+np.clip(new+off,0,255)*m
Image.fromarray(out.round().astype(np.uint8)).save('scene_v6.png')
