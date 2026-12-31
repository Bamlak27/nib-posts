# python3 anim45/render.py            -> anim45/v.mp4 (10s, 2 workers)
# python3 anim45/render.py 0.5,3,9.9  -> preview stills in /tmp/f_*.jpg
import os,subprocess,sys
from multiprocessing import Process
from playwright.sync_api import sync_playwright
N,FPS=300,30
def page(p):
    b=p.chromium.launch();pg=b.new_page(viewport={"width":1080,"height":1350})
    pg.on('pageerror',lambda e:print('ERR',e));pg.goto("file://"+os.path.abspath('nibtera-xmas-45-anim.html'))
    pg.evaluate("Promise.all([window.ready,document.fonts.ready,...[...document.images].map(i=>i.decode())])");pg.wait_for_timeout(500);return b,pg
def part(k,a,z):
    o=f'anim45/p{k}.tmp.mp4'
    ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','image2pipe','-framerate',str(FPS),'-c:v','mjpeg','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','16','-preset','fast',o],stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b,pg=page(p)
        for i in range(a,z):
            pg.evaluate(f"setT({i/FPS})");ff.stdin.write(pg.screenshot(type='jpeg',quality=94))
        b.close()
    ff.stdin.close()
    if ff.wait()==0: os.replace(o,f'anim45/p{k}.mp4')
if __name__=='__main__':
    if len(sys.argv)>1:
        with sync_playwright() as p:
            b,pg=page(p);print(pg.evaluate("window.marks"))
            for t in sys.argv[1].split(','):
                pg.evaluate(f"setT({t})");pg.screenshot(path=f'/tmp/f_{t}.jpg',type='jpeg',quality=92)
            b.close()
    else:
        ps=[Process(target=part,args=(0,0,N//2)),Process(target=part,args=(1,N//2,N))]
        [x.start() for x in ps];[x.join() for x in ps]
        open('anim45/l.txt','w').write("file 'p0.mp4'\nfile 'p1.mp4'\n")
        subprocess.run('ffmpeg -y -v error -f concat -i anim45/l.txt -c copy anim45/v.mp4',shell=True,check=True)
        for f in('p0.mp4','p1.mp4','l.txt'):os.remove('anim45/'+f)
