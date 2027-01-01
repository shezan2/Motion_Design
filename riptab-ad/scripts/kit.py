# python3 scripts/kit.py frames_dir outdir : one image per second (4 frames), with and without the "you hear" line
import json,sys,os
from PIL import Image,ImageDraw,ImageFont
T=json.load(open('src/timeline.json'));S=dict(json.load(open('src/sounds.json')));fr,o=sys.argv[1:3]
words=[]
for p in T['vo']['phrases']:
    w=p['text'].split();d=(p['out']-p['in'])/p['tempo']
    words+=[(p['at']+d*i/len(w),x) for i,x in enumerate(w)]
ft=ImageFont.load_default(30);D=T['duration']
for mode in('sound','muted'):
    os.makedirs(f'{o}/{mode}',exist_ok=True)
    for s in range(int(D+.99)):
        im=Image.new('RGB',(4*366,640+(96 if mode=='sound' else 40)),'#111');g=ImageDraw.Draw(im)
        for j in range(4):
            i=min(int((s+j/4)*30),int(D*30)-1)
            if s+j/4<D:im.paste(Image.open(f'{fr}/{i:05d}.jpg').resize((360,640),Image.LANCZOS),(j*366,0))
        g.text((8,644),f'{s}.0s to {min(s+1,D)}s',fill='#888',font=ft)
        if mode=='sound':
            v=' '.join(x for a,x in words if s<=a<s+1);g.text((230,644),f'VOICE (dry, deadpan woman): "{v}"' if v else 'VOICE: (nothing)',fill='#fff',font=ft);g.text((230,684),'SOUND: '+S.get(s,''),fill='#bbb',font=ft)
        im.save(f'{o}/{mode}/{s:02d}.jpg',quality=86)
