import sys,glob
from PIL import Image
D='/tmp/claude-tool-results/bce69f59-8b1f-5695-a8d1-167030048eb2/'
ids=sys.argv[2:]
s=Image.new('RGB',(1254,1254))
for n,i in enumerate(ids):
    t=Image.open(glob.glob(D+'*'+i+'*.png')[0]).convert('RGB');assert t.size==(627,418),t.size
    s.paste(t,((n%2)*627,(n//2)*418))
s.save(sys.argv[1])
