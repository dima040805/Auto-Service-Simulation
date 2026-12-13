"""Generate explanatory diagrams. Coordinates in 1/1000 of the print width."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from math import sin,cos,atan2
import os
F=Path(os.getenv('FONT_DIR','/System/Library/Fonts/Supplemental'))
N='#18384b';T='#006e68';R='#9e4123';S=2
def init(h):
 global im,d
 im=Image.new('RGB',(1000*S,h*S),'white');d=ImageDraw.Draw(im)
def save(n):im.save('figures/'+n+'.png')
def txt(x,y,s,c=N,n=23,b=False):
 font=ImageFont.truetype(str(F/('Arial Bold.ttf' if b else 'Arial.ttf')),n*S)
 box=d.multiline_textbbox((0,0),s,font,align='center',spacing=7)
 d.multiline_text((x*S-(box[2]+box[0])/2,y*S-(box[3]+box[1])/2),s,c,font,align='center',spacing=7)
def box(x,y,w,h,s,c=N,n=23):
 d.rounded_rectangle(((x-w/2)*S,(y-h/2)*S,(x+w/2)*S,(y+h/2)*S),radius=10*S,outline=c,width=2*S,fill={N:'#edf3f7',T:'#e5f5f0',R:'#fff1e9'}[c])
 txt(x,y,s,c,n,True)
def arr(*pts,c=N,end=True):
 d.line([(x*S,y*S) for x,y in pts],c,5,joint='curve')
 if end:
  (a,b),(x,y)=pts[-2:];t=atan2(y-b,x-a)
  d.polygon([(x*S,y*S)]+[((x-13*cos(t+p))*S,(y-13*sin(t+p))*S) for p in [.46,-.46]],c)
def line(a,b,c=N):arr(a,b,c=c,end=False)
def down(x,y,z,c=N):arr((x,y),(x,z),c=c)
def right(a,b,y,c=N):arr((a,y),(b,y),c=c)
def row(items,y,w=270,h=84,n=23):
 for x,s,c in items:box(x,y,w,h,s,c,n)
init(402)
for x,t,s,u in [(120,'Администратор','Принять\nзаявку','Сведения\nо машине'),(370,'Мастер','Определить\nсостав работ','Перечень работ\nи деталей'),(623,'Механик','Выполнить\nработы','Готовый\nавтомобиль'),(877,'Администратор','Выдать\nавтомобиль','Закрытая\nзаявка')]:
 txt(x,32,t,N,22,True);box(x,115,218,87,s,T);down(x,159,197);txt(x,235,u)
for x in [230,480,733]:right(x,x+30,115)
box(500,350,515,74,'Поставщик  ·  доставить детали',N,23)
arr((370,274),(370,311));arr((623,312),(623,273),c=T)
save('process')
init(364)
row([(140,'Проверить\nсвободные места',N),(500,'Занять место\nна парковке',T),(860,'Оформить\nзаявку',T)],67)
right(275,365,67,T);txt(320,33,'есть',T,21);right(635,725,67,T)
row([(140,'Отказать\nво въезде',R),(500,'Клиент уезжает\nсам',R),(860,'Передать заявку\nмастеру',N)],302)
down(140,110,259,R);txt(200,185,'мест нет',R,21);down(860,110,259)
arr((724,184),(500,184),(500,259),c=R);line((724,184),(860,184),R);txt(666,153,'истёк срок ожидания',R,21)
save('admission')
init(404)
row([(140,'Осмотр',N),(500,'Заказать\nдетали',T),(860,'Дождаться\nдоставки',T)],67)
right(275,365,67);right(635,725,67);txt(500,154,'Если детали в наличии, сразу к подбору поста',N,21)
arr((140,110),(140,190),(860,190),(860,278));line((860,110),(860,190))
row([(140,'Передать машину\nна выдачу',T),(500,'Выполнить\nработы',T),(860,'Назначить пост\nи механика',N)],320)
right(725,635,320);right(365,275,320);save('jobs')
init(435)
box(500,51,400,76,'Автосервис',T,26)
for x,a,b in [(160,'Заявки','Автомобиль\nВид услуги\nСрок ожидания'),(500,'Персонал','Администратор\nМастер\nМеханики'),(840,'Площадки','Парковка\nПосты с подъёмом\nОбычные посты')]:
 box(x,196,300,75,a);box(x,350,300,138,b,N,22);down(x,234,281);arr((500,89),(500,127),(x,127),(x,158))
save('tree')
init(426)
xs=[110,370,630,890]
for x,s in zip(xs,['Водитель','Приёмка','Поставщик','Механик']):
 box(x,35,201,60,s,T,22);line((x,65),(x,411),"#d9e3ea")
for i,(a,b,s) in enumerate([(0,1,'Заявка'),(1,2,'Заказ деталей'),(2,1,'Доставка'),(1,3,'Машина готова'),(3,0,'Выдача через приёмку')]):
 y=125+i*69;right(xs[a],xs[b],y);txt((xs[a]+xs[b])/2,y-23,s,N,22)
save('messages')
init(416)
for x,title,s in [(135,'Автомобиль','Номер\nВремя въезда'),(500,'Заявка','Услуга, сроки\nТекущий этап'),(865,'Назначение','Пост, механик\nНачало работ')]:
 box(x,88,254,144,title+'\n'+s,N,21)
right(262,373,88);right(627,738,88);txt(318,59,'1 к 1',N,20);txt(682,59,'0 или 1',N,20)
for x,s in [(240,'Поставка\nСрок получения'),(760,'История переходов\nВремя, исходное и новое состояние')]:
 w=340 if x==240 else 454;box(x,350,w,109,s,T,21);arr((500,160),(500,210),(x,210),(x,295));txt(x+72,254,'0 или 1' if x==240 else '1 и более',N,20)
save('data')
init(650)
def circ(x,y,last=False):
 if last:d.ellipse(((x-21)*2,(y-21)*2,(x+21)*2,(y+21)*2),outline=N,width=5)
 d.ellipse(((x-13)*2,(y-13)*2,(x+13)*2,(y+13)*2),fill=N)
circ(42,64);right(55,102,64)
for x,y,s,c in [(230,64,'Въезд',N),(537,64,'Оформление',N),(850,64,'Ждёт мастера',N),(230,228,'Отказ',R),(850,228,'Осмотр',N),(536,228,'Уход',R),(850,412,'Ждёт детали',N),(536,412,'Готов к работам',T),(536,590,'На посту',T),(230,590,'Выдача',T)]: box(x,y,256,78,s,c,22)
right(358,409,64);right(665,722,64);down(230,103,189,R);txt(131,144,'нет мест',R,20)
down(850,103,189);arr((751,103),(751,145),(536,145),(536,189),c=R);txt(621,122,'истёк срок',R,20)
down(850,267,373);txt(913,320,'заказ',N,20);right(722,664,412)
arr((722,228),(696,228),(696,321),(536,321),(536,373));txt(578,298,'без заказа',N,20)
down(536,451,551);txt(711,494,'пост и механик свободны',N,20);right(408,358,590)
circ(42,412,True);arr((102,228),(42,228),(42,391));arr((102,590),(42,590),(42,433));arr((408,228),(385,228),(385,412),(63,412),c=R)
save('states')
init(380)
box(139,190,255,86,'После осмотра')
for y,s in [(69,'Без доставки'),(309,'После доставки')]:
 box(502,y,270,82,s,T);arr((267,190),(312,190),(312,y),(367,y))
for y,s in [(69,'Обычный пост'),(309,'Подъёмник')]:
 box(851,y,270,82,s);right(637,716,y)
arr((502,110),(502,157),(851,157),(851,268),c=T);arr((502,268),(502,216),(956,216),(956,110),c=T)
save('routes')
init(490)
box(500,52,500,78,'AutoService.alp',T,25)
for x,a,b in [(165,'Main','Параметры, события\nСхема процесса\nПлан территории'),(500,'Vehicle','Связь с заявкой\nЦвет автомобиля\nКоординаты'),(835,'Классы Java','Workshop\nMotion\nBatch')]:
 box(x,191,302,67,a);box(x,316,302,138,b,N,22);arr((500,91),(500,123),(x,123),(x,157));down(x,225,247)
box(500,448,882,62,'Эксперименты Simulation   ·   от Base_Shift до Five_Days',T,23)
save('structure')
init(551)
for x,y,a,b in [(173,105,'Main','shop : Workshop\nstartShift(), tick()'),(827,105,'Workshop','calendar, posts, staff\nadvance(), dispatch()'),(173,445,'Vehicle','ticket : Car\nbind(), updatePose()'),(827,445,'Workshop.Car','id, spec, state\nslot, bay, mechanic'),(500,272,'Motion','c : Car\nat(t), visible(t)')]:
 box(x,y,318,151,'',N);txt(x,y-48,a,N,24,True);line((x-159,y-19),(x+159,y-19));txt(x,y+27,b,N,21)
right(332,668,105);txt(500,78,'1       управляет       1',T,21)
down(173,181,369);down(827,181,369)
txt(103,274,'0..*',T);txt(889,274,'0..*',T);right(332,668,445);txt(500,419,'1      соответствует      1',T,21)
arr((267,369),(267,272),(341,272));arr((659,272),(735,272),(735,369))
save('classes')
