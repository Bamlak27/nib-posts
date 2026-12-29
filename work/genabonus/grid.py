import cv2,sys
raw=cv2.imread('star_raw.png')
def g(x0,y0,x1,y1,k,name):
    c=cv2.resize(raw[y0:y1,x0:x1],None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
    for x in range((x0//20+1)*20,x1,20):
        cv2.line(c,((x-x0)*k,0),((x-x0)*k,8),(255,255,255),1);cv2.putText(c,str(x),((x-x0)*k-12,20),0,.35,(255,255,255))
    for y in range((y0//20+1)*20,y1,20):
        cv2.line(c,(0,(y-y0)*k),(8,(y-y0)*k),(255,255,255),1);cv2.putText(c,str(y),(10,(y-y0)*k+4),0,.35,(255,255,255))
    cv2.imwrite(name,c)
g(280,360,460,540,5,'/tmp/g1.png');g(760,880,1010,1110,4,'/tmp/g2.png')
