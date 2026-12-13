"""Draw the native AnyLogic presentation assets. Run from repository root."""
from PIL import Image,ImageDraw,ImageFont,ImageColor
from pathlib import Path
import math,random,os
root=Path('model')
S=3
fonts=Path(os.getenv('FONT_DIR','/System/Library/Fonts/Supplemental'))
def init(w,h,bg):
 global im,d
 im=Image.new('RGBA',(w*S,h*S),bg);d=ImageDraw.Draw(im)
def save(file,ratio=2):
 im.resize((im.width*ratio//S,im.height*ratio//S),Image.Resampling.LANCZOS).save(root/(file+'.png'))
def xy(*v):return tuple(round(a*S) for a in v)
def box(x,y,w,h,c,r=0):
 d.rounded_rectangle(xy(x,y,x+w,y+h),int(S*r),fill=c)
def dot(x,y,r,c):d.ellipse(xy(x-r,y-r,x+r,y+r),fill=c)
def line(x,y,a,b,c,w=1):d.line(xy(x,y,a,b),fill=c,width=int(w*S))
def text(x,y,t,k,c='white',bold=True,mid=False):
 font=ImageFont.truetype(str(fonts/('Arial Bold.ttf' if bold else 'Arial.ttf')),round(S*k))
 d.text(xy(x,y),t,c,font,anchor='mm' if mid else 'lm')
def car(col,k):
 init(60,34,(0,0,0,0))
 rgb=ImageColor.getrgb(col)
 hi=tuple(min(255,i+30) for i in rgb);lo=tuple(int(i*.77) for i in rgb)
 box(4,5,55,28,(0,0,0,70),9)
 for x in (11,42):
  for y in (2,27):box(x,y,9,5,'#18252e',1)
 box(2,3,55,27,lo,8);box(2,3,54,24,col,7);box(5,4,48,3,hi,2)
 box(10,5.2,33,21.5,'#203744',6)
 for x in (14,30):box(x,6,9,2,'#567381',1)
 for y in (2,28):box(36,y-1,4,4,lo,1)
 box(17,7,17,18,hi,3);box(17,8,17,17,col,3)
 line(39,9,37,22,'#47677a',1)
 box(45,8,7,16,hi,3)
 for y in (6,21):
  box(52,y,3,5,'#fff2c6',1);box(3,y,2,5,'#db3e37',1)
 save('car'+str(k))
for i,cl in enumerate(['#ffb229','#2aa8d8','#df5447','#f2f6f7','#2ebe90','#9d84ed']):car(cl,i)
N='#142d3c';T='#155e60';B='#254555';G='#5ee2bb';ink='#314d55';light='#b0c9d1'
def tree(x,y,r):
 dot(x+3,y+5,r,'#86aa89');dot(x,y,r,'#427e60');dot(x-2,y-2,r*.81,'#539b6c');dot(x-4,y-5,r*.54,'#71b47b')
def person(x,y,c):
 dot(x+2,y+2,9,'#94a6aa');box(x-10,y-6,20,13,c,5);dot(x,y,5,'#ffcb94');dot(x,y-2,4,'#63402e')
def arrow(x,y,a):
 def pos(dx,dy):return xy(x+dx*math.cos(a)-dy*math.sin(a),y+dx*math.sin(a)+dy*math.cos(a))
 d.polygon([pos(i,j) for i,j in [(-13,-3),(1,-3),(1,-8),(14,0),(1,8),(1,3),(-13,3)]],fill='#e8f1ed')
for n in [0,1,2,3,4,6,7,8]:
 l=3 if n in (1,3) else 2
 p=7 if n==2 else 5
 init(1240,756,'#e1e9e9');box(0,0,1240,68,N);box(0,68,922,558,'#adcda2')
 random.seed(790)
 for _ in range(2500):
  x=random.randint(0,920);y=random.randint(70,623);line(x,y,x+2,y-1,'#a5c69c')
 for k in range(2):
  y=290 if k==0 else 548
  box(0,y-40,725,80,'#e4e6dc');box(0,y-35,725,70,'#45545e')
 for r,c in [(169,'#e4e6dc'),(164,'#45545e'),(94,'#e4e6dc'),(89,'#adcda2')]:
  d.pieslice(xy(723-r,419-r,723+r,419+r),-90,90,fill=c)
 for k in (-1,1):
  for y in (290,548):line(0,y+29*k,723,y+29*k,'#ecdbad',1.5)
  rr=129+k*29;d.arc(xy(723-rr,419-rr,723+rr,419+rr),-90,90,'#ecdbad',5)
 for x in (130,284,397,510,623,740):arrow(x,290,math.pi)
 for x in (130,254,369,485,601,721):arrow(x,548,0)
 for a in [-.89,0,.89]:arrow(723+129*math.cos(a),419+129*math.sin(a),a-math.pi/2)
 text(62,290,'ВЫЕЗД',14,'#f8f6dd',True,True);text(62,548,'ВЪЕЗД',14,'#f8f6dd',True,True)
 for x in [57,844]:
  for y in [114,168,222]:tree(x,y,20)
 for x in [105,788,887]:
  for y in [138,201]:tree(x,y,14)
 for x in range(25,915,61):tree(x,605,random.randint(10,15))
 for x in (44,93):
  for y in (362,417,474):tree(x,y,17)
 box(158,86,589,159,'#7f9d94',8);box(154,81,589,159,N,7)
 for i in range(5):
  x=228+i*113;active=i!=2 or l==3
  box(x-54,115,108,124,'#d7e2e0' if active else '#84969b',2)
  text(x,98,('ПОДЪЁМНИК '+str(i+1) if i<3 else 'ПОСТ '+str(i-2)) if active else 'РЕЗЕРВ',12,'#ffffff' if active else light,True,True)
  for yy in range(125,235,16):line(x-52,yy,x+52,yy,'#bdcdcd',.7)
  if not active:
   box(x-54,115,108,123,'#8fa2a7')
   for yy in range(118,235,7):box(x-54,yy,108,2,'#72878e')
   box(x-12,219,24,4,N);continue
  box(x-39,237,78,26,'#d7e2e0')
  for side in (-1,1):
   box(x+side*24-3,140,6,76,'#526675' if i<3 else '#ffffff',1)
   if i<3:
    box(x+side*27-5,165,10,26,'#e68c30',2)
    for yy in (158,199):line(x+side*27,178,x+side*9,yy,'#dc9b3b',4)
  box(x-47,120,23,11,'#cf6957',2);line(x-44,125,x-28,125,'#843b35')
  for xx in (x+30,x+42):dot(xx,126,6,'#354956');dot(xx,126,3,'#72838d')
  box(x-39,237,78,3,'#f4b151')
  for xx in range(x-37,x+34,12):line(xx,237,xx+4,240,N,2)
 box(141,349,592,154,'#87a595',10);box(136,344,592,154,'#dfe8e4',9)
 box(136,344,155,154,B,8);text(214,363,'ПРИЁМКА',13,'white',True,True)
 box(144,381,138,109,'#e4dfcb',4)
 box(155,411,117,15,'#af8663',3);box(162,410,31,9,N,1);box(229,410,31,9,N,1)
 person(177,398,'#13877d');person(244,398,'#3979ba')
 text(214,441,'Администратор',13,N,True,True);text(214,462,'Мастер осмотра',13,N,True,True)
 text(312,366,'ПАРКОВКА   /   ПОДГОТОВКА',15,N)
 box(300,392,416,107,'#8e9ba1',4)
 for i in range(7):
  x=333+i*58
  if i<p:
   box(x-26,396,52,101,'#63757e')
   text(x,408,'P'+str(i+1),12,'white',True,True);box(x-26,495,52,21,'#63757e')
   line(x-26,396,x-26,492,'white',2);line(x+26,396,x+26,492,'white',2)
  else:
   box(x-26,396,52,101,'#91b782');tree(x,446,19)
 for y in (383,436,477):tree(753,y,13)
 box(0,626,922,130,'#f7fafb')
 text(25,649,'ПОСЛЕДНИЕ ПЕРЕХОДЫ',12,T)
 box(922,68,318,688,'#f6fafb')
 for y,label in [(95,'АВТОМОБИЛИ'),(305,'ЗАНЯТОСТЬ СЕЙЧАС'),(489,'ЗАГРУЗКА ЗА ПЯТИДНЕВКУ' if n==7 else 'ЗАГРУЗКА С НАЧАЛА СМЕНЫ')]:
  text(945,y,label,13,T)
 for y,labels in [(128,['Прибыло','Обслужено','Отказ при въезде','Уехали из очереди','В сервисе']),(338,['Администратор','Мастер','Механики','Парковка']),(522,['Подъёмник 1','Подъёмник 2','Подъёмник 3','Механики','Администратор','Мастер'])]:
  for j,label in enumerate(labels):
   yy=y+j*32;text(945,yy,label,15,ink,False);line(945,yy+16,1218,yy+16,'#d9e3e3')
 text(28,34,'АВТОСЕРВИС',22,'white');box(207,18,2,32,'#48606c')
 save('site'+str(n))
