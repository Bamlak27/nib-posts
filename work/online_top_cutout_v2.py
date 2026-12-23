import cv2,numpy as np
S='/home/claude/nib-posts/source/'
c=cv2.imread('cut.png',cv2.IMREAD_UNCHANGED);rgb=c[...,:3];a=c[...,3]
# leftover starburst sliver beside the leg: erase exactly the gap right of the trouser leg
z=[(568,60),(522,195),(482,258),(447,330),(412,430),(392,515),(364,615),(346,685),(338,722),(350,800),(354,850),(346,915),(318,975),(318,1079),(660,1079),(690,420),(652,338),(604,318),(572,270),(578,200),(600,80)]
poly=np.int32([[860+x/3,840+y/3] for x,y in z])
m=np.zeros(a.shape,np.uint8);cv2.fillPoly(m,[poly],255,cv2.LINE_AA)
a=(a*(1-m/255.0)).astype(np.uint8)
# trim the yellow fringe and pull edge colour from inside
a=cv2.erode(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)))
core=(cv2.erode((a>250).astype(np.uint8),np.ones((7,7),np.uint8))>0)
w=core.astype(np.float32)[...,None]
num=cv2.GaussianBlur(rgb.astype(np.float32)*w,(0,0),5);den=cv2.GaussianBlur(w,(0,0),5)[...,None]
inner=num/np.maximum(den,1e-4)
hsv=cv2.cvtColor(rgb,cv2.COLOR_BGR2HSV);h=hsv[...,0]
spill=(a>0)&(~core)&(h>=14)&(h<=32)&(hsv[...,1]>120)&(den[...,0]>.02)
rgb[spill]=(rgb[spill]*.25+inner[spill]*.75).astype(np.uint8)
a=cv2.GaussianBlur(a,(3,3),0)
cv2.imwrite(S+'online_woman_cut.png',np.dstack([rgb,a]))
