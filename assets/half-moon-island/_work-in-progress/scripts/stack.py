import sys
from PIL import Image
out=sys.argv[1]; ims=[Image.open(f) for f in sys.argv[2:]]
s=Image.new('RGB',(max(i.width for i in ims),sum(i.height for i in ims)),(30,30,30)); y=0
for i in ims: s.paste(i,(0,y)); y+=i.height
s.save(out,quality=82); print(out,s.size)
