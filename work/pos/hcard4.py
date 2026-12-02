import cv2,numpy as np,sys,json
src=np.float32([[7,93],[508,7],[499,452],[12,389]])
dst=np.float32(json.loads(sys.argv[1]))
H=cv2.getPerspectiveTransform(src,dst); np.save('work/pos/H_card.npy',H)
