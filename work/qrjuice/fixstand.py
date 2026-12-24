import cv2,numpy as np
st=cv2.imread('/home/claude/nib-posts/work/qrshop/NIB_QR_Scan.png')
ins=st[266:1300,138:882].copy()
# the sticker art misspells the bank name in Amharic: swap in the official logo lockup
x0,x1,y0,y1=120,640,782,894
t=np.linspace(0,1,y1-y0)[:,None,None]
fix=ins.copy()
fix[y0:y1,x0:x1]=(ins[y0-3,x0:x1][None].astype(np.float32)*(1-t)+ins[y1+2,x0:x1][None].astype(np.float32)*t).astype(np.uint8)
lg=cv2.imread('/home/claude/nib-posts/source/logo3.png',-1);lw=495;lg=cv2.resize(lg,(lw,int(lw*lg.shape[0]/lg.shape[1])),interpolation=cv2.INTER_AREA)
lh=lg.shape[0];ly=(y0+y1-lh)//2;lx=(x0+x1-lw)//2;al=lg[...,3:4]/255.
fix[ly:ly+lh,lx:lx+lw]=(fix[ly:ly+lh,lx:lx+lw]*(1-al)+lg[...,:3]*al).astype(np.uint8)
cv2.imwrite('/home/claude/nib-posts/work/qrjuice/insert.png',fix)
st[266:1300,138:882]=fix
cv2.imwrite('/home/claude/up/nib_qr_stand.jpg',st,[1,93])
