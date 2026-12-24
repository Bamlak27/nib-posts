from PIL import Image
fs=open('/tmp/t.txt').read().split()
im=Image.new('RGB',(1254,1254))
for i,f in enumerate(fs):
    t=Image.open(f).convert('RGB');print(t.size);im.paste(t,(i%2*627,i//2*418))
im.save('/home/claude/nib-posts/work/qrjuice/scene.png')
