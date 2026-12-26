# coffee-call v8: back to the first draft. Man, tablet and faces are the original pixels;
# only the table objects and held cup come from the new scene. Trail: tablet -> grandma's phone.
import cv2,numpy as np
o=cv2.imread('source/photo_remit_coffee_call.png'); n=cv2.imread('source/photo_remit_coffee_call_v8_scene.png')
d=cv2.GaussianBlur(cv2.absdiff(o,n).max(2),(0,0),3)
m=np.zeros(d.shape,np.uint8); m[(d>14)]=255
allow=np.zeros_like(m); allow[485:600,545:662]=255
cv2.fillPoly(allow,[np.int32([(440,700),(700,700),(790,840),(790,935),(1210,900),(1254,1010),(1254,1254),(300,1254),(318,1030),(395,1005),(395,850),(440,850)])],255)
m&=allow
m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8)); m=cv2.dilate(m,np.ones((13,13),np.uint8))
a=cv2.GaussianBlur(m,(0,0),3).astype(np.float32)[...,None]/255
base2=(n*a+o*(1-a)).astype(np.uint8)
# lit transaction screen on her phone
ui=cv2.imread('source/remit_received_ui.png'); h,w=ui.shape[:2]; k=4
q=np.float32([(650.3,1025.2),(721.4,1024.8),(757,1065.4),(680.2,1067.2)])
H=cv2.getPerspectiveTransform(np.float32([(0,0),(w,0),(w,h),(0,h)]),q*k)
mk=np.zeros((h,w),np.uint8); r=56
cv2.rectangle(mk,(r,0),(w-r,h),255,-1); cv2.rectangle(mk,(0,r),(w,h-r),255,-1)
for cx,cy in ((r,r),(w-r,r),(r,h-r),(w-r,h-r)): cv2.circle(mk,(cx,cy),r,255,-1)
dn=lambda x:cv2.resize(cv2.warpPerspective(x,H,(1254*k,1254*k),flags=cv2.INTER_AREA),(1254,1254),interpolation=cv2.INTER_AREA)
al=dn(mk).astype(np.float32)[...,None]/255
base2=(dn(ui).astype(np.float32)*al+base2*(1-al)).clip(0,255).astype(np.uint8)
body0=np.zeros((1254,1254),np.uint8); cv2.fillPoly(body0,[np.int32([(645,1027),(652,1022),(720,1022),(762,1065),(761,1077),(752,1080),(682,1081),(674,1075)])],255); body0=cv2.GaussianBlur(body0,(0,0),1).astype(np.float32)[...,None]/255
gl=cv2.GaussianBlur((al[...,0]*255).astype(np.uint8),(0,0),16).astype(np.float32)[...,None]/255*(1-body0)*0.9
base2=(255-(255-base2.astype(np.float32))*(1-gl*np.float32((90,190,255))/255)).astype(np.uint8)
P=np.float32([(362,790),(470,560),(800,600),(706,1036)])
def pt(t):
    t=np.atleast_1d(t)[:,None]
    return (1-t)**3*P[0]+3*(1-t)**2*t*P[1]+3*(1-t)*t**2*P[2]+t**3*P[3]
K=3; core=np.zeros((1254*K,1254*K),np.uint8); halo=core.copy(); body=core.copy()
ts=np.linspace(0,1,500); pts=pt(ts)
nor=np.gradient(pts,axis=0); nor/=np.linalg.norm(nor,axis=1)[:,None]; nor=np.stack([-nor[:,1],nor[:,0]],1)
def band(mask,off,w,val):
    for i in range(len(ts)-1):
        a,b=(tuple(((pts[j]+nor[j]*off[j])*K).astype(int).tolist()) for j in (i,i+1))
        cv2.line(mask,a,b,int(val[i]),max(1,int(w[i]*K)),cv2.LINE_AA)
