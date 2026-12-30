# v2: only the crossed Genna sticks and the NIB disc (cut from star_raw.png) on a drawn honeycomb. No new generation.
import cv2,numpy as np
raw=cv2.imread('star_raw.png').astype(np.float32)
K=1654/1254; SS=4

# ---- one full stick, rebuilt straight from the visible parts ----
def frame(origin,direc,s0,s1,half=200):
    """straight strip: columns = lateral offset, rows = distance s along the axis"""
    d=np.array(direc,float);d/=np.linalg.norm(d);n=np.array([d[1],-d[0]])
    s=np.arange(s0,s1,1/2);l=np.arange(-half,half,1/2)
    L,S=np.meshgrid(l,s)
    X=origin[0]+d[0]*S+n[0]*L;Y=origin[1]+d[1]*S+n[1]*L
    return X.astype(np.float32),Y.astype(np.float32)
def poly_mask(pts,scale,off):
    m=np.zeros((1254*SS,1254*SS),np.uint8)
    p=(np.array(pts,float)/scale+off)*SS
    cv2.fillPoly(m,[p.astype(np.int32)],255,cv2.LINE_AA)
    return cv2.resize(m,(1254,1254),interpolation=cv2.INTER_AREA).astype(np.float32)/255
knob=poly_mask([(85,190),(82,165),(90,140),(110,115),(140,96),(175,90),(205,98),(230,115),(300,195),(380,290),(460,385),(560,485),(650,595),(600,690),(500,690),(420,595),(340,490),(260,400),(180,310),(100,220)],5,(280,360))
hook=poly_mask([(0,215),(80,320),(180,450),(260,555),(340,665),(420,750),(500,810),(580,845),(660,855),(740,845),(810,815),(860,775),(900,720),(920,660),(925,590),(915,530),(890,495),(855,475),(820,472),(790,485),(775,510),(760,560),(735,600),(700,630),(650,650),(590,655),(540,640),(490,615),(420,545),(340,440),(260,345),(180,240),(80,110),(0,20)],4,(760,880))
def strip(mask,origin,direc,s0,s1):
    X,Y=frame(origin,direc,s0,s1,half=200)
    c=cv2.remap(raw,X,Y,cv2.INTER_CUBIC);a=cv2.remap(mask,X,Y,cv2.INTER_LINEAR)
    return c,a
# axes (found from the outlines)
def axis(mask,y0,y1):
    pts=[]
    for y in range(y0,y1,4):
        xs=np.where(mask[y]>.5)[0]
        if len(xs):pts.append((xs.mean(),y))
    p=np.array(pts);k,b=np.polyfit(p[:,1],p[:,0],1);return k,b
ku,bu=axis(knob,405,470);kl,bl=axis(hook,915,985)
du=(ku,1);xs=np.where(hook[905]>.5)[0];kl=.80;bl=xs.mean()-kl*905
dl=(kl,1)
tip=(ku*392+bu,392)
# lower piece: from just below the sefed to the end of the hook
lo_o=(kl*905+bl,905)
loc,loa=strip(hook,lo_o,dl,0,300)
upc,upa=strip(knob,tip,du,-25,135)
def width(a,rows):
    w=(a[rows]>.5).sum(1);return np.median(w[w>0])
wu=width(upa,slice(100,200));wl=width(loa,slice(20,120))
print('widths',wu/2,wl/2,'slopes',ku,kl)
def recentre(c,a,rows,sx):
    cols=np.arange(a.shape[1]);r=a[rows];cx=(r*cols).sum()/r.sum()
    M=np.float32([[sx,0,a.shape[1]/2-cx*sx],[0,1,0]])
    return (cv2.warpAffine(c,M,(a.shape[1],a.shape[0]),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),
            cv2.warpAffine(a,M,(a.shape[1],a.shape[0])))
