# coffee-call v10: split-style trail, settled, passing BEHIND the jebena | short wide cups, hand wrapped round the cup, flowing ribbon trail from the tablet's corner
import cv2,numpy as np
N=1254; F=np.float32
b=cv2.imread('source/photo_remit_coffee_call_v8_clean.png')
def place(fn,x,y,s):
    M=F([[s/418,0,x],[0,s/418,y]]); g=cv2.imread(fn)
    return cv2.warpAffine(g,M,(N,N),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),cv2.warpAffine(np.full((418,418),1,np.uint8),M,(N,N))
def match(W,ok,changed):   # low-frequency colour match to the approved scene, ignoring the changed area
    w=(ok.astype(F))*(1-changed); d=(b.astype(F)-W)*w[...,None]
    num=cv2.GaussianBlur(d,(0,0),22); den=cv2.GaussianBlur(w,(0,0),22)[...,None]+1e-3
    return np.clip(W+num/den,0,255).astype(np.uint8)
def rect(x0,y0,x1,y1,s):
    m=np.zeros((N,N),np.uint8); m[y0:y1,x0:x1]=255; return cv2.GaussianBlur(m,(0,0),s).astype(F)/255
def comp(a,c,m): m=m[...,None]; return (c*m+a*(1-m)).astype(np.uint8)
H,hk=place('source/coffee_hand_patch.png',430,430,370); T,tk=place('source/coffee_tray_patch.png',740,810,400)
H=match(H,hk,(rect(470,475,690,800,.1)>.5).astype(F)); T=match(T,tk,(rect(765,945,1088,1096,.1)>.5).astype(F))
out=comp(b,T,rect(766,948,1084,1092,3))
gy,gx=np.mgrid[0:N,0:N].astype(F)
src_y=np.interp(gy.ravel(),[0,968,996.5,1078,1254],[0,968,1004,1078,1254]).reshape(N,N).astype(F)
fx=np.clip((gx-776)/14,0,1)*np.clip((1094-gx)/14,0,1)
out=cv2.remap(out,gx,(gy+(src_y-gy)*fx).astype(F),cv2.INTER_CUBIC)
# hand: patch background and hand above the wrist
sm=lambda v,a,c:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(c-a),0,1))
yy,xx=np.mgrid[0:N,0:N].astype(F)
# bend the wrist so it meets her existing forearm
s=sm(yy,600,650); L=529.; R=585.; tL=L-26*s; tR=R-18*s
mx=np.where(xx<tL,xx-(tL-L),np.where(xx>tR,xx-(tR-R),L+(xx-tL)*(R-L)/(tR-tL))).astype(F)
Hw=cv2.remap(H,mx,yy,cv2.INTER_CUBIC)
arm=np.zeros((N,N),np.uint8)
cv2.fillPoly(arm,[np.int32([(516,592),(521,602),(526,611),(529,620),(529,640),(528,672),(586,672),(585,650),(585,636),(588,626),(594,617),(606,611),(614,606),(616,592)])],255)
arm=cv2.remap(cv2.GaussianBlur(arm,(0,0),1.0),mx,yy,cv2.INTER_LINEAR).astype(F)/255
up=rect(478,478,684,1000,5)*(1-sm(yy,604,620))
left=rect(478,560,535,1000,4)*(1-sm(yy,636,648))
out=comp(out,H,np.maximum(up,left))
out=comp(out,Hw,arm*sm(yy,592,600)*(1-sm(yy,638,656)))
cv2.imwrite('source/photo_remit_coffee_call_v9_clean.png',out)
base2=out
# lit transaction screen on her phone (same as v8)
src8=open('overlay_coffee_v8.py').read(); exec(src8[src8.index('ui=cv2.imread'):src8.index('P=np.float32')])
P=np.float32([(398,656),(462,800),(800,785),(706,1036)])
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
for t,width,tilt in ((0.20,80,0),(0.61,80,0),(0.82,70,0)):
    c=pt(t)[0]; d=pt(t+0.01)[0]-pt(t-0.01)[0]; ang=np.degrees(np.arctan2(d[1],d[0]))*0.75+tilt
    s=width/W; a=np.radians(ang); R=np.float32([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])*s
    big=4; M=np.hstack([R*big,(c*big-R*big@np.float32((W/2,H/2)))[:,None]])
    wi=cv2.resize(cv2.warpAffine(note,M,(1254*big,1254*big),flags=cv2.INTER_LINEAR),(1254,1254),interpolation=cv2.INTER_AREA)
    mk=cv2.resize(cv2.warpAffine(np.full((H,W),255,np.uint8),M,(1254*big,1254*big)),(1254,1254),interpolation=cv2.INTER_AREA)
    glow=cv2.GaussianBlur(mk,(0,0),7).astype(np.float32)[...,None]/255
    out=screen(out,((cv2.resize(mk,(1254*K,1254*K)),18,(40,160,255),0.55),))
    al=mk.astype(np.float32)[...,None]/255
    out=(wi*al+out*(1-al)).astype(np.uint8)

# jebena goes back in front of the trail
g=cv2.cvtColor(base2,cv2.COLOR_BGR2GRAY); box=np.zeros((1254,1254),np.uint8); box[785:1100,438:606]=1; box[855:1100,600:700]=1
dark=((g<112)&(box>0)).astype(np.uint8); dark=cv2.morphologyEx(dark,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
nl,lab,st,_=cv2.connectedComponentsWithStats(dark); jb=(lab==1+st[1:,4].argmax()).astype(np.uint8)
cnt,hi=cv2.findContours(jb,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
for c_,h_ in zip(cnt,hi[0]):
    if h_[3]>=0 and cv2.contourArea(c_)<900: cv2.drawContours(jb,[c_],-1,1,-1)
cv2.fillPoly(jb,[np.int32([(574,718),(579,718),(603,790),(603,800),(548,800),(548,790)])],1)
cv2.imwrite('/tmp/jb.png',jb*255)
jm=cv2.GaussianBlur(jb*255,(0,0),.8).astype(np.float32)[...,None]/255
out=(base2*jm+out*(1-jm)).astype(np.uint8)
cv2.imwrite('source/photo_remit_coffee_call_v10.png',out)
