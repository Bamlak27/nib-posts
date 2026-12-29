# nibtera-remit-globe scene: stitch -> exact Remit splash on phone -> lift 104px + ease the globe down to fill the bottom
import cv2,numpy as np,os
from playwright.sync_api import sync_playwright
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../source'))
im=cv2.imread('photo_remit_globe_raw.png')
# screen mask
sub=im.astype(int); m=((sub.min(2)>205)).astype(np.uint8)
box=np.zeros_like(m);box[448:570,352:426]=1;m&=box
n,l,s,_=cv2.connectedComponentsWithStats(m,connectivity=4);k=l[510,389];assert k
M=(l==k).astype(np.uint8);ys,xs=np.nonzero(M);print('bbox',xs.min(),xs.max(),ys.min(),ys.max(),M.sum())
y0,y1=ys.min(),ys.max();x0,x1=xs.min(),xs.max()
def fit(pts,axis):
    p=np.polyfit(pts[:,1-axis],pts[:,axis],1);return p
L=[];R=[];T=[];B=[]
for y in range(y0+18,y1-18):
    r=np.nonzero(M[y])[0];L.append((r[0],y));R.append((r[-1]+1,y))
for x in range(x0+16,x1-16):
    r=np.nonzero(M[:,x])[0];T.append((x,r[0]));B.append((x,r[-1]+1))
L,R,T,B=map(np.array,(L,R,T,B))
pl,pr=fit(L,0),fit(R,0);pt,pb=fit(T,1),fit(B,1) # x=a*y+b ; y=c*x+d
def X(p,q): # x=p0*y+p1, y=q0*x+q1
    y=(q[0]*p[1]+q[1])/(1-q[0]*p[0]);return [p[0]*y+p[1],y]
q=np.float32([X(pl,pt),X(pr,pt),X(pr,pb),X(pl,pb)]);print(q)
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':390,'height':820},device_scale_factor=2);pg.goto('file://'+os.path.abspath('phone_remit_splash.html'));pg.wait_for_timeout(800);pg.screenshot(path='/tmp/ui.png');b.close()
ui=cv2.imread('/tmp/ui.png');H,W=ui.shape[:2]
# work at output scale 1654/1254 *... keep a 2x scene so the small screen stays crisp
Z=2;K=3;big=cv2.resize(im,None,fx=Z,fy=Z,interpolation=cv2.INTER_CUBIC);N=1254*Z
ui=cv2.resize(ui,(W//2,H//2),interpolation=cv2.INTER_AREA);H,W=ui.shape[:2]
A=cv2.getPerspectiveTransform(np.float32([[0,0],[W,0],[W,H],[0,H]]),q*Z*K)
rx,ry,rw,rh=330*Z,430*Z,110*Z,150*Z;S=np.float32([[1,0,-rx*K],[0,1,-ry*K],[0,0,1]])
w=cv2.resize(cv2.warpPerspective(ui,S@A,(rw*K,rh*K),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE),(rw,rh),interpolation=cv2.INTER_AREA)
a=cv2.resize(cv2.GaussianBlur(M.astype(np.float32),(0,0),.5),None,fx=Z,fy=Z,interpolation=cv2.INTER_CUBIC)[ry:ry+rh,rx:rx+rw,None].clip(0,1)
roi=big[ry:ry+rh,rx:rx+rw];big[ry:ry+rh,rx:rx+rw]=(w*a+roi*(1-a)).round().astype(np.uint8)
# lift
HH=N;UP=104*Z;y=np.arange(HH,dtype=np.float32);b0=900*Z;yy=b0-UP;n=HH-1-yy;t=np.clip((y-yy)/n,0,1);D=HH-1-b0
src=np.where(y>yy,b0+n*t+(D-n)*t*t,y+UP).astype(np.float32)
mx,my=np.meshgrid(np.arange(N,dtype=np.float32),src)
cv2.imwrite('photo_remit_globe.png',cv2.remap(big,mx,my,cv2.INTER_CUBIC))
cv2.imwrite('/tmp/ph.png',cv2.resize(big[ry-20:ry+rh+20,rx-40:rx+rw+40],None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC))
