# exact Nib Mastercard art -> see-through glass version (all printed details stay untouched and opaque)
import cv2,numpy as np
S='source/'
a=cv2.imread(S+'mc_card_tight.png',cv2.IMREAD_UNCHANGED); H,W=a.shape[:2]
rgb=a[...,:3].astype(np.float32); f=lambda x0,y0,x1,y1:(slice(int(y0*H/773),int(y1*H/773)),slice(int(x0*W/1157),int(x1*W/1157)))
alpha=np.zeros((H,W),np.float32); col=rgb.copy()
lum=rgb.mean(2)
# dark printed art: logo, contactless, PREPAID, VALID THRU
for b in [(30,38,600,182),(34,280,104,368),(960,308,1072,340),(306,572,430,596)]:
    s=f(*b); alpha[s]=np.clip((118-lum[s])/75,0,1); col[s]=np.array([6,10,14])
# white PSS plate, exact
s=f(894,57,1112,159); alpha[s]=1
# mastercard circles, exact colours by saturation
s=f(866,566,1118,736); hsv=cv2.cvtColor(a[...,:3],cv2.COLOR_BGR2HSV)
al=np.clip((hsv[...,1].astype(np.float32)-85)/60,0,1); al=cv2.GaussianBlur(al,(0,0),1); alpha[s]=al[s]
# chip: slightly glassy silver
m=np.zeros((H,W),np.uint8); x0,y0,x1,y1=[int(v*W/1157) for v in (126,262,280,387)]; R=int(26*W/1157)
cv2.rectangle(m,(x0+R,y0),(x1-R,y1),255,-1);cv2.rectangle(m,(x0,y0+R),(x1,y1-R),255,-1)
for x,y in((x0+R,y0+R),(x1-R,y0+R),(x0+R,y1-R),(x1-R,y1-R)): cv2.circle(m,(x,y),R,255,-1,cv2.LINE_AA)
cm=cv2.GaussianBlur(m,(0,0),1).astype(np.float32)/255; alpha=np.maximum(alpha,cm*.93)
cv2.imwrite(S+'mc_glass_print.png',np.dstack([col,alpha*255]).clip(0,255).astype(np.uint8))
# world map only (difference from the smooth card base), as a soft alpha
rows=np.r_[int(8*H/773):int(30*H/773),int(742*H/773):int(765*H/773)]   # rows with bare card base only
colmax=cv2.GaussianBlur(np.median(lum[rows],axis=0).astype(np.float32).reshape(1,-1),(0,0),12)
mp=np.clip((colmax-cv2.GaussianBlur(lum,(0,0),2.2)-7)/9,0,1)
bad=cv2.dilate((alpha>.02).astype(np.uint8),np.ones((25,25)))
sm=cv2.resize((mp*255).astype(np.uint8),(W//2,H//2)); sb=cv2.resize(bad,(W//2,H//2),interpolation=cv2.INTER_NEAREST)
fl=cv2.resize(cv2.inpaint(sm,sb,5,cv2.INPAINT_TELEA),(W,H)).astype(np.float32)/255; mp=np.where(bad>0,cv2.GaussianBlur(np.clip((fl-.4)/.2,0,1),(0,0),2),mp); e=int(20*W/1157); mp[:e]=0; mp[-e:]=0; mp[:,:e]=0; mp[:,-e:]=0
cv2.imwrite(S+'mc_glass_map.png',np.dstack([np.full((H,W,3),255,np.uint8),(mp*255).astype(np.uint8)]))
