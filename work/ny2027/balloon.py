import numpy as np, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as ndi
S=2  # supersample
F='/home/claude/nib-posts/source/Poppins-700.ttf'
def digit_mask(ch,size):
    f=ImageFont.truetype(F,size*S); bb=f.getbbox(ch)
    w,h=bb[2]-bb[0]+80*S,bb[3]-bb[1]+80*S
    im=Image.new('L',(w,h),0); ImageDraw.Draw(im).text((40*S-bb[0],40*S-bb[1]),ch,font=f,fill=255)
    m=np.array(im)>127
    # fatten + round corners (balloon)
    d=ndi.distance_transform_edt(~m); m=d<14*S
    m=ndi.gaussian_filter(m.astype(float),9*S)>0.5
    return m
def star_mask(R):
    n=int(R*2.6)*S; im=Image.new('L',(n,n),0); c=n/2; pts=[]
    for i in range(10):
        r=R*S if i%2==0 else R*S*0.48; a=np.pi/2+i*np.pi/5
        pts.append((c+r*np.cos(a),c-r*np.sin(a)))
    ImageDraw.Draw(im).polygon(pts,fill=255); m=np.array(im)>127
    return ndi.gaussian_filter(m.astype(float),5*S)>0.5
def shade(m):
    d=ndi.distance_transform_edt(m); dm=d.max()
    t=np.clip(d/(dm*0.9),0,1); h=np.sqrt(1-(1-t)**2)*dm*0.55
    h=ndi.gaussian_filter(h,11*S)*m+ndi.gaussian_filter(h,2*S)*0
    gy,gx=np.gradient(h); n=np.dstack([-gx,-gy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
    L=np.array([-0.45,-0.6,0.66]); L/=np.linalg.norm(L)
    diff=np.clip((n*L).sum(2),0,1)
    V=np.array([0,0,1.]); Hh=L+V; Hh/=np.linalg.norm(Hh)
    spec=np.clip((n*Hh).sum(2),0,1)**60
    L2=np.array([0.55,0.35,0.76]);L2/=np.linalg.norm(L2); H2=(L2+V);H2/=np.linalg.norm(H2)
    spec2=np.clip((n*H2).sum(2),0,1)**35*0.45
    # foil env: banded reflections along normal-x
    env=0.5+0.5*np.sin(n[...,0]*5.5+n[...,1]*3.0)
    v=np.clip(0.22+0.62*diff+0.18*env,0,1.2)
    # gold ramp
    stops=[(0.0,(120,62,12)),(0.35,(196,120,18)),(0.6,(253,185,19)),(0.82,(255,214,96)),(1.0,(255,240,190))]
    xs=np.array([s[0] for s in stops]); cols=np.array([s[1] for s in stops],float)
    vv=np.clip(v,0,1); rgb=np.dstack([np.interp(vv,xs,cols[:,k]) for k in range(3)])
    rgb=rgb+(spec+spec2)[...,None]*np.array([255,250,230])
    # seam: crimped edge line
    seam=np.exp(-((d-6*S)/(1.6*S))**2)*0.35
    rgb=rgb*(1-seam[...,None]*0.9)+seam[...,None]*np.array([120,64,14])*0.9
    rgb=np.clip(rgb,0,255)
    a=np.clip(ndi.gaussian_filter(m.astype(float),0.8*S),0,1)*255
    return Image.fromarray(np.dstack([rgb,a]).astype(np.uint8),'RGBA')
W,H=1800,1150
canvas=Image.new('RGBA',(W*S,H*S),(0,0,0,0))
strings=Image.new('RGBA',(W*S,H*S),(0,0,0,0)); sd=ImageDraw.Draw(strings)
digits=[('2',-9,(70,90)),('0',5,(470,60)),('2',-4,(860,95)),('7',8,(1250,70))]
for ch,ang,(x,y) in digits:
    m=digit_mask(ch,560); im=shade(m).rotate(ang,resample=Image.BICUBIC,expand=True)
    canvas.alpha_composite(im,(x*S,y*S))
    # string from bottom centre
    A=np.array(im)[...,3]>200; ys,xs=np.nonzero(A); yb=ys.max(); xb=int(np.median(xs[ys>=yb-6*S]))
    bx=x*S+xb; by=y*S+yb-4*S
    pts=[]; 
    for k in range(60):
        t=k/59; pts.append((bx+np.sin(t*7.5)*16*S*(1-t*0.4)+np.sin(t*2.2)*22*S, by+t*215*S))
    sd.line(pts,fill=(129,72,29,255),width=4*S,joint='curve')
stars=[(1560,60,62,14),(10,600,48,-12),(1590,690,42,20)]
for x,y,R,ang in stars:
    im=shade(star_mask(R)).rotate(ang,resample=Image.BICUBIC,expand=True); canvas.alpha_composite(im,(x*S,y*S))
out=Image.alpha_composite(strings,canvas)
bb=out.getbbox(); out=out.crop(bb).resize(((bb[2]-bb[0])//S,(bb[3]-bb[1])//S),Image.LANCZOS)
out.save(sys.argv[1]); print(out.size)
