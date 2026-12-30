# line icons of the home screen header / nav, keyed from their own background
import cv2,numpy as np
u=cv2.imread('ui_home.png').astype(np.float32)
U=6
def cut(n,x,y,w,h,fg,bg=None):
    c=cv2.resize(u[y:y+h,x:x+w],(w*U,h*U),interpolation=cv2.INTER_CUBIC)
    if bg is None: bg=np.median(np.concatenate([c[:U*2].reshape(-1,3),c[-U*2:].reshape(-1,3)]),0)
    fg=np.array(fg[::-1],np.float32);v=fg-bg
    a=((c-bg)@v)/(v@v);a=np.clip((a-.5)*3+.5,0,1)
    o=np.dstack([np.full_like(c,1)*fg,a*255]).clip(0,255).astype(np.uint8)
    cv2.imwrite(f'l_{n}.png',o);print(n,bg[::-1].round(),u[y+h//2,x][::-1])
br=(129,78,38);wh=(255,255,255)
cut('search',778,102,74,74,br);cut('lang',1040,104,74,68,br);cut('eye',284,318,68,60,br)
cut('bell',908,100,50,76,br)
cut('people',90,622,64,66,br);cut('acct',602,612,68,64,br)
cut('home',94,2268,56,54,br);cut('pay',310,2268,56,56,wh);cut('mini',756,2268,58,58,wh);cut('set',996,2266,62,62,wh)
cut('qr',538,2256,90,88,wh,np.array([38,78,129],np.float32))
for p in [(20,40),(400,600),(1000,300),(600,2300),(585,2200),(160,850),(600,1250),(960,560),(120,2050)]: print(p,u[p[1],p[0]][::-1])
