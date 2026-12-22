# front-facing screen overlay + brown footer pieces (run from source/)
import sys
from PIL import Image, ImageDraw
UI=sys.argv[1]
sc=Image.open('ntvend_scene.png').convert('RGB')
x0,y0,w,h=473,303,308,650; K=4
ui=Image.open(UI).convert('RGB').crop((0,0,1170,2426))
full=round(1170*h/w)
c=Image.new('RGB',(1170,full)); c.paste(ui,(0,0))
c.paste(ui.crop((0,2424,1170,2426)).resize((1170,full-2426)),(0,2426))
c=c.resize((w*K,h*K),Image.LANCZOS)
m=Image.new('L',(w*K,h*K),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w*K-1,h*K-1),40*K,fill=255)
big=sc.resize((1254*K,1254*K),Image.BICUBIC); big.paste(c,(x0*K,y0*K),m)
sc.paste(big.resize((1254,1254),Image.LANCZOS).crop((x0,y0,x0+w,y0+h)),(x0,y0))
sc.save('ntvend_scene_ui.png')
B=(129,72,29); CR=(255,246,237)
for n in ['soc','qr','hot','sig']:
    im=Image.open(f'c_{n}.png').convert('RGBA'); px=im.load()
    for y in range(im.height):
        for x in range(im.width):
            r,g,b,a=px[x,y]
            if n=='soc':
                t=min(1,max(0,(g-60)/(170-60)))  # honey -> brown, dark glyph -> cream
                px[x,y]=tuple(round(CR[i]*(1-t)+B[i]*t) for i in range(3))+(a,)
            else: px[x,y]=B+(a,)
    im.save(f'br_{n}.png')
