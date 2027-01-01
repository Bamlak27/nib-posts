import sys,glob
from PIL import Image
D='/tmp/claude-tool-results/d070bae9-e976-529a-993b-e396cc111281/'
out=Image.new('RGB',(1254,1254))
pos=[(0,0),(627,0),(0,418),(627,418),(0,836),(627,836)]
for n,p in zip(sys.argv[2:],pos):
  f=glob.glob(D+'*'+n+'.png')[0];im=Image.open(f).convert('RGB');assert im.size==(627,418),im.size
  out.paste(im,p)
out.save(sys.argv[1])
