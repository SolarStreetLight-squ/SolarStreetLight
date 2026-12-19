# Data-driven model: PVGIS-SARAH3 hourly data for Muscat (2005-2023), December design day.
import json, math, random
from collections import defaultdict
SRC='/mnt/project-files/presentation/source/data/series.json'
A = dict(P_lamp=40.0, dim=0.30, full_until=22.0, full_from=5.0, occ_target=0.20, P_standby=1.0,
         Ppv=200.0, gamma=-0.0041, NOCT=45, k_dust=0.90, k_mppt=0.95, k_chg=0.95, eta_dis=0.95, DoD=0.80, V=12.8, Ah=150,
         autonomy=3, efficacy=150, UF=0.4, MF=0.8, spacing=35, width=7, sunrise=6.73, sunset=17.41, tilt=25)
# ---------- hourly 19-year data
hd=json.load(open(SRC))['outputs']['hourly']
avgdim=A['occ_target']+(1-A['occ_target'])*A['dim']
rows=[]
for r in hd:
    t=r['time']; y,m,dd,hh=int(t[:4]),int(t[4:6]),int(t[6:8]),int(t[9:11]); lh=(hh+4)%24
    G=r['G(i)']; T=r['T2m']; Tc=T+(A['NOCT']-20)/800*G
    epv=A['Ppv']*G/1000*(1+A['gamma']*(Tc-25))*A['k_dust']*A['k_mppt']*A['k_chg']
    night=r['H_sun']<=0
    f=(avgdim if (lh>=22 or lh<5) else 1.0) if night else 0.0
    rows.append((y,m,dd,lh,G,T,Tc,epv,night,f))
mon=defaultdict(lambda: defaultdict(float)); mdays=defaultdict(set); Tw=defaultdict(lambda:[0,0])
dec_prof=[0.0]*24; dec_n=set()
for (y,m,dd,lh,G,T,Tc,epv,night,f) in rows:
    mon[m]['pv']+=epv; mon[m]['H']+=G/1000; mon[m]['lamp_n']+=(A['P_lamp'] if night else 0); mon[m]['lamp_s']+=f*A['P_lamp']; mdays[m].add((y,dd))
    if G>0: Tw[m][0]+=Tc*G; Tw[m][1]+=G
    if m==12: dec_prof[lh]+=epv; dec_n.add((y,dd))
monthly={m:dict(pv=mon[m]['pv']/len(mdays[m]), PSH=mon[m]['H']/len(mdays[m]), Tc=Tw[m][0]/Tw[m][1],
                lamp_n=mon[m]['lamp_n']/len(mdays[m]), lamp_s=mon[m]['lamp_s']/len(mdays[m])) for m in range(1,13)}
dec_prof=[v/len(dec_n) for v in dec_prof]
ann_saving=1-sum(monthly[m]['lamp_s']*len(mdays[m]) for m in monthly)/sum(monthly[m]['lamp_n']*len(mdays[m]) for m in monthly)
def longrun(Ah, Ppv=200, smart=True, lowmode=True):
    usable=A['V']*Ah*A['DoD']; soc=usable; unmet=0; bad=set(); nights=set()
    for (y,m,dd,lh,G,T,Tc,epv,night,f) in rows:
        if night: nights.add((y,m,dd))
        ff=f if smart else (1.0 if night else 0.0)
        if lowmode and smart and night and soc<0.25*usable: ff=0.7 if f==1.0 else 0.2*0.8+0.7*0.2
        soc+=epv*Ppv/200-(ff*A['P_lamp']+A['P_standby'])/A['eta_dis']
        if soc<0: unmet+=-soc; bad.add((y,m,dd)); soc=0
        soc=min(soc,usable)
    return dict(short_nights=len(bad), nights=len(nights), unmet=unmet)
