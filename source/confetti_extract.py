# cut the photographed gold confetti out of the plain sky of the London scene
import numpy as np, cv2
a=cv2.imread('photo_remit_london.png')
H,W=a.shape[:2]
bg=cv2.medianBlur(a,31)
diff=np.abs(a.astype(int)-bg.astype(int)).sum(2).astype(np.float32)
m=(diff>38).astype(np.uint8)
roi=np.zeros_like(m); roi[0:560,430:1254]=1; roi[180:560,715:1105]=0; roi[240:560,480:715]=0; roi[505:560,1060:]=0
m&=roi
m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
n,lab,st,_=cv2.connectedComponentsWithStats(m)
sp=[]
for i in range(1,n):
    x,y,w,h,area=st[i]
    if not(30<=area<=500 and w<34 and h<34): continue
    p=4
    x0,y0,x1,y1=max(x-p,0),max(y-p,0),min(x+w+p,W),min(y+h+p,H)
    comp=(lab[y0:y1,x0:x1]==i).astype(np.uint8)
    d=np.clip((diff[y0:y1,x0:x1]-14)/40,0,1)*cv2.dilate(comp,np.ones((3,3),np.uint8))
    al=d[...,None]
    fg=(a[y0:y1,x0:x1]-(1-al)*bg[y0:y1,x0:x1])/np.maximum(al,.25)
    col=np.clip(fg,0,255)[comp>0].mean(0)
    if not (col[2]>col[0]+30): continue   # gold only
    rgba=np.dstack([np.clip(fg,0,255),d*255]).astype(np.uint8)
    sp.append((area,rgba))
sp.sort(key=lambda t:-t[0])
print(len(sp))
S=120; sheet=np.full((S*4,S*10,3),(150,120,100),np.uint8)
import os; os.makedirs('confetti',exist_ok=True)
for k,(_,r) in enumerate(sp[:40]):
    cv2.imwrite(f'confetti/{k:02d}.png',r)
    big=cv2.resize(r,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC)[:S,:S]
    al=big[...,3:]/255; y,x=(k//10)*S,(k%10)*S; h,w=big.shape[:2]
    sheet[y:y+h,x:x+w]=(big[...,:3]*al+sheet[y:y+h,x:x+w]*(1-al)).astype(np.uint8)
cv2.imwrite('/home/claude/work/sheet.png',sheet)
