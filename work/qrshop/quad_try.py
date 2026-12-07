import sys
from PIL import Image,ImageDraw
q=[tuple(map(float,p.split(','))) for p in sys.argv[1:5]]
im=Image.open('scene.png').convert('RGB')
x0,y0=320,540
c=im.crop((x0,y0,x0+340,y0+420)).resize((1020,1260),Image.LANCZOS);d=ImageDraw.Draw(c)
P=[((x-x0)*3,(y-y0)*3) for x,y in q]
d.line(P+[P[0]],fill=(0,255,255),width=2)
c.save('/tmp/q.png')