LR150=longrun(150); LR120=longrun(120); LR150_nodim=longrun(150,smart=False)
# ---------- December design day, 1-minute
N=1440
def is_night(m): h=m/60; return h>=A['sunset'] or h<A['sunrise']
def in_dim_window(m): h=m/60; return h>=A['full_until'] or h<A['full_from']
dimmins=[m for m in range(N) if in_dim_window(m)]
best=None
for rate in [x/1000 for x in range(20,400)]:
    random.seed(42); boost=set()
    for m in dimmins:
        if random.random()<rate:
            for k in range(m,m+2): boost.add(k%N)
    occ=len(boost&set(dimmins))/len(dimmins)
    if best is None or abs(occ-A['occ_target'])<abs(best[1]-A['occ_target']): best=(rate,occ,boost)
rate,occ,boost=best
lamp_dim=[0.0]*N; lamp_nodim=[0.0]*N
for m in range(N):
    if is_night(m):
        lamp_nodim[m]=1.0
        lamp_dim[m]=(1.0 if m in boost else A['dim']) if in_dim_window(m) else 1.0
E_lamp_dim=sum(lamp_dim)/60*A['P_lamp']; E_lamp_nodim=sum(lamp_nodim)/60*A['P_lamp']; saving=1-E_lamp_dim/E_lamp_nodim
E_sb=A['P_standby']*24; E_load_dim=E_lamp_dim+E_sb; E_load_nodim=E_lamp_nodim+E_sb
E_pv=monthly[12]['pv']; PSH=monthly[12]['PSH']; derate=E_pv/(A['Ppv']*PSH)
k_temp=1+A['gamma']*(monthly[12]['Tc']-25)
Ppv_min=(E_load_dim/A['eta_dis'])/(PSH*derate)
Cbat_req=A['autonomy']*E_load_dim/A['eta_dis']/A['DoD']; Cbat=A['V']*A['Ah']; usable=Cbat*A['DoD']
aut_dim=usable/(E_load_dim/A['eta_dis']); aut_nodim=usable/(E_load_nodim/A['eta_dis']); aut120=A['V']*120*A['DoD']/(E_load_dim/A['eta_dis'])
recover_days=A['autonomy']*E_load_dim/A['eta_dis']/(E_pv-E_load_dim/A['eta_dis'])
# PV minute profile from December mean hourly profile (linear interpolation between hour centres)
def pv(m):
    h=m/60-0.5; i=int(math.floor(h)); fr=h-i
    a=dec_prof[i%24]; b=dec_prof[(i+1)%24]; return a+(b-a)*fr
scale=E_pv/(sum(pv(m) for m in range(N))/60)
pvm=[pv(m)*scale for m in range(N)]; peak=max(pvm)
def sim(lamp):
    soc=0.5
    for day in range(30):
        tr=[]
        for m in range(N):
            soc+=(pvm[m]-(lamp[m]*A['P_lamp']+A['P_standby'])/A['eta_dis'])/60/Cbat
            soc=min(1,max(0,soc)); tr.append(soc)
    return tr
soc_dim=sim(lamp_dim); soc_nodim=sim(lamp_nodim)
lux=A['P_lamp']*A['efficacy']*A['UF']*A['MF']/(A['spacing']*A['width'])
def pwm_ratio(Tc): Vmp=18.5*(1-0.0035*(Tc-25)); return min(1,13.3/Vmp)
mppt=0.96; pwm25=pwm_ratio(25); pwm70=pwm_ratio(70)
Tc_summer=max(monthly[m]['Tc'] for m in monthly); temp_loss_summer=-A['gamma']*(Tc_summer-25)
Tc_peak=45+(A['NOCT']-20)/800*1000; temp_loss=-A['gamma']*(Tc_peak-25)
# ---------- economics
USD=0.3845
solar_items=[("PV panels 2 × 100 Wp",85),("LiFePO4 battery 12.8 V 150 Ah",155),("MPPT controller 20 A",38),("LED 40 W luminaire + dimmable driver",35),("Controller, radar sensor, LoRa",15),("Enclosure, wiring, protection",25),("Pole 8 m, bracket, foundation",220),("Installation",75)]
solar_capex=sum(v for _,v in solar_items)
grid_light=330; road_cable=35*10; service=100; conn_per_km=12000; lights=30
tariff=0.025; grid_maint=8; solar_maint=20; bat_rep=155; bat_years=[8,16]; life=20; r=0.043
E_grid=sum(monthly[m]['lamp_n']*len(mdays[m]) for m in monthly)/19/1000
def ga(): return E_grid*tariff+grid_maint
grid_annual=ga()
def pv_annuity(n=life): return sum(1/(1+r)**t for t in range(1,n+1))
def lcc_solar(): return solar_capex+solar_maint*pv_annuity()+sum(bat_rep/(1+r)**y for y in bat_years)
def grid_capex(L, urban=False): return grid_light+(service if urban else road_cable+L*conn_per_km/lights)
def lcc_grid(L, urban=False): return grid_capex(L,urban)+ga()*pv_annuity()
def payback(L,urban=False):
    dC=solar_capex-grid_capex(L,urban); s=ga()-solar_maint
    if dC<=0: simple='Day 1'; disc='Day 1'
    else:
        simple=dC/s if s>0 else float('inf'); disc=None; cum=0
        for t in range(1,life+1):
            cum+=s/(1+r)**t-(bat_rep/(1+r)**t if t in bat_years else 0)
            if cum>=dC: disc=t; break
        simple=round(simple,1) if s>0 else 'never'
    return dict(L=L,urban=urban,grid_capex=round(grid_capex(L,urban)),dC=round(dC),simple=simple,disc=disc,npv=round(lcc_grid(L,urban)-lcc_solar()))
