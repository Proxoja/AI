import sys
from PIL import Image
ts=[float(a) for a in sys.argv[2:]]
c=Image.new('RGB',(270*len(ts),480))
for i,t in enumerate(ts): c.paste(Image.open('out/prev_%05.1f.png'%t).resize((270,480)),(i*270,0))
c.save(sys.argv[1])
