import sys
from PIL import Image,ImageDraw
q=[tuple(map(float,p.split(','))) for p in sys.argv[2:6]]
im=Image.open(sys.argv[1]).convert('RGB');x0,y0=390,700
c=im.crop((x0,y0,x0+230,y0+300)).resize((920,1200),Image.LANCZOS);d=ImageDraw.Draw(c)
P=[((x-x0)*4,(y-y0)*4) for x,y in q];d.line(P+[P[0]],fill=(0,255,255),width=2);c.save('/tmp/q.png')