scen=[payback(0,True)]
tariff=0.046; scen.append(payback(0,True)); tariff=0.025
scen+=[payback(1),payback(2),payback(3)]
Lbe=(lcc_solar()-lcc_grid(0))/(conn_per_km/lights)
def be(**kw):
    g=globals(); saved={k:g[k] for k in kw}; g.update(kw)
    v=(lcc_solar()-lcc_grid(0))/(conn_per_km/lights); g.update(saved); return v
base_solar=solar_capex; torn={}
torn['Battery price ±30%']=(be(bat_rep=bat_rep*0.7, solar_capex=base_solar-0.3*155), be(bat_rep=bat_rep*1.3, solar_capex=base_solar+0.3*155))
torn['Network cost: ESMAP low to +30%']=(be(conn_per_km=conn_per_km*1.3), be(conn_per_km=3850))
torn['Electricity 25 → 46 baisa/kWh']=(be(tariff=0.046), be(tariff=0.025))
torn['Discount rate 4–8%']=(be(r=0.04), be(r=0.08))
torn['Road cable cost ±30%']=(be(road_cable=road_cable*1.3), be(road_cable=road_cable*0.7))
co2_factor=0.49; co2=E_grid*co2_factor
out=dict(A=A,occ=occ,E_lamp_dim=E_lamp_dim,E_lamp_nodim=E_lamp_nodim,saving=saving,ann_saving=ann_saving,E_sb=E_sb,E_load_dim=E_load_dim,E_load_nodim=E_load_nodim,
 derate=derate,k_temp=k_temp,E_pv=E_pv,PSH=PSH,Ppv_min=Ppv_min,Cbat_req=Cbat_req,Ah_req=Cbat_req/A['V'],Cbat=Cbat,usable=usable,aut_dim=aut_dim,aut_nodim=aut_nodim,aut120=aut120,recover_days=recover_days,
 peak=peak,lux=lux,lux_dim=lux*A['dim'],pwm25=pwm25,pwm70=pwm70,mppt=mppt,gain25=mppt/pwm25-1,gain70=mppt/pwm70-1,temp_loss=temp_loss,Tc_peak=Tc_peak,Tc_summer=Tc_summer,temp_loss_summer=temp_loss_summer,
 solar_items=solar_items,solar_capex=solar_capex,grid_annual=grid_annual,E_grid=E_grid,lcc_solar=lcc_solar(),lcc_grid0=lcc_grid(0),lcc_urban=lcc_grid(0,True),scen=scen,Lbe=Lbe,torn=torn,co2=co2,
 min_soc_dim=min(soc_dim),min_soc_nodim=min(soc_nodim),LR150=LR150,LR120=LR120,LR150_nodim=LR150_nodim,monthly=monthly)
for k,v in out.items():
    if k in ('A','solar_items','monthly'): continue
    print(k, round(v,3) if isinstance(v,float) else v)
