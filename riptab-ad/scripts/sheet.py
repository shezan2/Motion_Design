# python3 scripts/sheet.py dir out.jpg cols width
import sys,glob
from PIL import Image,ImageDraw,ImageFont
d,o,c,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);fs=sorted(glob.glob(d+'/*.jpg'));h=w*16//9;r=-(-len(fs)//c)
S=Image.new('RGB',(c*(w+6),r*(h+34)),'#222');g=ImageDraw.Draw(S);ft=ImageFont.load_default(22)
for i,f in enumerate(fs):
    x,y=i%c*(w+6),i//c*(h+34);S.paste(Image.open(f).resize((w,h),Image.LANCZOS),(x,y+30));g.text((x+6,y+2),f.split('/')[-1][:-4]+'s',fill='#fff',font=ft)
S.save(o,quality=88)
