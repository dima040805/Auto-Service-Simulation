"""Plot the CSV exports from the Base_Shift series. Run from repository root."""
import csv,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from pathlib import Path
from collections import Counter
plt.rcParams.update({'font.size':12,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':'#91a1ac','text.color':'#193846','axes.labelcolor':'#193846','xtick.color':'#294354','ytick.color':'#294354','axes.axisbelow':True})
N,T,O,G='#214d70','#007970','#bf521b','#95a9b5'
f=Path('figures')
def read(file):
 with open('results/'+file+'.csv',encoding='utf8') as file:return list(csv.DictReader(file))
data=read('runs')
s=['L2_P5_M3_A6','L3_P5_M3_A6','L2_P7_M3_A6','L3_P5_M4_A6']
def val(i,k):return [float(r[k]) for r in data if r['scenario']==s[i]]
def fmt(x):return f'{x:.2f}'.replace('.',',')
def mean(i,k):return sum(val(i,k))/20
def new(title,h=2.8):
 global fig,ax
 fig,ax=plt.subplots(figsize=(8.5,h),layout='constrained')
 ax.set_title(title,loc='left',fontweight='bold',pad=10,fontsize=14)
 ax.grid(axis='y',color='#d8e2e8',lw=.8);ax.tick_params(length=0,pad=6)
 ax.yaxis.set_major_formatter(FuncFormatter(lambda n,pos:f'{n:g}'.replace('.',',')))
def save(name):
 fig.savefig(f/(name+'.png'),dpi=220);plt.close(fig)
new('Автомобили на парковке и в очереди к постам, шт.',3.1)
states={};times=[0];occ=[0];q=[0]
for r in read(s[0]+'/events'):
 states[r['car']]=r['to_state'];counts=Counter(states.values());times.append(float(r['minute']))
 occ.append(sum(counts[x] for x in ('WAIT_DESK','DESK','WAIT_MASTER','INSPECT','PARTS','READY')));q.append(counts['READY'])
for ys,name,col in [(occ,'Занято мест',N),(q,'Готовы к работам',O)]:
 ax.step(times+[600],ys+ys[-1:],where='post',label=name,c=col,lw=1.5)
ax.set(xlim=(0,600),ylim=(0,6.6),yticks=range(6),xlabel='Время с начала смены, мин');ax.legend(frameon=False,ncols=2,loc='upper left')
save('queue')
for i,k,title,name in [(1,'wait_lift','Ожидание поста с подъёмником, мин','lift'),(2,'refused','Отказы при въезде, автомобилей за смену','parking'),(3,'completed','Выдано автомобилей за смену, шт.','crew')]:
 new(title,2.95)
 for j,color,legend in [(0,N,'База'),(i,T,['','Три подъёмника','Семь мест','Три подъёмника и четыре механика'][i])]:
  ax.plot(range(1,21),val(j,k),marker='o' if j==0 else 's',ms=4,c=color,label=legend+' · '+fmt(mean(j,k)),lw=1.65)
 ax.set(xticks=range(1,21),xlim=(.6,20.4),xlabel='Номер парного прогона (seed)')
 lo,hi=ax.get_ylim();ax.set_ylim(lo if i==3 else -.45,hi+(hi-lo)*.31)
 ax.legend(frameon=False,ncols=2,loc='upper left',fontsize=11.5);save(name)
new('Средняя доля занятого времени, %',3.3)
x=['Приём','Осмотр','Механики','П₁','П₂','Без подъёма','Парковка']
v=[mean(0,k) for k in ['admin_pct','master_pct','crew_pct','lift1','lift2','floor_pct','parking_pct']]
b=ax.bar(x,v,color=[N,N,N,T,T,T,G],width=.63);ax.set(ylim=(0,100))
ax.bar_label(b,labels=list(map(fmt,v)),padding=4);ax.tick_params(axis='x',labelsize=10.5);save('load')
new('Остаток к концу рабочего дня, автомобилей',2.9)
rows=read('weeks')[:5]
v=[int(r['parking']) for r in rows];w=[int(r['repair']) for r in rows]
for z,bot,c,t in [(v,[0]*5,N,'Парковка'),(w,v,T,'Посты')]:
 b=ax.bar(range(1,6),z,bottom=bot,width=.49,color=c,label=t)
 ax.bar_label(b,label_type='center',color='white')
ax.set(xticks=range(1,6),xlabel='День',ylim=(0,9.3),yticks=range(0,9,2));ax.legend(frameon=False,ncols=2,loc='upper right');save('carry')
new('Прирост выдачи за смену, шт.',2.8)
for i,n in enumerate(s[1:]):
 r=next(r for r in read('paired') if r['scenario']==n and r['metric']=='completed')
 x=float(r['mean']);ax.errorbar(x,2-i,xerr=x-float(r['low']),fmt='o',ms=8,c=T,capsize=6,lw=2.6)
 ax.text(x,2-i+.16,'+'+fmt(x),ha='center')
ax.set(yticks=[0,1,2],yticklabels=['Подъёмник и механик','Ещё два места','Третий подъёмник'],ylim=(-.45,2.6),xlim=(0,4.35));ax.grid(axis='x',color='#e5ebee');save('difference')
