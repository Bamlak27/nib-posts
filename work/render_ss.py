import sys,os
from playwright.sync_api import sync_playwright
from PIL import Image
src,out,k=sys.argv[1],sys.argv[2],int(sys.argv[3])
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={"width":1254,"height":1254},device_scale_factor=k)
    pg.goto("file://"+os.path.abspath(src));pg.wait_for_timeout(1500);pg.screenshot(path="/tmp/ss_big.png");b.close()
Image.open("/tmp/ss_big.png").convert("RGB").resize((1254,1254),Image.LANCZOS).save(out)
