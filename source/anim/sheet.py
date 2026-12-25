import sys,os
from playwright.sync_api import sync_playwright
from PIL import Image
ts=[float(x) for x in sys.argv[1].split(',')]
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={"width":1254,"height":1254},device_scale_factor=0.3)
    pg.goto("file://"+os.path.abspath('nibtera-xmas-tree-anim.html'));pg.wait_for_timeout(1500)
    ims=[]
    for t in ts:
        pg.evaluate(f"setT({t})");pg.screenshot(path='/tmp/f.png');ims.append(Image.open('/tmp/f.png').convert('RGB'))
    b.close()
w,h=ims[0].size;c=Image.new('RGB',(w*3,h*((len(ims)+2)//3)),'white')
for i,im in enumerate(ims):c.paste(im,((i%3)*w,(i//3)*h))
c.save('/tmp/sheet.jpg',quality=85)
