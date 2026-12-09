import cv2,numpy as np
sc=cv2.imread('scene.png')
H,W=sc.shape[:2]
main=[(1254,444),(1200,447),(1140,459),(1080,480),(1030,502),(985,527),(940,565),(910,610),(895,655),(891,700),(893,750),(903,795),(915,815),(950,827),(967,855),(957,882),(925,902),(880,915),(825,927),(770,937),(720,947),(670,960),(620,972),(580,982),(562,988)]
left=[(412,1034),(380,1058),(350,1082),(334,1094)]
band=np.zeros((H,W),np.uint8)
for pl,t in ((main,34),(left,30)):
    cv2.polylines(band,[np.array(pl,np.int32)],False,255,t,cv2.LINE_AA)
# glow detector inside band: brighter/more saturated than heavily blurred surroundings
f=sc.astype(np.float32)
lum=f.mean(2);bl=cv2.GaussianBlur(lum,(0,0),18)
sat=(f.max(2)-f.min(2))/np.maximum(f.max(2),1)
glow=((lum-bl)>10)|(sat>0.62)
m=(band>0)&glow
m=cv2.dilate(m.astype(np.uint8)*255,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
m=cv2.bitwise_and(m,band)
# keep the stand untouched (card is overlaid later anyway)
cv2.imwrite('whoosh_mask.png',m)
out=cv2.inpaint(sc,m,6,cv2.INPAINT_TELEA)
cv2.imwrite('scene_nowhoosh.png',out)
vis=sc.copy();vis[m>0]=(255,0,255);cv2.imwrite('whoosh_vis.png',vis)
