"""Render selected time ranges of the five-day replay, using the project's own assets."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from functools import lru_cache
import subprocess as sp,os
fonts=Path(os.getenv('FONT_DIR','/System/Library/Fonts/Supplemental'))
@lru_cache(None)
def font(n):return ImageFont.truetype(str(fonts/'Arial Bold.ttf'),n)
base=Image.open('model/site0.png').convert('RGB').resize((1240,756),Image.Resampling.LANCZOS)
cars=[Image.open(f'model/car{i}.png').convert('RGBA').resize((54,30),Image.Resampling.LANCZOS) for i in range(6)]
video=sp.Popen('ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 1240x756 -r 24 -i - -c:v libx264 -threads 3 -crf 18 -preset veryfast -pix_fmt yuv420p -movflags +faststart replay.mp4'.split(),stdin=sp.PIPE)
raw=sp.Popen('java -Dfile.encoding=UTF-8 -cp build Replay'.split(),stdout=sp.PIPE,encoding='utf8')
for line in raw.stdout:
 a=line.strip().split('|');t=float(a[0]);im=base.copy();d=ImageDraw.Draw(im)
 def label(x,y,msg,n=16,c='#183648',align='lm'):d.text((x,y),msg,font=font(n),fill=c,anchor=align)
 title='Движение к постам' if t<230 else 'Перерыв мастера' if t<530 else 'Отказ при въезде' if t<590 else 'Переход между сменами'
 label(231,34,title,20,'white');label(633,34,'День %d    %06.2f / 600 мин'%(1+t//600,t%600),19,'#63eaba');label(970,34,'Повтор   ×2     •     seed 1',17,'white')
 for y,k in [(128,1),(338,6),(522,10)]:
  for i,s in enumerate(a[k:{1:6,6:10,10:16}[k]]):label(1210,y+32*i,s,16,'#a4341c' if i in (2,3) and k==1 else '#14565b','rm')
 for i,s in enumerate(a[16:19]):label(25,677+i*30,s,16)
 for item in a[19:]:
  k,x,y,angle,state=item.split(',');x=int(x);y=int(y)
  v=cars[int(k)%6].rotate(-int(angle),resample=Image.Resampling.BICUBIC,expand=True)
  im.paste(v,(x-v.width//2,y-v.height//2),v)
  d.text((x,y),k,font=font(13),anchor='mm',fill='white',stroke_width=2,stroke_fill='#132d3b')
 video.stdin.write(im.tobytes())
video.stdin.close()
assert video.wait()==raw.wait()==0
