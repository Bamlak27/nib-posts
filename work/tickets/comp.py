# real NIBtera Tickets UI onto the flat green screen, at final 1654 px
import cv2,numpy as np,sys
src,out=sys.argv[1:3]
im=cv2.imread(src).astype(np.float32); S=1654/1254
b,g,r=cv2.split(im)
ex=g-np.maximum(r,b)
key=(ex>60).astype(np.uint8)
n,l,st,_=cv2.connectedComponentsWithStats(key); k=1+st[1:,4].argmax(); key=(l==k).astype(np.uint8)
x,y,w,h=st[k][:4]; print('screen',x,y,w,h)
# corner check: tilt
for yy in (y+60,y+h//2,y+h-60):
    c=np.where(key[yy])[0]; print(yy,c.min(),c.max())
for xx in (x+30,x+w//2,x+w-30):
    c=np.where(key[:,xx])[0]; print(xx,c.min(),c.max())
cnt=max(cv2.findContours(key,0,2)[0],key=cv2.contourArea)[:,0].astype(np.float32)
# robust side lines -> quad
def fit(pts,vert):
    a=np.polyfit(pts[:,1],pts[:,0],1) if vert else np.polyfit(pts[:,0],pts[:,1],1); return a
L=fit(np.array([[np.where(key[j])[0].min(),j] for j in range(y+50,y+h-50)]),1)
R=fit(np.array([[np.where(key[j])[0].max()+1,j] for j in range(y+50,y+h-50)]),1)
T=fit(np.array([[i,np.where(key[:,i])[0].min()] for i in range(x+45,x+w-45)]),0)
B=fit(np.array([[i,np.where(key[:,i])[0].max()+1] for i in range(x+45,x+w-45)]),0)
def ix(v,hh):
    # x=v0*y+v1 ; y=h0*x+h1
    yy=(hh[0]*v[1]+hh[1])/(1-hh[0]*v[0]); return [v[0]*yy+v[1],yy]
q=np.float32([ix(L,T),ix(R,T),ix(R,B),ix(L,B)]); print(q)
big=cv2.resize(im,(1654,1654),interpolation=cv2.INTER_LANCZOS4)
bb,bg,br=cv2.split(big)
a=np.clip((bg-np.maximum(br,bb)-8)/150,0,1)               # soft matte from the green itself
near=cv2.resize(cv2.dilate(key,np.ones((9,9),np.uint8)),(1654,1654),interpolation=cv2.INTER_NEAREST)
a*=near
bg2=np.minimum(bg,np.maximum(br,bb)*1.0)                     # despill
big=cv2.merge([bb,np.where(near>0,bg2,bg),br])
ui=cv2.imread('ui_src.png').astype(np.float32)
K=3; H,W=ui.shape[:2]; e=1.2
qq=(q+np.float32([[-e,-e],[e,-e],[e,e],[-e,e]]))*S*K
M=cv2.getPerspectiveTransform(np.float32([[0,0],[W,0],[W,H],[0,H]]),qq)
x0,y0=(qq.min(0)//K-4).astype(int); x1,y1=(qq.max(0)//K+4).astype(int)
Tm=np.float64([[1,0,-x0*K],[0,1,-y0*K],[0,0,1]])
wp=cv2.warpPerspective(ui,Tm@M,((x1-x0)*K,(y1-y0)*K),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
wp=cv2.resize(wp,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)
A=a[y0:y1,x0:x1,None]
# base under the matte edge: dark bezel, no green
base=big[y0:y1,x0:x1]; bez=np.float32([14,18,24])
base=np.where(A>0,(base-0)*(1-A)+0*A,base)
big[y0:y1,x0:x1]=base+wp*A
cv2.imwrite(out,np.clip(big,0,255).astype(np.uint8))
