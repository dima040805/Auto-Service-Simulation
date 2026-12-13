"""Audit raw files and compute two-sided Student intervals across paired shifts."""
from pathlib import Path
import math,csv,statistics as st,sys,re
from collections import defaultdict, Counter
root=Path(sys.argv[1] if len(sys.argv)>1 else 'results').resolve()
def read(path):
    with (root/path).open(encoding='utf-8') as f:return list(csv.DictReader(f))
def write(path,head,rows):
    with (root/path).open('w',newline='',encoding='utf-8') as f:
        out=csv.writer(f,lineterminator='\n');out.writerow(head.split(','));out.writerows(rows)
def interval(vals):
    assert len(vals)==20
    m=st.mean(vals);s=st.stdev(vals);delta=2.093024054408263*s/math.sqrt(len(vals))
    return [f'{v:.8f}' for v in (m,s,m-delta,m+delta)]
def num(r,k):return int(float(r[k]))
base='L2_P5_M3_A6'
design=[base,'L3_P5_M3_A6','L2_P7_M3_A6','L3_P5_M4_A6','L1_pause','Relief','Original']
runs=defaultdict(list)
for r in read('runs.csv'):
    s=r['scenario'];runs[s].append(r)
    assert num(r,'arrived')==sum(num(r,k) for k in ['completed','refused','left','unfinished'])
    assert num(r,'peak')<=(int(s[4]) if '_P' in s else 5)
    assert all(0<=float(v)<=100 for k,v in r.items() if v and ('pct' in k or k.startswith('lift')))
    assert num(r,'seed')==len(runs[s])
assert len(runs)==31
rows=[];pairs=[];reference=runs[base]
for s,rr in runs.items():
    for k in list(rr[0])[2:]:
        if not all(r[k] for r in rr):continue
        vs=[float(r[k]) for r in rr];rows.append([s,k,*interval(vs)])
        if s!=base and s in design and all(t[k] for t in reference):
            pairs.append([s,k,*interval([v-float(t[k]) for v,t in zip(vs,reference)])])
    # Independent reconstruction of the detailed seed 1 trace
    cars=read(s+'/cars.csv');ev=read(s+'/events.csv');before=defaultdict(lambda:'IN')
    assert len(cars)==num(rr[0],'arrived') and len(ev)==num(rr[0],'transitions')
    busy=Counter();last=0;marks={};free=defaultdict(float);count=Counter()
    for e in ev:
        at=float(e['minute']);i=e['car'];assert last<=at<=600 and before[i]==e['from_state']
        last=at;before[i]=e['to_state']
    for c in cars:
        assert before[c['id']]==c['state'];count[c['state']]+=1
        if s in design:
            match=read(base+'/cars.csv')[int(c['id'])-1]
            assert all(c[k]==match[k] for k in list(c)[:9])
        if c['state'] in ('REFUSED','LEFT'):assert float(c['start'])<0
        if c['state']=='LEFT':assert abs(float(c['exit'])-float(c['queue'])-float(c['patience']))<1e-7
        if float(c['start'])>=0:
            start=float(c['start']);end=start+float(c['work'])
            assert start>=float(c['ready'])>=float(c['inspect']) and start<600
            if end<=600:assert abs(end-float(c['exit']))<1e-7
            for key in ('mechanic','bay'):
                marks.setdefault((key,c[key]),[]).append((start,end))
            if c['lift']=='true':busy[int(c['bay'])]+=min(600,end)-start
    for intervals in marks.values():
        prev=0
        for start,end in sorted(intervals):
            assert start>=prev-1e-7;prev=end
    for k,v in busy.items():assert abs(float(rr[0]['lift'+str(k)])-v/6)<1e-6
    for k,v in [('completed','DONE'),('refused','REFUSED'),('left','LEFT')]:assert count[v]==num(rr[0],k)
failure=read("failures.csv")
assert len(failure)==20
for a,b in zip(failure,reference):
    start,stop=float(a['down']),float(a['up'])
    assert a['seed']==b['seed'] and num(a,'arrived')==num(b,'arrived')
    assert 120<=start<=480 and 30<=stop-start<=90 and num(a,'peak')<=5
    assert num(a,'arrived')==sum(num(a,k) for k in ('completed','refused','left','unfinished'))
    assert 0<=float(a['lift1'])<=(600-stop+start)/6+1e-7
for k in list(failure[0])[4:]:
    if not all(r[k] for r in failure):continue
    values=[float(r[k]) for r in failure]
    rows.append(['Lift_failure',k,*interval(values)])
    pairs.append(['Lift_failure',k,*interval([v-float(b[k]) for v,b in zip(values,reference)])])
f=failure[0]
down,up=float(f['down']),float(f['up'])
interrupted=[];busy=0
for c,b in zip(read("Lift_failure/cars.csv"),read(base+"/cars.csv")):
    assert all(c[k]==b[k] for k in list(c)[:9])
    if c['bay']!='1':continue
    start=float(c['start']);end=start+float(c['work'])
    assert not down<=start<up
    if start<down<end:
        interrupted.append(c['id']);end+=up-down;busy-=up-down
    if end<=600:assert abs(end-float(c['exit']))<1e-7
    busy+=min(600,end)-start
assert interrupted==[f['interrupted_car']] and abs(busy/6-float(f['lift1']))<1e-6
assert sum(num(a,'interrupted_car')>0 for a in failure)==16
write('statistics.csv' ,'scenario,metric,mean,sd,low,high',rows)
write('paired.csv','scenario,metric,mean,sd,low,high',pairs)
weeks=defaultdict(list)
for r in read('weeks.csv'):
    group=weeks[r['seed'],r['priority']]
    assert num(r,'opening')==(num(group[-1],'closing') if group else 0)
    assert num(r,'opening')+num(r,'arrivals')==sum(num(r,k) for k in ('completed','refused','left','closing'))
    assert num(r,'closing')==num(r,'parking')+num(r,'repair')
    assert int(r['day'])==len(group)+1
    group.append(r)
assert len(weeks)==40 and all(len(g)==5 for g in weeks.values())
totals=[]
for k in ('arrivals','completed','refused','left','closing'):
    a,b=([sum(num(r,k) for r in (weeks[str(i),pr] if k!='closing' else weeks[str(i),pr][-1:])) for i in range(1,21)] for pr in ('true','false'))
    totals.append([k,*interval(a),st.mean(b),*interval([x-y for x,y in zip(a,b)])])
write('week_summary.csv','metric,mean,sd,low,high,fifo_mean,delta,delta_sd,delta_lo,delta_hi',totals)
print('PASS: 640 shifts, 32 traced shifts, 40 five-day runs, 200 overnight balances.')
if (root/'native').is_dir():
    for sub in sorted((root/'native').iterdir()):
        if not sub.is_dir():continue
        for extra in ('downtime.csv','days.csv'):
            if (sub/extra).exists():assert (sub/extra).read_bytes()==(root/sub.name/extra).read_bytes()
        for name in ('events.csv','summary.csv','cars.csv'):
            assert (sub/name).read_bytes()==(root/sub.name/name).read_bytes(),(sub,name)
        p=read(sub/'process.csv')[0];m=read(sub/'summary.csv')[0]
        assert all(num(p,k)==num(m,k) for k in ('completed','refused','left'))
        assert sum(num(p,k) for k in ('desk','master','parts','lift','floor'))==num(m,'unfinished')
        print('PASS AnyLogic:',sub.name,num(m,'transitions'),'transitions, PML counters')
