import sys,glob,os
from PIL import Image,ImageDraw
d,out,t0,cols=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]); fs=sorted(f for f in glob.glob(d+'/[0-9]*.*') if 'tmp' not in f)
if len(sys.argv)>5: fs=fs[::int(sys.argv[5])]
w=1920//cols; h=w*9//16; im=Image.new('RGB',(w*cols,h*((len(fs)+cols-1)//cols)))
for i,f in enumerate(fs):
    a=Image.open(f).convert('RGB').resize((w,h)); ImageDraw.Draw(a).text((8,6),f"{t0+(int(os.path.basename(f)[:4])-1)/24:.2f}s",fill=(255,120,60)); im.paste(a,((i%cols)*w,(i//cols)*h))
im.save(out,quality=88)
