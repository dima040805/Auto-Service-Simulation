"""Line drawings for print. Dimensions are measured in thousandths of the text width."""
import math,os,csv
from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
F=Path(os.environ.get("FONT_DIR","/System/Library/Fonts/Supplemental"))
S=3
def init(h):
    global im,d
    im=Image.new("RGB",(1000*S,h*S),"white")
    d=ImageDraw.Draw(im)
def save(name):
    im.save('figures/'+name+'.png')
@lru_cache(None)
def font(n,f):
    return ImageFont.truetype(str(F/('Times New Roman'+{'b':' Bold','i':' Italic','':''}[f]+'.ttf')),round(n*S))
def txt(x,y,s,n=23,f='',align='center',limit=None):
    ft=font(n,f)
    s=s.replace('|','\n')
    bb=d.multiline_textbbox((0,0),s,font=ft,spacing=S*2,align=align)
    if limit and bb[2]-bb[0]>limit*S:
        return txt(x,y,s,n-.5,f,align,limit)
    d.multiline_text((x*S-(bb[0]+bb[2])/2 if align=='center' else x*S,y*S-(bb[1]+bb[3])/2),s,'black',font=ft,spacing=S*2,align=align)
def ln(*pts,w=1.8,dash=False):
    for (x,y),(a,b) in zip(pts,pts[1:]):
        if not dash:d.line(((x*S,y*S),(a*S,b*S)),0,round(w*S))
        else:
            t=math.hypot(a-x,b-y)
            for i in range(0,int(t),14):
                d.line([(S*(x+(a-x)*r/t),S*(y+(b-y)*r/t)) for r in (i,min(i+8,t))],0,round(w*S))
def arr(*pts,dash=False):
    ln(*pts,dash=dash)
    (x,y),(a,b)=pts[-2:]
    u=math.atan2(b-y,a-x)
    poly=[(S*(a-13*math.cos(u+v)),S*(b-13*math.sin(u+v))) for v in [-.39,.39]]
    if dash:d.line([poly[0],(S*a,S*b),poly[1]],0,5)
    else:d.polygon(poly+[(S*a,S*b)],0)
def rect(x,y,w,h,r=0,weight=1.8):
    d.rounded_rectangle((x*S,y*S,(x+w)*S,(y+h)*S),r*S,'white',0,round(weight*S))
def task(x,y,w,s,h=78,r=9,n=23):
    rect(x-w/2,y-h/2,w,h,r)
    txt(x,y,s,n,limit=w-13)