taper=(1-ts)**1.15                      # thick at the son's phone, trailing off at mum's
ease=np.clip(ts/0.16,0,1)**0.8               # grows out of the phone instead of a blunt end
tip=np.clip((1-ts)/0.012,0,1)
wid=(3.5+32*taper**1.2)*(0.22+0.78*ease)
zero=np.zeros_like(ts)
band(body,zero,wid,(95+120*taper)*(0.4+0.6*tip))
band(halo,zero,wid*1.6,(120+135*taper)*tip)
band(core,zero,2.4+9*taper**1.3,(215+40*taper)*(0.5+0.5*tip))
# flowing strands that fan out on his side and merge before reaching her
for amp,ph,freq,th in ((12,0.0,1.1,2.8),(-11,0.5,1.1,2.0)):
    off=amp*np.sin(np.pi*freq*ts+ph)*taper*ease
    band(core,off,0.6+th*taper,(110+120*taper)*tip)
rng=np.random.default_rng(5)
for t in rng.random(55)**1.7:
    q=pt(t)[0]+rng.normal(0,3+9*(1-t),2)
    cv2.circle(core,(int(q[0]*K),int(q[1]*K)),int(rng.integers(2,4)),int(rng.integers(90,225)),-1,cv2.LINE_AA)
def screen(img,layers):
    lay=np.zeros((1254,1254,3),np.float32)
    for mk,sig,col,k in layers:
        g=cv2.resize(cv2.GaussianBlur(mk,(0,0),sig),(1254,1254),interpolation=cv2.INTER_AREA)
        lay+=g.astype(np.float32)[...,None]/255*np.float32(col)*k
    return (255-(255-img.astype(np.float32))*(255-np.clip(lay,0,255))/255).astype(np.uint8)
# soft warm underlay so the gold reads against the pale sky
sh=cv2.resize(cv2.GaussianBlur(halo,(0,0),16),(1254,1254),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255*0.45
out=(base2*(1-sh)+np.float32((20,130,225))*sh).astype(np.uint8)
bd=cv2.resize(cv2.GaussianBlur(body,(0,0),6),(1254,1254),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255*0.85
out=(out*(1-bd)+np.float32((40,180,255))*bd).astype(np.uint8)
out=screen(out,((halo,16,(30,150,255),0.8),(core,4,(50,185,255),1.0),(core,1.2,(190,240,255),1.0)))
# dollar notes (the same note art as the coffee design), tilted along the path
src=cv2.imread('source/photo_remit_coffee_call_v3.png')
quad=np.float32([(386,572),(458,531),(485,558),(410,608)])
W,H=300,136
note=cv2.warpPerspective(src,cv2.getPerspectiveTransform(quad,np.float32([(0,0),(W,0),(W,H),(0,H)])),(W,H),flags=cv2.INTER_CUBIC)
for t,width,tilt in ((0.27,88,0),(0.50,84,0),(0.73,78,0)):
    c=pt(t)[0]; d=pt(t+0.01)[0]-pt(t-0.01)[0]; ang=np.degrees(np.arctan2(d[1],d[0]))*0.75+tilt
    s=width/W; a=np.radians(ang); R=np.float32([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])*s
    big=4; M=np.hstack([R*big,(c*big-R*big@np.float32((W/2,H/2)))[:,None]])
    wi=cv2.resize(cv2.warpAffine(note,M,(1254*big,1254*big),flags=cv2.INTER_LINEAR),(1254,1254),interpolation=cv2.INTER_AREA)
    mk=cv2.resize(cv2.warpAffine(np.full((H,W),255,np.uint8),M,(1254*big,1254*big)),(1254,1254),interpolation=cv2.INTER_AREA)
    glow=cv2.GaussianBlur(mk,(0,0),7).astype(np.float32)[...,None]/255
    out=screen(out,((cv2.resize(mk,(1254*K,1254*K)),18,(40,160,255),0.55),))
    al=mk.astype(np.float32)[...,None]/255
    out=(wi*al+out*(1-al)).astype(np.uint8)
cv2.imwrite('source/photo_remit_coffee_call_v8.png',out)
