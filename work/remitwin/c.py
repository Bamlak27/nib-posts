import cv2,numpy as np
v1=cv2.imread('v1.png');v2=cv2.imread('v2.png');m=cv2.imread('m.png',0)//255
h,w=m.shape
P=lambda pts,val:cv2.fillPoly(m,[np.array([[x/3+460,y/3+580] for x,y in pts]).round().astype(np.int32)],val)
P([(435,366),(455,358),(470,380),(494,440),(503,488),(535,528),(574,566),(560,640),(500,680),(420,540),(400,440)],1)
m[616:,:465]=0; m[587:640,60:100]=0; m[587:606,544:600]=0
m[1130:,:]=0; m[1106:,600:711]=0; m[1106:,1161:]=0; m[540:574,698:1132]=0
a=cv2.GaussianBlur(m.astype(np.float32),(0,0),.8); a=np.clip((a-.35)/.5,0,1)[...,None]
# lit-wall colour fields
def field(img,mask):
    yy,xx=np.nonzero(mask);x=xx/1254-.5;y=yy/1254-.5
    A=np.c_[np.ones_like(x),x,y,x*y,x*x,y*y]
    sel=np.random.RandomState(0).choice(len(x),40000);c=[np.linalg.lstsq(A[sel],img[yy,xx][sel,i].astype(float),rcond=None)[0] for i in range(3)]
    Y,X=np.mgrid[0:h,0:w]/1254-.5;B=np.stack([np.ones_like(X),X,Y,X*Y,X*X,Y*Y],-1);return np.stack([B@q for q in c],-1)
hs=cv2.cvtColor(v1,40).astype(int)
lit=(cv2.erode(1-m,np.ones((9,9)))>0)&(hs[...,2]>228)&(hs[...,1]<78)
F1=field(v1,lit); T=np.array([222,240,254.]) # BGR lit cream
print(F1[1000,200],F1[60,1000],lit.mean(), v2[1000,200],v2[60,1000])
gain=T/F1
W=v1*gain
# tame plaster grain a little so the wall stays clean
obj=v1.astype(np.float32); full=np.clip(W,0,255).astype(np.float32)
A=1654/1254
s=.9; ox,oy=(1254*(1-s))/2+ -2, 74
M=np.float32([[s*A,0,ox*A],[0,s*A,oy*A]])
N=1654
fw=cv2.warpAffine(full,M,(N,N),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT_101)
fo=cv2.warpAffine(obj,M,(N,N),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT_101)
al=cv2.warpAffine(a,M,(N,N),flags=cv2.INTER_LINEAR)
if al.ndim==2: al=al[...,None]
# frame of real photo pixels, feathered; outside = clean plaster + soft shadow extension
fr=np.zeros((h,w),np.float32);fr[2:-2,2:-2]=1
fr=cv2.warpAffine(fr,M,(N,N))
print('frame px',ox*A,oy*A,(ox+1254*s)*A,(oy+1254*s)*A)
# clean plaster tile from lower-left of the recoloured wall
tile=full[900:1240,40:480];tile=tile-cv2.GaussianBlur(tile,(0,0),40)+T
tile=cv2.resize(tile,None,fx=s*A,fy=s*A,interpolation=cv2.INTER_CUBIC)
row=np.hstack([tile,tile[:,::-1]]*2);clean=np.vstack([row,row[::-1]]*3)[:N,:N]
inn=cv2.erode(fr,np.ones((3,3)));d=cv2.distanceTransform((fr>.5).astype(np.uint8),cv2.DIST_L2,5)
t=np.clip(d/26,0,1);t=t*t*(3-2*t);t=np.maximum(t[...,None],al)
wall=clean.copy()
# left shadow continues and fades out past the photo edge
x0=int(ox*A)+4
edge=cv2.GaussianBlur(fw[:, x0+2:x0+10].mean(1,keepdims=True),(1,0),0) if False else fw[:,x0+2:x0+10].mean(1,keepdims=True)
ratio=np.clip(edge/T,0,1); ratio=cv2.GaussianBlur(ratio.reshape(N,1,3),(1,25),0)
for x in range(0,x0+30):
    k=np.clip((x-(x0-46))/46,0,1);k=k*k*(3-2*k)
    wall[:,x]=clean[:,x]*(1-k*(1-ratio[:,0]))
out=wall*(1-t)+fw*t
out=out*(1-al)+fo*al
out=np.clip(out,0,255).astype(np.uint8)
cv2.imwrite('scene.png',out);cv2.imwrite('scene.jpg',cv2.resize(out,(1254,1254),interpolation=3))
