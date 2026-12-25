import cv2,numpy as np
S=2
im=cv2.imread('xmas_tree_raw.png')
big=cv2.resize(im,None,fx=S,fy=S,interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
f=im.astype(np.float32);b,g,r=f[...,0],f[...,1],f[...,2]
mg=np.minimum(r,b)-g
hard=(mg>45).astype(np.uint8)
hard=cv2.dilate(hard,np.ones((3,3),np.uint8))
A=cv2.resize(hard.astype(np.float32),None,fx=S,fy=S,interpolation=cv2.INTER_LINEAR)
A=cv2.GaussianBlur(A,(0,0),0.8)
lum=cv2.cvtColor(big.astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)
A=A*np.clip((lum-28)/25,0,1)
m=((r>170)&(b>170)&(g<110)).astype(np.uint8)
n,lab,st,cen=cv2.connectedComponentsWithStats(m)
L=[s for s in st[1:] if s[4]>800]; L.sort(key=lambda s:(s[1]//40,s[0]))
uis={'home':cv2.imread('xm_ui_home.png'),'mini':cv2.imread('xm_ui_mini.png')}
order=['home']*15
W,H=92,154
M=np.array([252,1,226],np.float32)  # BGR magenta
ui_layer=np.zeros_like(big); cover=np.zeros(big.shape[:2],np.float32)
for s,key in zip(L,order):
    x,y,w,h,_=s; cx=x+w/2
    Wp=w+2; Hp=Wp*H/W
    X0=int(round((cx-Wp/2)*S)); Y0=int(round((y-1)*S)); w2,h2=int(Wp*S),int(Hp*S)
    src=uis[key.rstrip('2')]
    ch=int(1170/(W/H))
    crop=src[0:ch] if not key.endswith('2') else src[2532-ch-0:2532]
    u=cv2.resize(crop,(w2,h2),interpolation=cv2.INTER_AREA)
    u=cv2.convertScaleAbs(u,alpha=1.04,beta=4)
    ys,xs=Y0,X0
    ui_layer[ys:ys+h2,xs:xs+w2]=u
    cover[ys:ys+h2,xs:xs+w2]=1
A=A*cover
A3=A[...,None]
F=(big-A3*M)/np.clip(1-A3,0.08,1)
F=np.clip(F,0,255)
out=ui_layer*A3+F*(1-A3)
# remove leftover magenta tint anywhere: pixels where min(r,b)-g still high outside cover
out=np.clip(out,0,255)
o=out; R,G,B=o[...,2],o[...,1],o[...,0]
spill=np.minimum(R,B)-G
sel=spill>12
B2=np.where(sel,np.minimum(B,G*0.85),B); G2=np.where(sel,np.maximum(G,(R+G)/2*0.8),G)
o[...,0]=B2;o[...,1]=G2
out=np.clip(o,0,255).astype(np.uint8)
# tone-on-tone honeycomb behind the tree
Hh,Ww=out.shape[:2]; R=46*S
lines=np.zeros((Hh,Ww),np.uint8)
dx=1.5*R; dy=np.sqrt(3)*R
for i in range(-1,int(Ww/dx)+2):
    for j in range(-1,int(Hh/dy)+2):
        cx=i*dx; cy=j*dy+(dy/2 if i%2 else 0)
        pts=np.array([[cx+R*np.cos(np.pi/3*k),cy+R*np.sin(np.pi/3*k)] for k in range(6)],np.int32)
        cv2.polylines(lines,[pts],True,255,3,cv2.LINE_AA)
lines=lines.astype(np.float32)/255
tm=np.zeros(im.shape[:2],np.uint8)
for s_ in L:
    x,y,w,h,_=s_; cx=x+w/2; Wp=w+2; Hp=Wp*H/W
    cv2.rectangle(tm,(int(cx-Wp/2-34),int(y-34)),(int(cx+Wp/2+34),int(y+Hp+16)),255,-1)
cv2.rectangle(tm,(560,270),(700,400),255,-1)   # star
cv2.rectangle(tm,(235,1015),(420,1125),255,-1)  # left gifts
cv2.rectangle(tm,(850,1015),(1020,1125),255,-1) # right gifts
tm=cv2.resize(tm,(Ww,Hh)).astype(np.float32)/255
tm=cv2.GaussianBlur(tm,(0,0),14*S)
tm=np.clip(tm*1.6,0,1)
yy=np.arange(Hh)[:,None]/S
fade=np.clip((1135-yy)/80,0,1)*np.clip((yy-60)/200,0,1)   # fade on the floor and at the very top
k=(lines*(1-tm)*fade)[...,None]
o=out.astype(np.float32)
o=o*(1+0.14*k)+np.array([6,14,26],np.float32)*0.2*k
out=np.clip(o,0,255).astype(np.uint8)
cv2.imwrite('xmas_tree_comp.png',out)
print(out.shape)