W=(wu+wl)/2
upc,upa=recentre(upc,upa,slice(100,200),W/wu)
loc,loa=recentre(loc,loa,slice(20,120),W/wl)
# tiled body between knob and hook, taken from the clean lower shaft
body_c=loc[10:150];body_a=loa[10:150]
F=50
def blend(c1,a1,c2,a2,n):
    t=np.linspace(0,1,n)[:,None]
    a=np.concatenate([a1[:-n],a1[-n:]*(1-t)+a2[:n]*t,a2[n:]])
    t=t[...,None]
    c=np.concatenate([c1[:-n],c1[-n:]*(1-t)+c2[:n]*t,c2[n:]])
    return c,a
NU=200          # clean knob rows (at 2x)
c,a=upc[:NU],upa[:NU]
i=0
while c.shape[0]<2*560:
    bc=body_c[::-1] if i%2==0 else body_c
    ba=body_a[::-1] if i%2==0 else body_a
    c,a=blend(c,a,bc,ba,F);i+=1
end=c.shape[0]+90
c,a=blend(c,a,loc[10:],loa[10:],F)
# clean straight edges on the shaft (removes leftovers of the wheat in the source crop)
band=np.clip((W-1.5)/2-np.abs(np.arange(a.shape[1])+.5-a.shape[1]/2)+1,0,1)
a[60:end]=band
ys=np.where((a>.5).any(1))[0];c=c[:ys[-1]+8];a=a[:ys[-1]+8]
cv2.imwrite('/tmp/stick.png',np.dstack([c.clip(0,255),a*255]).astype(np.uint8))

# ---- background: drawn honeycomb on the exact NIB brown ----
N=1654
import sys
LIGHT=len(sys.argv)>1 and sys.argv[1]=='light'
def bgr(h):return np.array([int(h[i:i+2],16) for i in (5,3,1)],np.float32)
base=np.zeros((N,N,3),np.float32)+bgr('#81481d')
yy,xx=np.mgrid[0:N,0:N].astype(np.float32)
def glow(cx,cy,r,col,k):
    global base
    g=np.exp(-(((xx-cx*K)**2+(yy-cy*K)**2)/(r*K)**2))[...,None]*k
    base=base*(1-g)+bgr(col)*g
glow(627,790,430,'#b56b1c',.55)
lines=np.zeros((N*2,N*2),np.uint8)
s=64*K*2
for i in range(-1,18):
    for j in range(-1,18):
        cx=i*1.5*s;cy=j*np.sqrt(3)*s+(i%2)*np.sqrt(3)*s/2
        p=np.array([(cx+s*np.cos(t),cy+s*np.sin(t)) for t in np.arange(6)*np.pi/3],np.int32)
        cv2.polylines(lines,[p],True,255,4,cv2.LINE_AA)
