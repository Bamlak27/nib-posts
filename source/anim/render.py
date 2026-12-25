import os,subprocess,sys
from playwright.sync_api import sync_playwright
N=300;FPS=30;out='anim/xmas_v.tmp.mp4'
ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','image2pipe','-framerate',str(FPS),'-c:v','mjpeg','-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={"width":1254,"height":1254},device_scale_factor=1080/1254)
    pg.goto("file://"+os.path.abspath('nibtera-xmas-tree-anim.html'));pg.wait_for_timeout(2000)
    for i in range(N):
        pg.evaluate(f"setT({i/FPS})")
        ff.stdin.write(pg.screenshot(type='jpeg',quality=92))
    b.close()
ff.stdin.close();r=ff.wait()
if r==0: os.replace(out,'anim/xmas_v.mp4')
print('ok',r)