def circle(x,y,k=0,r=15):
    d.ellipse(((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S),0 if k==2 else 'white',0,(4 if k==1 else 2)*S)
    if k==3:circle(x,y,2,r-5)
def gate(x,y,r=30):
    ln((x-r,y),(x,y-r),(x+r,y),(x,y+r),(x-r,y))
    for k in (1,-1):ln((x-9,y-9*k),(x+9,y+9*k),w=3)
def lanes(names,h=140):
    init(len(names)*h+10);rect(4,4,992,h*len(names));ln((163,4),(163,4+h*len(names)))
    for i,name in enumerate(names):
        if i:ln((4,4+h*i),(996,4+h*i),w=1.3)
        txt(83,4+h*(i+.5),name,23,limit=146)
# 1. Normal course of service
lanes(['Администратор','Мастер','Механик'])
circle(202,74);arr((217,74),(257,74));task(355,74,196,'Оформить|заявку')
arr((355,113),(355,175));task(355,214,196,'Осмотреть|автомобиль')
arr((453,214),(514,214));task(616,214,204,'Подготовить|заказ к работе')
arr((616,253),(616,315));task(616,354,204,'Принять машину|на пост')
arr((718,354),(769,354));task(850,354,162,'Выполнить|работы')
arr((850,315),(850,113));task(850,74,162,'Выдать|автомобиль')
arr((931,74),(956,74));circle(971,74,1)

save('process')
# 2. Two distinct exits without service
lanes(['Приёмка','Клиент','Мастер'],156)
circle(199,99);arr((214,99),(266,99));gate(296,99);txt(296,38,'Есть место?',23)
arr((326,99),(410,99));txt(368,79,'Да',22,'i');task(504,99,188,'Оформить|заявку')
arr((296,129),(296,200));txt(258,183,'Нет',22,'i');circle(296,215,1);txt(296,262,'Отказ|при въезде',23)
arr((504,138),(504,207));task(504,246,188,'Ожидать|мастера')
arr((598,246),(693,246));gate(723,246);txt(723,188,'Срок истёк?',22)
arr((753,246),(882,246));txt(821,225,'Да',22,'i');circle(897,246,1);txt(897,284,'Уход',23)
arr((723,276),(723,354));txt(763,336,'Нет',22,'i');task(723,393,182,'Начать|осмотр')
arr((814,393),(882,393));circle(897,393,1);txt(897,436,'Принят',23)
save('admission')
# 3. Supplier branch
lanes(['Мастер','Поставщик','Ремонтная|бригада'],166)
circle(198,107);arr((213,107),(245,107));task(331,107,172,'Осмотреть|автомобиль')
arr((417,107),(467,107));gate(497,107);txt(497,42,'Нужна доставка?',23)
arr((527,107),(741,107));txt(636,84,'Нет',22,'i');gate(771,107)
arr((497,137),(497,214));txt(524,187,'Да',22,'i')
task(497,253,172,'Принять заказ|на детали');arr((583,253),(626,253));task(695,253,138,'Доставить|детали')
arr((695,214),(695,191),(771,191),(771,137))
txt(282,253,'Машина остаётся|на парковке',22,'i')
arr((801,107),(893,107),(893,380));task(893,419,180,'Назначить пост|и механика')
arr((803,419),(706,419));task(620,419,172,'Выполнить|работы')
arr((534,419),(463,419));task(356,419,214,'Передать машину|на выдачу')
arr((249,419),(213,419));circle(198,419,1)
save('jobs')
# 4. Composition and external relationship
init(402)
task(496,46,242,'Автосервис',70,0,26);task(874,46,224,'Поставщик',70,0,25)
arr((617,46),(762,46),dash=True);txt(690,23,'заказ',21,'i')
ln((496,81),(496,118));ln((156,118),(844,118))
for x,name,leaves in [(156,'Персонал',['Администратор','Мастер','Механики']),(500,'Площадка',['Места ожидания','Обычные посты','Подъёмники']),(844,'Обслуживание',['Автомобили','Заявки','Назначения'])]:
    ln((x,118),(x,153));task(x,180,288,name,54,0,25)
    ln((x-125,207),(x-125,369))
    for i,a in enumerate(leaves):
        y=248+i*60;ln((x-125,y),(x-84,y));task(x+30,y,228,a,46,0,23)
save('tree')
# 5. Lifelines of the participants in one request
init(465)
for x,t in zip((112,367,632,888),('Клиент','Мастер','Поставщик','Механик')):
    task(x,32,214,t,54,0,25);ln((x,59),(x,460),w=1.4,dash=True)
for x,y,h in [(367,121,227),(632,190,75),(888,347,74)]:rect(x-9,y,18,h)
for x,X,y,t,b in [(112,358,121,'Заявка на осмотр',False),(376,623,190,'Заказ детали',False),(623,376,265,'Деталь получена',True),(376,879,347,'Готовый заказ при наличии поста',False),(879,112,421,'Выдача автомобиля через приёмку',True)]:
    rect((x+X)/2-font(23,'').getlength(t)/S/2-4,y-36,font(23,'').getlength(t)/S+8,28,weight=0)
    txt((x+X)/2,y-22,t,23);arr((x,y),(X,y),dash=b)
save('messages')
# 6. Logical records. Multiplicities are placed at the corresponding ends.
def entity(x,y,w,title,rows):
    rect(x,y,w,124);ln((x,y+40),(x+w,y+40));txt(x+w/2,y+20,title,24,'b',limit=w-14)
    txt(x+13,y+82,rows,22,align='left',limit=w-26)
init(411)
entity(4,16,246,'Автомобиль','Номер визита|Время въезда|Терпение клиента')
entity(378,16,244,'Заявка','Номер визита|Вид работ|Время готовности')
entity(750,16,246,'Поставка','Номер заявки|Время заказа|Время доставки')
entity(4,282,246,'Переход','Номер визита|Время события|Откуда и куда')
entity(378,282,244,'Назначение','Номер заявки|Пост и механик|Начало и конец')
entity(750,282,246,'Пост','Номер поста|Тип оборудования|Доступность')
def hrel(a,b,y,u,v,name):
    ln((a,y),(b,y));txt(a+23,y-20,u,21);txt(b-29,y-20,v,21);txt((a+b)/2,y+22,name,21,'i')
hrel(250,378,79,'1','0..1','имеет');hrel(622,750,79,'1','0..1','требует')
hrel(622,750,344,'0..*','1','на посту')
for x,s,v in [(127,'история','1..*'),(500,'исполнение','0..1')]:
    ln((x,140),(x,282));txt(x-20,160,'1',21);txt(x-32,261,v,21)
    txt(x+12,211,s,22,'i','left')
save('data')
# 7. A single terminal pseudostate for all three exits.
init(652)
def state(x,y,w,t):task(x,y,w,t,66,19,23)
circle(27,54,2,12);arr((39,54),(82,54));state(164,54,164,'Въезд')
arr((246,54),(313,54));state(418,54,210,'Ожидание|администратора')
arr((523,54),(578,54));state(665,54,174,'Оформление')
arr((752,54),(802,54));state(893,54,182,'Ожидание|мастера')
arr((164,87),(164,151));txt(257,118,'[мест нет]',21,'i');state(164,184,164,'Отказ')
arr((855,87),(855,151));state(893,184,182,'Уход');txt(866,119,'[срок истёк]',20,'i','left')
arr((836,87),(836,110),(682,110),(682,151));state(682,184,176,'Осмотр')
arr((594,184),(475,184));txt(531,151,'[заказ|деталей]',20,'i');state(377,184,196,'Ожидание|на парковке')
arr((377,217),(377,314),(450,314));txt(460,263,'поставка',21,'i')
arr((682,217),(682,314),(628,314));txt(790,270,'[детали в наличии]',20,'i')
state(539,314,178,'Готовность|к работам')
arr((539,347),(539,388),(353,388),(353,427));arr((539,388),(725,388),(725,427))
txt(356,367,'[выделен подъёмник]',20,'i');txt(724,367,'[выделен обычный пост]',20,'i')
state(353,460,208,'Работа|на подъёмнике');state(725,460,208,'Работа|на обычном посту')
arr((353,493),(353,548),(450,548));arr((725,493),(725,548),(628,548));state(539,548,178,'Выдача')
ln((164,217),(164,619),(518,619));ln((893,217),(893,619),(560,619))
circle(539,619,3,17);arr((518,619),(522,619));arr((560,619),(556,619));arr((539,581),(539,602))
save('states')
# 8. Four routes from actual records
init(397)
with open('results/L2_P5_M3_A6/cars.csv',encoding='utf8') as f:cars=list(csv.DictReader(f))
rect(4,5,992,386);ln((4,77),(996,77));ln((4,234),(996,234))
for x in [188,592]:ln((x,5),(x,391))
for x,t in [(96,'Поставка'),(390,'Обычный пост'),(794,'Подъёмник')]:txt(x,41,t,25,'b')
for i,name in enumerate(['Не требуется','Требуется']):
    y=155+157*i;txt(96,y,name,24)
    for j in range(2):
        x=390+j*404
        c=next(c for c in cars if (c['lift']=='true')==bool(j) and (float(c['parts'])>0)==bool(i) and c['state']=='DONE')
        title={'CHASSIS':'Ходовая часть','SUSPENSION':'Подвеска','ELECTRIC':'Электрооборудование','DIAGNOSTICS':'Диагностика'}[c['job']]
        txt(x,y-44,'№ '+c['id']+'   '+title,24)
        txt(x,y+47,('Начало работ в %.2f мин'%float(c['start'])).replace('.',','),22,'i')
        if not i:
            txt(x-101,y,'Осмотр');arr((x-47,y),(x+40,y));txt(x+103,y,'Работы')
        else:
            txt(x-141,y,'Осмотр');arr((x-89,y),(x-54,y));txt(x,y,'Доставка',22);arr((x+55,y),(x+90,y));txt(x+142,y,'Работы')
save('routes')
# 9. Crops of the IDE (project tree and actual properties)
def panel(n):return Image.open('figures/screens/'+n+'.png').convert('RGB')
a,b,c=map(panel,['main1','action','waitprops'])
im=Image.new('RGB',(a.width+24+b.width,a.height),'white')
im.paste(a);im.paste(b,(a.width+24,0));im.paste(c,(a.width+24,b.height+28));save('structure')
# 10. Abridged classes with member names and operation visibility
init(536)
def cls(x,y,w,title,fields,methods):
    rect(x,y,w,190)
    for z in [42,120]:ln((x,y+z),(x+w,y+z))
    txt(x+w/2,y+21,title,25,'b');txt(x+12,y+81,fields,22,align='left',limit=w-24)
    txt(x+12,y+154,methods,22,align='left',limit=w-24)
cls(8,9,257,'Main','~ shop : Workshop|~ runSeed : long','~ startShift()|~ tick()')
cls(367,9,266,'Vehicle','~ ticket : Workshop.Car|~ path : Motion','~ bind(record, lifts)|~ updatePose(t)')
cls(736,9,256,'Motion','− c : Workshop.Car|− lifts : int','+ at(t) : Pose|+ visible(t) : boolean')
cls(8,336,257,'Workshop','+ posts : Car[ ]|+ staff : Car[ ]','+ advance(until)|− dispatch()')
cls(367,336,266,'Workshop.Car','+ id : int|+ spec : Ticket|+ state : State','~ Car(id, spec)')
cls(736,336,256,'Workshop.Ticket','− service : Service|− parts : double|− work : double','+ lift() : boolean|+ job() : String')
def comp(x,y,a,b):
    pts=[(x,y),(x+11*a-7*b,y+11*b-7*a),(x+22*a,y+22*b),(x+11*a+7*b,y+11*b+7*a)]
    d.polygon([(X*S,Y*S) for X,Y in pts],0)
for x,y,n in [(265,104,'0..*'),(633,104,'1'),(265,432,'0..*'),(633,432,'1')]:
    ln((x,y),(x+103,y));txt(x+15,y-20,'1',21);txt(x+77,y-20,n,21)
    if x==265 or y==104:comp(x,y,1,0)
for x in (136,500):
    ln((x,199),(x,336));txt(x-15,220,'1',21);txt(x-15,314,'1',21)
    if x==136:comp(x,199,0,1)
ln((865,199),(865,265),(587,265),(587,336));txt(881,221,'1',21);txt(601,311,'1',21)
txt(228,266,'управляет',21,'i');txt(442,266,'заявка',21,'i');txt(731,242,'траектория',21,'i')
save('classes')