lines=cv2.resize(lines,(N,N),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255
base=base+lines*(bgr('#d98a3a')-base)*.16
vig=np.clip((np.hypot(xx-N/2,yy-N*.55)/(N*.75))-.35,0,1)[...,None]
base=base*(1-.3*vig)

if LIGHT:
    base=np.zeros((N,N,3),np.float32)+bgr('#fdf7ec')
    glow(627,760,460,'#fffefb',.9)
    s=74*K;h=np.sqrt(3)*s
    # loose clusters of outline hexagons round the edges, centre left clean
    def hexpts(cx,cy,r):return np.array([(cx+r*np.cos(t),cy+r*np.sin(t)) for t in np.arange(6)*np.pi/3],np.int32)
    line=np.zeros((N,N),np.uint8);fill=np.zeros((N,N),np.uint8)
    for i,j in [(0,1),(0,2),(1,1),(0,6),(0,7),(1,7),(0,10),(1,10),(2,0),(8,0),(9,0),(10,1),(11,0),(11,1),(11,5),(11,6),(10,6),(11,9),(10,9),(3,0)]:
        cx=i*1.5*s+20;cy=j*h+(i%2)*h/2+10
        cv2.polylines(line,[hexpts(cx,cy,s-5)],True,255,3,cv2.LINE_AA)
    for i,j in [(0,3),(1,8),(10,0),(11,7),(1,0),(10,10)]:
        cx=i*1.5*s+20;cy=j*h+(i%2)*h/2+10
        cv2.fillPoly(fill,[hexpts(cx,cy,s-8)],255,cv2.LINE_AA)
    for m_,col,k in ((line,'#dccdb0',.36),(fill,'#f3e7cf',.45)):
        al=m_.astype(np.float32)[...,None]/255*k;base=base*(1-al)+bgr(col)*al

# ---- place the two mirrored sticks ----
def over(c,a):
    global base
    base=base*(1-a[...,None])+c*a[...,None]
CX,CY,Z=627,750,1.02
d=np.array([(ku+kl)/2,1.0]);d/=np.linalg.norm(d);n=np.array([d[1],-d[0]])
cross=366.0                     # distance from the knob tip (raw px) to the crossing point
rows,cols=a.shape
def place(mirror):
    sc=Z*K/2                    # strip is 2x raw
    dd=d*sc;nn=n*sc
    ox=CX*K-d[0]*cross*Z*K-n[0]*(cols/2)*sc
    ks=np.where((a>.5).any(1))[0][0]
    oy=CY*K-d[1]*cross*Z*K-n[1]*(cols/2)*sc
    ox-=d[0]*ks*sc;oy-=d[1]*ks*sc
    M=np.float32([[nn[0],dd[0],ox],[nn[1],dd[1],oy]])
    if mirror:M=np.float32([[-M[0,0],-M[0,1],2*CX*K-M[0,2]],M[1]])
    return (cv2.warpAffine(c,M,(N,N),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE),
            np.clip(cv2.warpAffine(a,M,(N,N),flags=cv2.INTER_LINEAR),0,1))
def shadow(al,dx,dy,blur,k):
    sh=cv2.warpAffine(al,np.float32([[1,0,dx],[0,1,dy]]),(N,N))
    sh=cv2.GaussianBlur(sh,(0,0),blur)*k
    over(np.zeros((N,N,3),np.float32)+bgr('#8a5a2a' if LIGHT else '#2e1503'),sh*(.6 if LIGHT else 1))
BG='bg' in sys.argv
for m in (() if BG else (True,False)):
    col,al=place(m);shadow(al,8,18,13,.55);over(col,al)

if BG:
    cv2.imwrite('../../source/photo_gena_bg_light.png' if LIGHT else '../../source/photo_gena_bg.png',(base.clip(0,255)+.5).astype(np.uint8));sys.exit()
# ---- NIB disc ----
R=162
disc=raw
dx,dy,dr=627.0,722.5,134.5
f=R*K/dr
M=np.float32([[f,0,CX*K-dx*f],[0,f,CY*K-dy*f]])
dc=cv2.warpAffine(disc,M,(N,N),flags=cv2.INTER_LANCZOS4)
da=np.zeros((N*SS,N*SS),np.uint8)
cv2.circle(da,(int(CX*K*SS),int(CY*K*SS)),int((R*K-1.5)*SS),255,-1,cv2.LINE_AA)
da=cv2.resize(da,(N,N),interpolation=cv2.INTER_AREA).astype(np.float32)/255
shadow(da,6,22,20,.7)
glow_m=cv2.GaussianBlur(da,(0,0),16)*(0 if LIGHT else .55)*(1-da)
over(np.zeros((N,N,3),np.float32)+bgr('#f3a524'),glow_m)
bl=cv2.GaussianBlur(dc,(0,0),1.2);dc=dc+(dc-bl)*.4
over(dc,da)
cv2.imwrite('../../source/photo_genabonus2_light.png' if LIGHT else '../../source/photo_genabonus2.png',(base.clip(0,255)+.5).astype(np.uint8))
