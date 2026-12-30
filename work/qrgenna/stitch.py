import cv2,numpy as np,glob,sys
f=lambda k:cv2.imread(glob.glob('/tmp/claude-tool-results/*/*'+k+'.png')[0])
t=[f(k) for k in sys.argv[2:8]]
sc=np.vstack([np.hstack(t[i:i+2]) for i in (0,2,4)]);print(sc.shape);cv2.imwrite(sys.argv[1],sc)
