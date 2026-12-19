import json, math, statistics as st
d=json.load(open('/mnt/project-files/presentation/source/data/series.json'))['outputs']['hourly']
P=dict(Ppv=200, gamma=-0.0041, NOCT=45, kd=0.90, km=0.95, kc=0.95, Plamp=40, dim=0.30, occ=0.20, Psb=1.0, eta=0.95, DoD=0.80, V=12.8)
avgdim=P['occ']+(1-P['occ'])*P['dim']
rows=[]
for r in d:
    t=r['time']; y,m,dd,hh=int(t[:4]),int(t[4:6]),int(t[6:8]),int(t[9:11])
    lh=(hh+4)%24  # local hour (UTC+4); day rollover ignored for lamp schedule only
    G=r['G(i)']; T=r['T2m']; Tc=T+(P['NOCT']-20)/800*G
    epv=P['Ppv']*G/1000*(1+P['gamma']*(Tc-25))*P['kd']*P['km']*P['kc']
    night=r['H_sun']<=0
    if night: f=avgdim if (lh>=22 or lh<5) else 1.0
    else: f=0.0
    rows.append((y,m,dd,lh,G,T,Tc,epv,night,f))
def run(Ah, smart=True):
    C=P['V']*Ah; usable=C*P['DoD']; soc=usable; mins=usable; unmet=0; bad_nights=set()
    for (y,m,dd,lh,G,T,Tc,epv,night,f) in rows:
        ff=f if smart else (1.0 if night else 0)
        load=(ff*P['Plamp']+P['Psb'])/P['eta']
        soc=soc+epv-load
        if soc<0: unmet+=-soc; bad_nights.add((y,m,dd)); soc=0
        soc=min(soc,usable); mins=min(mins,soc)
    return dict(min_frac=mins/usable, unmet_Wh=unmet, bad_days=len(bad_nights))
# monthly stats
from collections import defaultdict
mon=defaultdict(lambda: defaultdict(float)); days=defaultdict(set); nh=defaultdict(float); Tday=defaultdict(list); Gs=defaultdict(float)
for (y,m,dd,lh,G,T,Tc,epv,night,f) in rows:
    mon[m]['pv']+=epv; mon[m]['lamp_s']+=f*P['Plamp']; mon[m]['lamp_n']+=(P['Plamp'] if night else 0); mon[m]['H']+=G/1000
    days[m].add((y,dd)); nh[m]+= 1 if night else 0
    if G>200: Tday[m].append((Tc,G))
res={}
for m in range(1,13):
    n=len(days[m])
    res[m]=dict(pv=mon[m]['pv']/n, lamp_s=mon[m]['lamp_s']/n, lamp_n=mon[m]['lamp_n']/n, PSH=mon[m]['H']/n, night=nh[m]/n,
                Tc_w=sum(t*g for t,g in Tday[m])/sum(g for t,g in Tday[m]))
for m,v in res.items(): print(m, {k:round(x,2) for k,x in v.items()}, 'saving', round(1-v['lamp_s']/v['lamp_n'],3))
ann_s=sum(v['lamp_s'] for v in res.values()); ann_n=sum(v['lamp_n'] for v in res.values())
print('annual saving', 1-ann_s/ann_n)
for Ah in (100,120,150):
    print(Ah, 'smart', run(Ah), 'nodim', run(Ah,False))
# worst daily PV in record and longest stretch
daily=defaultdict(float)
for (y,m,dd,lh,G,T,Tc,epv,night,f) in rows: daily[(y,m,dd)]+=epv
vals=sorted(daily.values()); print('daily PV min, p1, p5', vals[0], vals[len(vals)//100], vals[len(vals)//20])
json.dump(dict(res=res,annual_saving=1-ann_s/ann_n),open('/mnt/project-files/presentation/source/data/hourly.json','w'))
# list low-PV runs
ks=sorted(daily); low=[k for k in ks if daily[k]<300]
print(len(low)); print(low[:60])
