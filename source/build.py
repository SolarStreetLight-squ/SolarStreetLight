import json, math, re, sys
G={}
exec(open('/mnt/project-files/presentation/source/model.py').read().replace("for k,v in out.items():","for k,v in []:"), G)
o=G['out']; A=o['A']; lamp_dim=G['lamp_dim']; lamp_nodim=G['lamp_nodim']; soc_dim=G['soc_dim']; soc_nodim=G['soc_nodim']; pv=G['pv']
R={}
f0=lambda x: f"{x:.0f}"; f1=lambda x: f"{x:.1f}"
R['TEMP_LOSS']=f0(o['temp_loss']*100)
R['AUT_DIM']=f1(o['aut_dim']); R['AUT_NODIM']=f1(o['aut_nodim']); R['SAVING']=f1(o['ann_saving']*100); R['SAVING_DEC']=f1(o['saving']*100); R['LUX']=f1(o['lux']); R['PSH']=f"{o['PSH']:.2f}"
R['LUX_DIM']=f"{o['lux_dim']:.1f}"
R['TC_SUMMER']=f0(o['Tc_summer']); R['TL_SUMMER']=f0(o['temp_loss_summer']*100); R['TC_PEAK']=f0(o['Tc_peak']); R['AUT120']=f1(o['aut120'])
R['E_LOAD_ETA']=f0(o['E_load_dim']/A['eta_dis']); R['K_TEMP']=f"{o['k_temp']:.2f}"
LR=o['LR150']; R['LR_N']=f"{LR['nights']:,}"; R['LR_SHORT']=str(LR['short_nights']); R['LR_PCT']=f"{100*(1-LR['short_nights']/LR['nights']):.1f}"
R['GAIN70']=f0(o['gain70']*100); R['GAIN25']=f0(o['gain25']*100)
R['E_LAMP_DIM']=f0(o['E_lamp_dim']); R['E_LOAD_DIM']=f0(o['E_load_dim']); R['CBAT_REQ']=f"{o['Cbat_req']:,.0f}"; R['AH_REQ']=f0(o['Ah_req'])
R['DERATE']=f"{o['derate']:.2f}"; R['PPV_MIN']=f0(o['Ppv_min']); R['RECOVER']=f1(o['recover_days'])
R['MIN_SOC_DIM']=f0(o['min_soc_dim']*100); R['MIN_SOC_NODIM']=f0(o['min_soc_nodim']*100); R['E_PV']=f0(o['E_pv']); R['OCC']=f0(o['occ']*100)
R['SAVE_W']=f1(380*o['ann_saving']); R['SOLAR_CAPEX']=f0(o['solar_capex']); R['LBE_M']=f"{round(o['Lbe']*1000,-1):.0f}"
R['CO2']=f0(o['co2']); R['E_GRID']=f0(o['E_grid'])

def P(pts): return "M"+" L".join(f"{x:.1f} {y:.1f}" for x,y in pts)
def grid_axes(x0,y0,x1,y1,yt,ylab,xt,xlab,ymin,ymax,xmin,xmax,unit=""):
    s=[]
    for v in yt:
        y=y1-(v-ymin)/(ymax-ymin)*(y1-y0)
        s.append(f'<line class="grid" x1="{x0}" x2="{x1}" y1="{y:.1f}" y2="{y:.1f}"/><text class="axl" x="{x0-8}" y="{y+4:.1f}" text-anchor="end">{ylab(v)}</text>')
    for v in xt:
        x=x0+(v-xmin)/(xmax-xmin)*(x1-x0)
        s.append(f'<text class="axl" x="{x:.1f}" y="{y1+20}" text-anchor="middle">{xlab(v)}</text>')
    s.append(f'<line class="ax" x1="{x0}" x2="{x1}" y1="{y1}" y2="{y1}"/>')
    return "".join(s)

# ---- slide 2
x0,y0,x1,y1=50,30,670,400
traffic=[92,85,72,55,38,22,12,7,5,5,8,18,40]
X=lambda i: x0+i/12*(x1-x0); Y=lambda v: y1-v/100*(y1-y0)
R['P2_GRID']=grid_axes(x0,y0,x1,y1,[0,25,50,75,100],lambda v:f"{v}%",range(0,13,2),lambda i:f"{(18+i)%24:02d}:00",0,100,0,12)
lamp=[(X(i),Y(100)) for i in range(13)]
# smooth traffic using catmull-rom -> cubic
pts=[(X(i),Y(v)) for i,v in enumerate(traffic)]
def smooth(pts):
    d=f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(len(pts)-1):
        p0=pts[i-1] if i>0 else pts[i]; p1=pts[i]; p2=pts[i+1]; p3=pts[i+2] if i+2<len(pts) else p2
        c1=(p1[0]+(p2[0]-p0[0])/6,p1[1]+(p2[1]-p0[1])/6); c2=(p2[0]-(p3[0]-p1[0])/6,p2[1]-(p3[1]-p1[1])/6)
        d+=f" C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}"
    return d
R['P2_LAMP']=P(lamp); R['P2_TRAFFIC']=smooth(pts)
R['P2_WASTE']=smooth(pts)+f" L{X(12):.1f} {Y(100):.1f} L{X(0):.1f} {Y(100):.1f} Z"
R['P2_LAMPY']=f"{Y(100):.1f}"

# ---- slide 3 objectives
objs=[("i-people","Identify needs and requirements",""),("i-therm","Size PV and battery for heat and dust","y"),("i-bolt","Cut lamp energy ≥ 30 % with dimming",""),("i-wifi","Report status remotely","y"),("i-scale","Check cost, ethics and standards","")]
s=""
for i,(ic,t,c) in enumerate(objs):
    s+=f'''<div class="rise" style="--d:{.15+i*.15:.2f}s;width:230px;text-align:center;display:flex;flex-direction:column;align-items:center">
 <div style="position:relative"><div class="icb {c}" style="width:76px;height:76px;border-radius:50%;background:#0f2a43"><svg class="ic" style="width:34px;height:34px"><use href="#{ic}"/></svg></div>
 <div style="position:absolute;right:-6px;top:-6px;width:26px;height:26px;border-radius:50%;background:{'#f6c945' if c else '#2dd4bf'};color:#06231f;font-weight:800;font-size:14px;display:flex;align-items:center;justify-content:center">{i+1}</div></div>
 <div style="font-size:17px;font-weight:650;margin-top:14px;line-height:1.3">{t}</div></div>'''
R['OBJ']=s

# ---- slide 4 charts
def mini(kind):
    x0,y0,x1,y1=46,14,405,225
    if kind=='pv':
        g=grid_axes(x0,y0,x1,y1,[70,80,90,100],lambda v:f"{v}%",[25,40,55,70,80],lambda v:f"{v}°C",70,102,25,80)
        X=lambda t:x0+(t-25)/55*(x1-x0); Y=lambda v:y1-(v-70)/32*(y1-y0)
        gm=-A['gamma']
        line=[(X(t),Y(100*(1-gm*(t-25)))) for t in (25,80)]
        ts,tp=o['Tc_summer'],o['Tc_peak']
        sx,sy=X(ts),Y(100*(1-gm*(ts-25))); px,py=X(tp),Y(100*(1-gm*(tp-25)))
        return g+f'<path d="{P(line)}" class="draw" pathLength="1" fill="none" stroke="#f6c945" stroke-width="3"/><g class="fade" style="--d:1.6s"><circle cx="{sx:.1f}" cy="{sy:.1f}" r="6" fill="#f6c945"/><text x="{sx-10:.1f}" y="{sy+22:.1f}" text-anchor="end" fill="#f6c945" font-size="13" font-weight="700">summer avg −{R["TL_SUMMER"]} %</text><circle cx="{px:.1f}" cy="{py:.1f}" r="6" fill="#f2648f"/><text x="{px+4:.1f}" y="{py+26:.1f}" text-anchor="end" fill="#f2648f" font-size="13" font-weight="700">peak −{R["TEMP_LOSS"]} %</text></g><text x="{x1}" y="{y1+38}" text-anchor="end" class="axl">cell temperature</text><text x="{x0}" y="{y0-2}" class="axl">power vs rating</text>'
    if kind=='dust':
        g=grid_axes(x0,y0,x1,y1,[60,70,80,90,100],lambda v:f"{v}%",[0,1,2,3,4,5],lambda v:f"wk {v}",58,102,0,5)
        X=lambda t:x0+t/5*(x1-x0); Y=lambda v:y1-(v-58)/44*(y1-y0)
        meas=[(0,100),(1,95.2),(3,81.9),(5,61.9)]
        pts=[(X(a),Y(b)) for a,b in meas]
        dots="".join(f'<circle cx="{X(a):.1f}" cy="{Y(b):.1f}" r="5" fill="#2dd4bf"/><text x="{X(a)+(8 if a<5 else -14):.1f}" y="{Y(b)-(8 if a<5 else -4):.1f}" text-anchor="{'start' if a<5 else 'end'}" fill="#e9f1f8" font-size="12.5" font-weight="700">{"" if a==0 else f"−{100-b:.1f} %"}</text>' for a,b in meas)
        return g+f'<rect x="{x0}" y="{y0}" width="{X(3)-x0:.1f}" height="{y1-y0}" fill="rgba(246,201,69,.07)"/><text x="{(x0+X(3))/2:.1f}" y="{y1-10}" text-anchor="middle" fill="#f6c945" font-size="12.5">clean every 3 weeks → ≈ 8 % avg</text><path d="{P(pts)}" class="draw" pathLength="1" fill="none" stroke="#2dd4bf" stroke-width="3"/><g class="fade" style="--d:1.4s">{dots}</g><text x="{x1}" y="{y1+38}" text-anchor="end" class="axl">weeks since cleaning</text><text x="{x0}" y="{y0-2}" class="axl">power at noon, measured [5]</text>'
    if kind=='bat':
        X=lambda t:20+t/70*(395-20)
        s_=''.join(f'<line class="grid" x1="{X(t):.1f}" x2="{X(t):.1f}" y1="20" y2="200"/><text class="axl" x="{X(t):.1f}" y="222" text-anchor="middle">{t}°C</text>' for t in range(0,71,10))
        bands=[("LiFePO4 charging allowed [7]",5,50,"#4ade80",30),("LiFePO4 discharge allowed [7]",-20,50,"#2dd4bf",78),("Muscat air, June day [5]",32,42,"#f6c945",126),("Sealed box in sun: hotter",42,60,"#f2648f",162)]
        s_+=f'<line x1="{X(50):.1f}" x2="{X(50):.1f}" y1="14" y2="200" stroke="#f2648f" stroke-width="2" stroke-dasharray="5 4"/><text x="{X(50)+4:.1f}" y="14" fill="#f2648f" font-size="12" font-weight="700">50 °C limit</text>'
        for i,(nm,a,b,c,y) in enumerate(bands):
            a2=max(a,0); s_+=f'<rect class="gx" style="--d:{.3+i*.2:.1f}s" x="{X(a2):.1f}" y="{y}" width="{X(b)-X(a2):.1f}" height="22" rx="5" fill="{c}" fill-opacity="{.35 if i<3 else .25}" stroke="{c}"/><text x="{X(a2)+6:.1f}" y="{y-5}" paint-order="stroke" stroke="#13263a" stroke-width="5" fill="{c}" font-size="12.5" font-weight="700">{nm}</text>'
        return s_+f'<text x="395" y="250" text-anchor="end" class="axl">temperature</text>'
R['P4_PV']=mini('pv'); R['P4_DUST']=mini('dust'); R['P4_BAT']=mini('bat')

# ---- slide 5
sh=[("i-walk","Road users","drivers, cyclists, pedestrians","#2dd4bf"),("i-gov","Municipality / road authority","owns, installs and pays","#f6c945"),("i-wrench","Maintenance crews","repair lights at remote sites","#60a5fa"),("i-home","Rural communities","live far from the grid","#4ade80"),("i-leaf","Environmental and energy bodies","oversee the move from fossil fuel","#f2648f")]
nd=[("Steady light dusk to dawn, no outages"),("Low installation and running cost"),("Remote status of panel, battery, lamp; durable parts"),("Lighting without grid extension; no glare"),("Less fossil fuel and emissions; standards met")]
links=[(0,0),(1,1),(1,4),(2,2),(3,3),(3,0),(4,4)]
yc=lambda i: 20+i*104+44
lines=""
for k,(a,b) in enumerate(links):
    y1_,y2_=yc(a),yc(b); c=sh[a][3]
    lines+=f'<path d="M430 {y1_} C 565 {y1_}, 565 {y2_}, 700 {y2_}" fill="none" stroke="{c}" stroke-opacity=".6" stroke-width="2" class="draw" pathLength="1" style="--d:{.4+k*.1:.1f}s"/><circle cx="700" cy="{y2_}" r="4" fill="{c}"/>'
R['S5_LINES']=lines
cards=""
for i,(ic,t,sub,c) in enumerate(sh):
    cards+=f'<div class="card rise" style="--d:{.05+i*.08:.2f}s;position:absolute;left:0;top:{20+i*104}px;width:430px;height:88px;padding:12px 16px;display:flex;gap:14px;align-items:center"><div class="icb" style="color:{c};border-color:{c}66;background:{c}1f"><svg class="ic"><use href="#{ic}"/></svg></div><div><div style="font-weight:700;font-size:17px">{t}</div><div class="t-m" style="font-size:14px">{sub}</div></div></div>'
for i,t in enumerate(nd):
    cards+=f'<div class="card rise" style="--d:{.6+i*.1:.2f}s;position:absolute;left:700px;top:{20+i*104}px;width:470px;height:88px;padding:12px 18px;display:flex;align-items:center;font-size:16.5px;background:rgba(30,62,92,.7)">{t}</div>'
R['S5_CARDS']=cards

# ---- slide 6 FR
frs=[("FR-01","i-sun","Run on a solar panel and battery only","H","Rural communities","Disconnect all mains; run 72 h"),
     ("FR-02","i-bat","Charge the battery with overcharge and deep-discharge protection","H","Maintenance crews","Drive voltage to limits; check cut-off"),
     ("FR-03","i-moon","Switch on at dusk and off at dawn","H","Road users","Shade the panel; log switching times"),
     ("FR-04","i-radar","Dim when no one is near and brighten on detection","H","Municipality","Walk and drive tests at set distances"),
     ("FR-05","i-wifi","Send its status to a remote display","M","Maintenance crews","Check dashboard updates every 15 min")]
s=""
for i,(id_,ic,t,p,src,test) in enumerate(frs):
    s+=f'''<div class="card rise" style="--d:{.1+i*.12:.2f}s;height:470px;padding:22px 20px;display:flex;flex-direction:column">
 <div style="display:flex;justify-content:space-between;align-items:center"><span style="font-size:22px;font-weight:800" class="t-teal">{id_}</span><span class="chip {'pill-h' if p=='H' else 'pill-m'}">{p}</span></div>
 <div class="icb" style="margin-top:18px;width:58px;height:58px"><svg class="ic" style="width:30px;height:30px"><use href="#{ic}"/></svg></div>
 <div style="font-size:20px;font-weight:650;margin-top:20px;line-height:1.35">{t}</div>
 <div style="margin-top:auto;border-top:1px solid var(--line);padding-top:12px">
  <div class="t-m" style="font-size:12.5px;letter-spacing:.08em;text-transform:uppercase">Source</div><div style="font-size:15px">{src}</div>
  <div class="t-m" style="font-size:12.5px;letter-spacing:.08em;text-transform:uppercase;margin-top:8px">Test</div><div style="font-size:15px;color:#c6d5e3">{test}</div></div></div>'''
R['FR_CARDS']=s

# ---- slide 7 NFR
nfrs=[("NFR-01","Reliability","≥ 3","nights","Battery supplies the lamp for 3 nights without sun","H",f"{R['AUT_DIM']} nights (Dec)",o['aut_dim']/3,"i-bat"),
      ("NFR-02","Energy efficiency","≥ 30","%","Dimming cuts lamp energy vs constant full brightness","H",f"{R['SAVING']} %/yr · Dec {R['SAVING_DEC']} %",o['ann_saving']/0.30,"i-bolt"),
      ("NFR-03","Safety / compliance","≥ 5","lux","Average road illuminance at full brightness","M",f"≈ {R['LUX']} lux (P4 class)",o['lux']/5,"i-sun"),
      ("NFR-04","Durability","IP65","· 50 °C","Enclosure rating and maximum ambient temperature","M","IP65, parts ≥ 60 °C",None,"i-shield")]
s=""
for i,(id_,cat,big,unit,t,p,our,ratio,ic) in enumerate(nfrs):
    bar=""
    if ratio:
        w=min(1,1/ max(ratio,1e-9))*100
        bar=f'<div style="margin-top:10px;height:10px;border-radius:5px;background:rgba(255,255,255,.07);position:relative"><div class="gx" style="--d:{.6+i*.15:.2f}s;position:absolute;left:0;top:0;bottom:0;width:100%;border-radius:5px;background:linear-gradient(90deg,#2dd4bf,#4ade80)"></div><div style="position:absolute;left:{w:.0f}%;top:-5px;bottom:-5px;width:3px;background:#f6c945"></div></div><div class="t-m" style="font-size:12px;margin-top:4px">yellow mark = target</div>'
    tc=''
    s+=f'''<div class="card rise" style="--d:{.1+i*.12:.2f}s;height:520px;padding:22px 22px;display:flex;flex-direction:column">
 <div style="display:flex;justify-content:space-between;align-items:center"><span style="font-size:20px;font-weight:800" class="t-teal">{id_}</span><span class="chip {'pill-h' if p=='H' else 'pill-m'}">{p}</span></div>
 <div style="display:flex;gap:10px;align-items:center;margin-top:16px" class="t-m"><svg class="ic"><use href="#{ic}"/></svg><span style="font-size:15px">{cat}</span></div>
 <div style="margin-top:14px"><span style="font-size:64px;font-weight:850;letter-spacing:-.02em" class="t-y">{big}</span> <span style="font-size:22px;font-weight:700" class="t-y">{unit}</span></div>
 <div style="font-size:16.5px;color:#c6d5e3;margin-top:8px;line-height:1.4">{t}</div>
 <div style="margin-top:auto;border-top:1px solid var(--line);padding-top:14px">
  <div class="t-m" style="font-size:12.5px;letter-spacing:.08em;text-transform:uppercase">Our design</div>
  <div style="display:flex;gap:8px;align-items:center;margin-top:4px"><svg class="ic t-g"><use href="#i-check"/></svg><span style="font-size:19px;font-weight:700" class="t-g">{our}</span>{tc}</div>{bar}</div></div>'''
R['NFR_CARDS']=s

# ---- slide 9 decision matrix
crit=[("Night-time reliability",.25),("Energy efficiency",.20),("Cost in rural areas",.20),("Maintenance effort",.15),("Sustainability",.10),("Ease of implementation",.10)]
SC=[[5,3,4],[2,3,5],[1,4,3],[3,3,5],[1,4,5],[5,4,3]]
wt=[c[1] for c in crit]; we=[1/6]*6
tot=lambda w:[sum(SC[i][j]*w[i] for i in range(6)) for j in range(3)]
T=tot(wt)
rows=""
for i,(c,w) in enumerate(crit):
    cells="".join(f'<td style="background:rgba(45,212,191,{.10+SC[i][j]*.12:.2f});border-radius:8px;text-align:center;font-weight:750;font-size:18px;height:54px;width:84px">{SC[i][j]}</td>' for j in range(3))
    rows+=f'<tr><td style="font-size:16px">{c}</td><td class="wv" style="text-align:center;color:var(--yellow);font-weight:700">{w:.2f}</td>{cells}</tr>'
R['DM_ROWS']=rows
R['DM_TOT']="".join(f'<td id="dmt{j}" class="dmt{" win" if T[j]==max(T) else ""}">{T[j]:.2f}</td>' for j in range(3))
R['W_TEAM']=json.dumps(wt); R['W_EQ']=json.dumps(we); R['DM_SC']=json.dumps(SC); R['DM_C']=f"{T[2]:.2f}"
cons=[("A · Grid-tied LED with timer","Mains cable, fixed on/off times",'<rect x="4" y="30" width="60" height="40" rx="8" fill="none" stroke="#94abc0" stroke-width="1.6"/><text x="34" y="55" text-anchor="middle" fill="#94abc0" font-size="12">Grid</text><path d="M66 50h40" stroke="#94abc0" stroke-width="1.6" stroke-dasharray="4 3"/><use href="#i-clock" x="108" y="36" width="28" height="28" stroke="#94abc0" fill="none" stroke-width="1.8"/><path d="M140 50h20" stroke="#94abc0" stroke-width="1.6"/><use href="#i-lamp" x="160" y="34" width="32" height="32" stroke="#94abc0" fill="none" stroke-width="1.8"/>'),
      ("B · Solar, fixed dimming","Dims by the clock, no sensing",'<use href="#i-panel" x="4" y="32" width="34" height="34" stroke="#94abc0" fill="none" stroke-width="1.8"/><path d="M42 50h22" stroke="#94abc0" stroke-width="1.6"/><use href="#i-bat" x="66" y="34" width="32" height="32" stroke="#94abc0" fill="none" stroke-width="1.8"/><path d="M100 50h12" stroke="#94abc0" stroke-width="1.6"/><use href="#i-clock" x="114" y="36" width="28" height="28" stroke="#94abc0" fill="none" stroke-width="1.8"/><path d="M144 50h14" stroke="#94abc0" stroke-width="1.6"/><use href="#i-lamp" x="160" y="34" width="32" height="32" stroke="#94abc0" fill="none" stroke-width="1.8"/>'),
      ("C · Solar, smart dimming + monitoring","Radar dimming, MPPT, remote status",'<use href="#i-panel" x="4" y="32" width="34" height="34" stroke="#2dd4bf" fill="none" stroke-width="1.8"/><path d="M42 50h22" stroke="#2dd4bf" stroke-width="1.6"/><use href="#i-bat" x="66" y="34" width="32" height="32" stroke="#2dd4bf" fill="none" stroke-width="1.8"/><path d="M100 50h12" stroke="#2dd4bf" stroke-width="1.6"/><use href="#i-radar" x="114" y="36" width="28" height="28" stroke="#2dd4bf" fill="none" stroke-width="1.8"/><path d="M144 50h14" stroke="#2dd4bf" stroke-width="1.6"/><use href="#i-lamp" x="160" y="34" width="32" height="32" stroke="#f6c945" fill="none" stroke-width="1.8"/><use href="#i-wifi" x="168" y="4" width="22" height="22" stroke="#2dd4bf" fill="none" stroke-width="1.8"/>')]
s=""
for j,(t,sub,svg) in enumerate(cons):
    win=T[j]==max(T)
    s+=f'''<div class="card rise" style="--d:{.2+j*.15:.2f}s;height:170px;padding:16px 20px;display:flex;gap:18px;align-items:center;{'border-color:rgba(246,201,69,.7);background:rgba(246,201,69,.06)' if win else ''}">
 <svg width="200" height="100" viewBox="0 0 200 100">{svg}</svg>
 <div style="flex:1"><div style="font-size:19px;font-weight:750">{t}</div><div class="t-m" style="font-size:14px">{sub}</div>
 <svg width="250" height="14" viewBox="0 0 250 14" style="margin-top:12px"><rect width="240" height="12" rx="6" fill="rgba(255,255,255,.07)"/><rect id="dmb{j}" class="gx" style="--d:{.5+j*.15:.2f}s" width="{T[j]/5*240:.1f}" height="12" rx="6" fill="{'#f6c945' if win else '#2dd4bf'}"/></svg>
 <div id="dmv{j}" style="font-size:30px;font-weight:850;margin-top:4px" class="{'t-y' if win else ''}">{T[j]:.2f}</div></div></div>'''
R['DM_CONCEPTS']=s

# ---- slide 10 boxes (svg)
def box(x,y,w,h,title,sub,col,ic,tag=None):
    t=f'<g class="fade" style="--d:{.1:.1f}s"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#12304a" stroke="{col}" stroke-opacity=".7" stroke-width="1.6"/>'
    t+=f'<use href="#{ic}" x="{x+14}" y="{y+h/2-14}" width="28" height="28" stroke="{col}" fill="none" stroke-width="1.8"/>'
    if tag: t+=f'<text x="{x+56}" y="{y+26}" fill="{col}" font-size="12.5" font-weight="800" letter-spacing="1">{tag}</text>'
    ty=y+(46 if tag else h/2-2)
    t+=f'<text x="{x+56}" y="{ty}" fill="#e9f1f8" font-size="16.5" font-weight="700">{title}</text><text x="{x+56}" y="{ty+20}" fill="#94abc0" font-size="13">{sub}</text></g>'
    return t
b=""
b+=box(2,40,250,92,"Sunlight","irradiance on panel","#f6c945","i-sun")
b+=box(2,190,250,92,"Darkness level","dusk and dawn","#60a5fa","i-moon")
b+=box(2,305,250,92,"Motion on road","cars, people","#2dd4bf","i-walk")
b+=box(350,40,330,94,"Generate energy","capture sunlight, convert · 200 Wp + MPPT","#f6c945","i-panel","F-01")
b+=box(750,40,330,94,"Store energy","charge battery, supply at night · LiFePO4","#f6c945","i-bat","F-02")
b+=box(350,190,330,94,"Control lighting","sense daylight, switch LED","#60a5fa","i-moon","F-03")
b+=box(750,190,330,94,"Detect movement","sense motion, brighten LED · radar","#2dd4bf","i-radar","F-04")
b+=box(550,358,330,94,"Monitor system","measure status, send data · LoRa","#4ade80","i-wifi","F-05")
b+=box(1190,190,252,92,"Road illumination","30–100 %, ≥ 5 lux","#f6c945","i-lamp")
b+=box(1190,354,252,64,"Status to dashboard","SOC, PV, lamp","#4ade80","i-gauge")
b+=box(1190,424,252,60,"Fault alerts","to maintenance","#f2648f","i-alert")
R['S10_BOXES']=b

# ---- slide 11 flow
def node(cx,y,w,h,txt,col="#8fb3cf",kind="box",sub=None,d=0):
    if kind=="dia":
        s=f'<polygon points="{cx},{y} {cx+w/2},{y+h/2} {cx},{y+h} {cx-w/2},{y+h/2}" fill="#12304a" stroke="{col}" stroke-width="1.6"/>'
    else:
        rx=h/2 if kind=="pill" else 9
        s=f'<rect x="{cx-w/2}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="#12304a" stroke="{col}" stroke-width="1.6"/>'
    ty=y+h/2+5 if not sub else y+h/2-3
    s+=f'<text x="{cx}" y="{ty}" text-anchor="middle" fill="#e9f1f8" font-size="14.5" font-weight="650">{txt}</text>'
    if sub: s+=f'<text x="{cx}" y="{ty+17}" text-anchor="middle" fill="#94abc0" font-size="12">{sub}</text>'
    return f'<g class="fade" style="--d:{d:.2f}s">{s}</g>'
cx=230; F='<defs><marker id="af" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#8fb3cf"/></marker></defs>'
ys=[8,70,140,206,276,344,410,480]
F+=node(cx,ys[0],250,40,"Day: charge battery (MPPT)","#f6c945","pill",d=.1)
F+=node(cx,ys[1],250,52,"Dusk? (panel V low)","#60a5fa","dia",d=.2)
F+=node(cx,ys[2],250,48,"Read battery charge (SOC)",sub=None,d=.3)
F+=node(cx,ys[3],250,52,"SOC < 25 %?","#f2648f","dia",d=.4)
F+=node(cx,ys[4],270,50,"Set level by time of night","#f6c945",sub="100 % busy hours · 30 % idle late",d=.5)
F+=node(cx,ys[5],250,52,"Motion detected?","#2dd4bf","dia",d=.6)
F+=node(cx,ys[6],250,46,"Every 15 min: send status","#4ade80",d=.7)
F+=node(cx,ys[7],250,52,"Dawn?","#60a5fa","dia",d=.8)
# side boxes
F+=node(530,ys[3]+1,210,50,"Low-energy mode","#f2648f",sub="idle 20 %, full 70 % (never off)",d=.9)
F+=node(530,ys[5]+1,210,50,"Brighten to 100 %","#2dd4bf",sub="hold 2 min after last detection",d=1.0)
F+=node(530,ys[7]+1,210,50,"Lamp off","#94abc0",d=1.1)
ar='stroke="#8fb3cf" stroke-width="1.6" fill="none" marker-end="url(#af)"'
paths=[f"M{cx} {ys[0]+40}V{ys[1]-2}",f"M{cx} {ys[1]+52}V{ys[2]-2}",f"M{cx} {ys[2]+48}V{ys[3]-2}",f"M{cx} {ys[3]+52}V{ys[4]-2}",f"M{cx} {ys[4]+50}V{ys[5]-2}",f"M{cx} {ys[5]+52}V{ys[6]-2}",f"M{cx} {ys[6]+46}V{ys[7]-2}",
       f"M{cx+125} {ys[3]+26}H{423}", f"M{cx+125} {ys[5]+26}H{423}", f"M{cx+125} {ys[7]+26}H{423}",
       f"M530 {ys[3]+51}V{ys[4]+25}H{cx+137}",
       f"M530 {ys[5]+51}V{ys[6]-12}H{cx+20}V{ys[6]-2}",
       f"M{cx-125} {ys[7]+26}H40V{ys[5]+26}H{cx-127}",
       f"M{cx-125} {ys[1]+26}H70V{ys[0]+20}H{cx-127}",
       f"M635 {ys[7]+26}H650V{ys[0]+20}H{cx+127}"]
for p in paths: F+=f'<path d="{p}" {ar}/>'
lab=lambda x,y,t: f'<text x="{x}" y="{y}" fill="#94abc0" font-size="12">{t}</text>'
F+=lab(cx+8,ys[2]-6,"yes")+lab(cx+130,ys[3]+20,"yes")+lab(cx+8,ys[4]-6,"no")+lab(cx+130,ys[5]+20,"yes")+lab(cx+8,ys[6]-6,"no")+lab(cx+130,ys[7]+20,"yes")+lab(44,ys[7]+18,"no")+lab(74,ys[1]+18,"no")
R['S11_FLOW']=F
# chart 22:00-01:00
seg=lamp_dim[22*60:24*60]+lamp_dim[0:60]
x0,y0,x1,y1=46,16,668,270
X=lambda m:x0+m/180*(x1-x0); Y=lambda v:y1-v*(y1-y0)
g=grid_axes(x0,y0,x1,y1,[0,.3,.5,1],lambda v:f"{v*100:.0f}%",[0,60,120,180],lambda m:f"{(22+m//60)%24:02d}:00",0,1,0,180)
d=f"M{X(0):.1f} {Y(seg[0]):.1f}"
for m in range(1,180):
    if seg[m]!=seg[m-1]: d+=f" H{X(m):.1f} V{Y(seg[m]):.1f}"
d+=f" H{X(180):.1f}"
area=d+f" V{y1} H{x0} Z"
dots="".join(f'<circle cx="{X(m)+1:.1f}" cy="{y1-10}" r="4.5" fill="#2dd4bf"/>' for m in range(180) if seg[m]==1 and (m==0 or seg[m-1]!=1))
R['S11_CHART']=g+f'<path d="{area}" fill="rgba(246,201,69,.16)" class="fade" style="--d:1.2s"/><path d="{d}" class="draw" pathLength="1" fill="none" stroke="#f6c945" stroke-width="2.6"/><g class="fade" style="--d:1.4s">{dots}</g><line x1="{x0}" x2="{x1}" y1="{Y(.3):.1f}" y2="{Y(.3):.1f}" stroke="#94abc0" stroke-dasharray="4 4" stroke-width="1"/>'

# ---- slide 12
def hb(y,label,val,col,maxw=420,x=150,sub=""):
    return f'<text x="{x-10}" y="{y+14}" text-anchor="end" fill="#c6d5e3" font-size="14">{label}</text><rect x="{x}" y="{y}" width="{maxw}" height="20" rx="5" fill="rgba(255,255,255,.06)"/><rect class="gx" x="{x}" y="{y}" width="{maxw*val:.1f}" height="20" rx="5" fill="{col}"/><text x="{x+maxw*val+8:.1f}" y="{y+15}" fill="#e9f1f8" font-size="14" font-weight="700">{sub}</text>'
s='<text x="0" y="14" fill="#94abc0" font-size="13">Panel at 25 °C</text>'
s+=hb(22,"PWM",o['pwm25'],"#f2648f",sub=f"{o['pwm25']*100:.0f} %")+hb(48,"MPPT",o['mppt'],"#4ade80",sub="96 %")
s+='<text x="0" y="94" fill="#94abc0" font-size="13">Panel cell at 70 °C</text>'
s+=hb(102,"PWM",o['pwm70'],"#f2648f",sub=f"{o['pwm70']*100:.0f} %")+hb(128,"MPPT",o['mppt'],"#4ade80",sub="96 %")
R['S12_MPPT']=s
s='<text x="0" y="14" fill="#94abc0" font-size="13">Cycles at 80 % depth of discharge [7][8]</text>'
s+=hb(22,"Gel lead-acid",500/5000,"#f2648f",sub="500")+hb(48,"LiFePO4",2500/5000,"#4ade80",sub="2,500")
s+='<text x="0" y="94" fill="#94abc0" font-size="13">Cycles at 50 % depth of discharge [7][8]</text>'
s+=hb(102,"Gel lead-acid",750/5000,"#f2648f",sub="750")+hb(128,"LiFePO4",1.0,"#4ade80",sub="5,000")
R['S12_BAT']=s

# ---- slide 13 bars
x0,y0,x1,y1=70,20,720,360
Ymax=900; Y=lambda v:y1-v/Ymax*(y1-y0); H=lambda v:v/Ymax*(y1-y0)
g=grid_axes(x0,y0,x1,y1,[0,150,300,450,600,750,900],lambda v:f"{v}",[],lambda v:"",0,900,0,1)
full_part=sum(lamp_dim[m] for m in range(1440) if G['is_night'](m) and not G['in_dim_window'](m))/60*A['P_lamp']
dim_part=o['E_lamp_dim']-full_part
bars=[("Load, no dimming",[(o['E_lamp_nodim'],"#f2648f","lamp 100 %"),(24,"#94abc0","")]),
      ("Load, smart dimming",[(full_part,"#f6c945","busy hours"),(dim_part,"#2dd4bf","late night"),(24,"#94abc0","")]),
      ("Solar yield, December",[(o['E_pv'],"#4ade80","into battery")])]
s=g; bw=150
for i,(lab_,stk) in enumerate(bars):
    bx=x0+50+i*215; acc=0
    for v,c,nm in stk:
        s+=f'<rect class="gy" style="--d:{.3+i*.25:.2f}s" x="{bx}" y="{Y(acc+v):.1f}" width="{bw}" height="{H(v):.1f}" fill="{c}" fill-opacity=".85"/>'
        if H(v)>34: s+=f'<text x="{bx+bw/2}" y="{Y(acc+v/2)-2:.1f}" text-anchor="middle" fill="#06231f" font-size="13" font-weight="700" class="fade" style="--d:1.2s">{nm}</text><text x="{bx+bw/2}" y="{Y(acc+v/2)+14:.1f}" text-anchor="middle" fill="#06231f" font-size="13" class="fade" style="--d:1.2s">{v:.0f} Wh</text>'
        acc+=v
    s+=f'<text x="{bx+bw/2}" y="{Y(acc)-10:.1f}" text-anchor="middle" fill="#e9f1f8" font-size="18" font-weight="800">{acc:.0f}</text>'
    s+=f'<text x="{bx+bw/2}" y="{y1+22}" text-anchor="middle" fill="#c6d5e3" font-size="14">{lab_}</text>'
R['S13_BARS']=s

# ---- slide 14 chart
x0,x1=64,930; ya0,ya1=24,280; yb0,yb1=330,460
X=lambda h:x0+h/24*(x1-x0)
s=""
for a,bb in [(0,A['sunrise']),(A['sunset'],24)]:
    s+=f'<rect x="{X(a):.1f}" y="{ya0}" width="{X(bb)-X(a):.1f}" height="{yb1-ya0}" fill="rgba(5,12,24,.45)"/>'
s+=f'<text x="{X(3):.1f}" y="{ya0-8}" text-anchor="middle" fill="#94abc0" font-size="12.5">night</text><text x="{X(21):.1f}" y="{ya0-8}" text-anchor="middle" fill="#94abc0" font-size="12.5">night</text>'
Ya=lambda v:ya1-(v-50)/50*(ya1-ya0)
for v in [50,60,70,80,90,100]:
    s+=f'<line class="grid" x1="{x0}" x2="{x1}" y1="{Ya(v):.1f}" y2="{Ya(v):.1f}"/><text class="axl" x="{x0-8}" y="{Ya(v)+4:.1f}" text-anchor="end">{v}%</text>'
s+=f'<text x="{x0-50}" y="{(ya0+ya1)/2}" fill="#94abc0" font-size="13" transform="rotate(-90 {x0-50} {(ya0+ya1)/2})" text-anchor="middle">battery charge</text>'
# pv area scaled to top panel (0..peak -> bottom..60% of panel)
pk=o['peak']; Yp=lambda p: ya1-p/pk*(ya1-ya0)*0.55
pvp=f"M{X(6):.1f} {ya1}"+"".join(f" L{X(m/60):.1f} {Yp(pv(m)):.1f}" for m in range(360,1081,10))+f" L{X(18):.1f} {ya1} Z"
s+=f'<path d="{pvp}" fill="rgba(246,201,69,.18)" class="fade" style="--d:.2s"/><text x="{X(12):.1f}" y="{Yp(pk)-6:.1f}" text-anchor="middle" fill="#f6c945" font-size="12.5" class="fade">solar input (peak {pk:.0f} W)</text>'
def ser(arr,Yf,step=5): return "M"+" L".join(f"{X(m/60):.1f} {Yf(arr[m]):.1f}" for m in list(range(0,1440,step))+[1439])
s+=f'<path d="{ser([v*100 for v in soc_nodim],Ya)}" class="draw" pathLength="1" fill="none" stroke="#f2648f" stroke-width="2.4" stroke-dasharray="1" style="--d:.3s"/>'
# dashed visual for nodim: overlay with dashes after draw -> use separate path with dasharray (no draw)
s=s.replace('stroke="#f2648f" stroke-width="2.4" stroke-dasharray="1" style="--d:.3s"/>','stroke="#f2648f" stroke-width="2.4" stroke-dasharray="1" style="--d:.3s" opacity="0"/>',1)
s+=f'<path d="{ser([v*100 for v in soc_nodim],Ya)}" fill="none" stroke="#f2648f" stroke-width="2.4" stroke-dasharray="7 5" class="fade" style="--d:.6s"/>'
s+=f'<path d="{ser([v*100 for v in soc_dim],Ya)}" class="draw" pathLength="1" fill="none" stroke="#2dd4bf" stroke-width="3" style="--d:.4s"/>'
md=min(range(1440),key=lambda m:soc_dim[m]); mn=min(range(1440),key=lambda m:soc_nodim[m])
s+=f'<g class="fade" style="--d:1.8s"><circle cx="{X(md/60):.1f}" cy="{Ya(soc_dim[md]*100):.1f}" r="5" fill="#2dd4bf"/><text x="{X(md/60)+10:.1f}" y="{Ya(soc_dim[md]*100)-8:.1f}" fill="#2dd4bf" font-size="13" font-weight="700">{soc_dim[md]*100:.0f} %</text>'
s+=f'<circle cx="{X(mn/60):.1f}" cy="{Ya(soc_nodim[mn]*100):.1f}" r="5" fill="#f2648f"/><text x="{X(mn/60)+10:.1f}" y="{Ya(soc_nodim[mn]*100)+18:.1f}" fill="#f2648f" font-size="13" font-weight="700">{soc_nodim[mn]*100:.0f} %</text></g>'
Yb=lambda v:yb1-v*(yb1-yb0)
for v in [0,.3,1]:
    s+=f'<line class="grid" x1="{x0}" x2="{x1}" y1="{Yb(v):.1f}" y2="{Yb(v):.1f}"/><text class="axl" x="{x0-8}" y="{Yb(v)+4:.1f}" text-anchor="end">{v*100:.0f}%</text>'
s+=f'<text x="{x0-50}" y="{(yb0+yb1)/2}" fill="#94abc0" font-size="13" transform="rotate(-90 {x0-50} {(yb0+yb1)/2})" text-anchor="middle">lamp</text>'
def step(arr):
    d=f"M{X(0):.1f} {Yb(arr[0]):.1f}"
    for m in range(1,1440):
        if arr[m]!=arr[m-1]: d+=f" H{X(m/60):.1f} V{Yb(arr[m]):.1f}"
    return d+f" H{X(24):.1f}"
s+=f'<path d="{step(lamp_nodim)}" fill="none" stroke="#f2648f" stroke-width="2" stroke-dasharray="6 4" class="fade" style="--d:.8s"/>'
s+=f'<path d="{step(lamp_dim)} V{yb1} H{x0} Z" fill="rgba(45,212,191,.22)" class="fade" style="--d:1s"/>'
s+=f'<path d="{step(lamp_dim)}" fill="none" stroke="#2dd4bf" stroke-width="1.6" class="fade" style="--d:1s"/>'
s+=f'<line class="ax" x1="{x0}" x2="{x1}" y1="{yb1}" y2="{yb1}"/>'
for h in range(0,25,3): s+=f'<text class="axl" x="{X(h):.1f}" y="{yb1+20}" text-anchor="middle">{h:02d}:00</text>'
R['S14_CHART']=s

# ---- slide 15
items=o['solar_items']; mx=max(v for _,v in items); s=""
for i,(nm,v) in enumerate(items):
    y=10+i*48
    s+=f'<text x="0" y="{y+15}" fill="#c6d5e3" font-size="14.5">{nm}</text><rect class="gx" style="--d:{.2+i*.08:.2f}s" x="300" y="{y+2}" width="{v/mx*210:.1f}" height="18" rx="4" fill="{"#f6c945" if v>=150 else "#2dd4bf"}" fill-opacity=".85"/><text x="{300+v/mx*210+8:.1f}" y="{y+16}" fill="#e9f1f8" font-size="14" font-weight="700">{v}</text>'
s+=f'<line x1="0" x2="576" y1="{10+8*48}" y2="{10+8*48}" stroke="rgba(130,180,220,.3)"/><text x="0" y="{10+8*48+36}" fill="#e9f1f8" font-size="20" font-weight="800">Total</text><text x="576" y="{10+8*48+38}" text-anchor="end" fill="#4ade80" font-size="32" font-weight="850">≈ {o["solar_capex"]} OMR</text>'
R['S15_ITEMS']=s
gc=G['grid_capex']
opts=[("Smart solar light",o['solar_capex'],"#4ade80"),("Grid · city street, feeder on site",gc(0,True),"#60a5fa"),("Grid · new road at grid edge",gc(0),"#60a5fa"),("Grid · new road, 0.5 km away",gc(0.5),"#f2648f"),("Grid · new road, 1 km away",gc(1),"#f2648f"),("Grid · new road, 3 km away",gc(3),"#f2648f")]
s=""; sc_=440/2000
for i,(nm,v,c) in enumerate(opts):
    y=14+i*60
    s+=f'<text x="0" y="{y+19}" fill="#c6d5e3" font-size="14.5" {"font-weight=\"700\"" if i==0 else ""}>{nm}</text><rect class="gx" style="--d:{.2+i*.1:.2f}s" x="250" y="{y}" width="{v*sc_:.1f}" height="28" rx="5" fill="{c}" fill-opacity=".85"/><text x="{250+v*sc_+8:.1f}" y="{y+20}" fill="#e9f1f8" font-size="15" font-weight="750">{v:.0f}</text>'
s+=f'<line x1="{250+o["solar_capex"]*sc_:.1f}" x2="{250+o["solar_capex"]*sc_:.1f}" y1="4" y2="372" stroke="#4ade80" stroke-dasharray="5 5" stroke-width="1.6"/><text x="{250+o["solar_capex"]*sc_+6:.1f}" y="388" fill="#4ade80" font-size="13">solar level</text>'
R['S15_BARS']=s

# ---- slide 16 LCC chart
x0,y0,x1,y1=62,14,580,255; ymin,ymax=400,2200
X=lambda L:x0+L/3*(x1-x0); Y=lambda v:y1-(v-ymin)/(ymax-ymin)*(y1-y0)
s=grid_axes(x0,y0,x1,y1,[400,800,1200,1600,2000],lambda v:f"{v}",[0,0.5,1,1.5,2,2.5,3],lambda v:f"{v:g} km",ymin,ymax,0,3)
gl=[(X(L/10),Y(G['lcc_grid'](L/10))) for L in range(0,31)]
s+=f'<path d="{P(gl)}" class="draw" pathLength="1" fill="none" stroke="#f2648f" stroke-width="3"/>'
s+=f'<path d="M{X(0)} {Y(o["lcc_solar"]):.1f} H{X(3)}" class="draw" pathLength="1" fill="none" stroke="#4ade80" stroke-width="3" style="--d:.5s"/>'
s+=f'<line x1="{x0}" x2="{x1}" y1="{Y(o["lcc_urban"]):.1f}" y2="{Y(o["lcc_urban"]):.1f}" stroke="#60a5fa" stroke-dasharray="5 5" stroke-width="1.6"/><text x="{x1}" y="{Y(o["lcc_urban"])+18:.1f}" text-anchor="end" fill="#60a5fa" font-size="12.5">grid, city street with feeder: {o["lcc_urban"]:.0f}</text>'
s+=f'<text x="{x1}" y="{Y(o["lcc_solar"])-8:.1f}" text-anchor="end" fill="#4ade80" font-size="13" font-weight="700">solar: {o["lcc_solar"]:.0f} OMR</text><text x="{X(2.2):.1f}" y="{Y(G["lcc_grid"](2.2))-12:.1f}" text-anchor="end" fill="#f2648f" font-size="13" font-weight="700">grid, new road</text>'
bx,by=X(o['Lbe']),Y(o['lcc_solar'])
s+=f'<g class="fade" style="--d:1.8s"><circle cx="{bx:.1f}" cy="{by:.1f}" r="7" fill="none" stroke="#f6c945" stroke-width="2.5"/><line x1="{bx:.1f}" x2="{bx:.1f}" y1="{by+8:.1f}" y2="{y1}" stroke="#f6c945" stroke-dasharray="3 3"/><text x="{bx+14:.1f}" y="{by+30:.1f}" fill="#f6c945" font-size="14" font-weight="800">break-even ≈ {R["LBE_M"]} m</text></g>'
s+=f'<text x="{x0-6}" y="{y0-2}" class="axl" text-anchor="start" dx="8">OMR, present value</text>'
R['S16_LCC']=s
tor=sorted(o['torn'].items(),key=lambda kv:-abs(kv[1][1]-kv[1][0]))
x0,x1=250,555; lo,hi=0,2.1; X=lambda v:x0+(max(v,0)-lo)/(hi-lo)*(x1-x0); base=o['Lbe']
s=""
for i,(nm,(a,b_)) in enumerate(tor):
    y=6+i*24; l,r=min(a,b_),max(a,b_)
    s+=f'<text x="{x0-10}" y="{y+13}" text-anchor="end" fill="#c6d5e3" font-size="13">{nm}</text><rect class="gx" style="--d:{.4+i*.1:.2f}s" x="{X(l):.1f}" y="{y+2}" width="{max(2,X(r)-X(l)):.1f}" height="14" rx="3" fill="#f6c945" fill-opacity=".75"/>'
    s+=f'{'' if l<0.03 else f'<text x="{X(l)-4:.1f}" y="{y+13}" text-anchor="end" fill="#94abc0" font-size="11">{l*1000:.0f}</text>'}<text x="{X(r)+4:.1f}" y="{y+13}" fill="#94abc0" font-size="11">{r*1000:.0f} m</text>'
s+=f'<line x1="{X(base):.1f}" x2="{X(base):.1f}" y1="0" y2="{6+len(tor)*24}" stroke="#e9f1f8" stroke-width="1.5"/>'
R['S16_TORN']=s
rows=""
labels=["City street · 25 baisa/kWh","City street · 46 baisa/kWh","Rural · 1 km from grid","Rural · 2 km from grid","Rural · 3 km from grid"]
for nm,sc in zip(labels,o['scen']):
    dC=sc['dC']; up=f'<span class="t-p">+{dC}</span>' if dC>0 else f'<span class="t-g">{dC}</span>'
    if sc['simple']=='Day 1': simple='<span class="t-g">Day 1</span>'
    elif sc['simple']=='never' or sc['simple']>20: simple='<span class="t-p">never</span>'
    else: simple=f"{sc['simple']} yr"
    disc='<span class="t-p">never</span>' if sc['disc'] is None else ('<span class="t-g">Day 1</span>' if sc['disc']=='Day 1' else f"{sc['disc']} yr")
    npv=f'<span class="{"t-g" if sc["npv"]>0 else "t-p"}" style="font-weight:800">{"+" if sc["npv"]>0 else "−"}{abs(sc["npv"])}</span>'
    rows+=f'<tr style="border-top:1px solid var(--line)"><td style="padding:16px 6px">{nm}</td><td style="padding:16px 6px">{up}</td><td style="padding:16px 6px">{simple}</td><td style="padding:16px 6px">{disc}</td><td style="padding:16px 6px">{npv}</td></tr>'
R['S16_ROWS']=rows

# ---- slide 18 standards
std=[("● IEC 60598-2-3","IEC","Safety of road and street lighting luminaires [19]"),("● CIE 115 · EN 13201-2","CIE / CEN","Road lighting classes: P4 = 5 lx, P6 = 2 lx [10][21]"),("● IEC 60529","IEC","IP codes: proves the IP65 enclosure (NFR-04) [20]"),("IEC 61215 · IEC 61730","IEC","PV module performance and safety"),("IEC 62619","IEC","Safety of lithium batteries in industrial use"),("IEC 62109-1","IEC","Safety of PV power converters (charge controller)"),("Oman Highway Design Standards","MTCIT","Lighting rules for Omani roads; road-lighting section to check"),("MD 18/1993 (am. 56/2002)","Oman","Management of hazardous waste: battery disposal [18]"),]
R['S18_STD']="".join(f'<tr style="border-top:1px solid var(--line)"><td style="padding:16px 6px;font-weight:700;color:var(--yellow);white-space:nowrap">{a.replace("● ",'<span class="t-teal">● </span>')}</td><td style="padding:16px 6px;color:var(--muted)">{b}</td><td style="padding:10px 6px">{c}</td></tr>' for a,b,c in std)

# ---- Q&A
LR=o['LR150']
qa=[("Your calculation says about 100 Wp. Why did you choose 200 Wp?",f"100 Wp only balances one average December day. After three cloudy or dusty days the battery is nearly empty, and the {o['E_pv']-o['E_load_dim']/A['eta_dis']:.0f} Wh/day surplus of 200 Wp refills it in about {R['RECOVER']} sunny days. In 19 years of hourly PVGIS weather, this size kept the lamp fully lit on {R['LR_PCT']} % of nights."),
    ("Why did you change the battery from 120 Ah to 150 Ah?",f"With real December nights (13.3 h, sunset 17:25, sunrise 06:44) the dimmed lamp uses {R['E_LOAD_DIM']} Wh a day. 120 Ah gives {R['AUT120']} nights, which fails NFR-01 (3 nights). 150 Ah gives {R['AUT_DIM']} nights."),
    ("Where does your solar data come from?","From the EU's PVGIS 5.3 tool, SARAH3 satellite data, hourly from 2005 to 2023 for Muscat, on a 25° south-facing panel [9]. December is the worst month: "+R['PSH']+" kWh/m² a day."),
    ("How do you deal with dust?","A study on a 2 MW plant in Muscat measured power losses of 4.8 % after one week, 18.1 % after three and 38.1 % after five weeks without cleaning [5]. Cleaning every 3 weeks gives about 8 % average loss; we design with 10 %. The status report (F-05) shows panel output, so a dirty panel can be spotted from the dashboard."),
    ("How long will the battery last in 50 °C heat?","LiFePO4 is rated for 2,500 cycles at 80 % depth of discharge [7]. Our nightly depth is only about 20 %, so heat (calendar ageing) limits life, not cycles [6][16]. It can only charge between 5 and 50 °C, so the battery box must be shaded and vented. We budget replacements in years 8 and 16, which still needs data."),
    ("Is dimming to 30 % safe?",f"At full power the lamp gives about {R['LUX']} lux, above class P4 (5 lux) in EN 13201-2 [10]. At 30 % it gives about {o['lux_dim']:.1f} lux, which still meets P6 (2 lux), and it goes to 100 % when the radar detects someone. Any fault forces 100 %."),
    ("Do you really reach the 30 % saving?",f"Over a whole year, yes: {R['SAVING']} %. In December, with the longest nights, it is {R['SAVING_DEC']} %, just under. Starting the dimming a little earlier than 22:00 would fix it; that choice belongs in the behavioral model (3.4)."),
    ("Is solar really cheaper than the grid?",f"Not everywhere. In a city street with an existing feeder, solar costs about 220 OMR more per light, and at 25 baisa/kWh it never pays back. On new rural roads it is cheaper from day one, and over 20 years it wins once the grid is more than about {R['LBE_M']} m away."),
    ("Why MPPT and not a cheaper PWM controller?",f"PWM forces the panel to battery voltage. Our calculation shows MPPT delivers {R['GAIN70']} % (hot panel) to {R['GAIN25']} % (cool panel) more energy, which would otherwise need a bigger panel."),
    ("Why radar instead of PIR?","PIR sensors detect the temperature difference between a person and the background. On Omani summer nights the ground can be as warm as a body, so PIR misses people. Doppler radar detects movement regardless of temperature."),
    ("Which standards apply?","IEC 60598-2-3 for luminaire safety, EN 13201-2 / CIE 115 for lighting classes, IEC 60529 for IP65, IEC 61215/61730 for PV modules, IEC 62619 for the lithium battery and IEC 62109-1 for the charge controller. For disposal, Oman's hazardous-waste regulations (MD 18/1993). The Omani highway lighting section is still to be checked."),
    ("What happens if communication is lost?","The light keeps working: all control is local in the controller. Status messages are buffered and sent when the link returns, and a missing report is itself flagged on the dashboard.")]
R['QA']="".join(f'<div class="q"><b>{i+1}. {q}</b><span>{a}</span></div>' for i,(q,a) in enumerate(qa))
tl=[("Cleaning interval for the panel (sets the 10 % dust allowance)","every ≈ 3 weeks","4, 8, 13"),
    ("LED power, luminaire efficacy and utilisation factor","40 W, 150 lm/W, UF 0.4 (from the chosen luminaire's photometry)","7, 12, 13"),
    ("Lamp schedule: full until 22:00 and from 05:00 (not set in Part 3)","December saving 29.3 % with this schedule","11, 13, 14, 19"),
    ("Idle dim level and hold time (not set in Part 3)","30 %, 2 min","11, 14, 17"),("Low-energy mode thresholds (not set in Part 3)","SOC < 25 %: idle 20 %, full 70 %","11, 14"),
    ("Share of late night with motion","≈ 20 %","13, 14"),("Electronics standby power","1 W (24 Wh/day)","13"),
    ("Status message interval (not set in Part 3)","every 15 min","6, 10, 11"),("Decision-matrix weights and scores (not in Part 3)","see slide 9","9"),
    ("Enclosure IP65 and parts rated ≥ 60 °C","to choose","7"),
    ("Prices: MPPT, LED luminaire, controller parts, enclosure","38, 35, 15, 25 OMR","15"),("Pole, foundation and installation","220 + 75 OMR","15"),
    ("Grid light and network costs","330 OMR light, 10 OMR/m cable, 100 OMR service, 12,000 OMR/km","15, 16"),
    ("Maintenance costs","grid 8, solar incl. cleaning 20 OMR/yr","16"),("Battery replacement","155 OMR in years 8 and 16","16, 18"),
    ("Oman Highway Design Standards lighting section","not yet checked","18"),("Whether Oman's hazardous-waste rules name lithium batteries","not yet checked","18")]
R['TLIST']="".join(f'<tr><td>{i+1}</td><td>{a}</td><td>{b}</td><td>{c}</td></tr>' for i,(a,b,c) in enumerate(tl))
json.dump(tl,open('/mnt/project-files/presentation/source/tlist.json','w'))
refs=[("[3]","Oman Vision 2040 Implementation Follow-up Unit, Oman Vision 2040 Document, 2020."),
 ("[4]","E. Skoplaki and J. A. Palyvos, \"On the temperature dependence of photovoltaic module electrical performance,\" Solar Energy, vol. 83, no. 5, pp. 614–624, 2009."),
 ("[5]","I. Al Siyabi, A. Al Mayasi, A. Al Shukaili and S. Khanna, \"Effect of soiling on solar photovoltaic performance under desert climatic conditions,\" Energies, vol. 14, no. 3, 659, 2021. doi:10.3390/en14030659"),
 ("[6]","J. Vetter et al., \"Ageing mechanisms in lithium-ion batteries,\" J. Power Sources, vol. 147, pp. 269–281, 2005."),
 ("[7]","Victron Energy, \"12,8 & 25,6 Volt Lithium Iron Phosphate Batteries Smart\" datasheet (cycle life, temperature limits)."),
 ("[8]","Victron Energy, \"GEL and AGM batteries\" datasheet (deep-cycle gel cycle life)."),
 ("[9]","European Commission JRC, PVGIS 5.3, PVGIS-SARAH3 hourly radiation and ERA5 temperature, 2005–2023, 23.59° N, 58.41° E (accessed 18 Dec 2026)."),
 ("[10]","CEN, EN 13201-2:2015 Road lighting, Part 2: Performance requirements (P classes)."),
 ("[11]","Authority for Public Services Regulation, Decision 44/2024, electricity tariffs from 1 Jan 2025 (Oman Observer)."),
 ("[12]","APSR, Cost Reflective Tariffs for Large Government, Commercial and Industrial Customers, 2017 (via ESMAP RISE)."),
 ("[13]","Arab News, Oman Government Development Bonds 78 and 79 auction results, 20 Nov 2025 (10-year yield 4.29 %)."),
 ("[14]","LowCarbonPower.org, Oman electricity carbon intensity 490 gCO2eq/kWh, Jul 2025–Jun 2026 (EIA, Ember, IEA data)."),
 ("[15]","NRECA / ESMAP, Reducing the Cost of Grid Extension for Rural Electrification, Report 227/00, 2000."),
 ("[16]","M. Schimpe et al., \"Comprehensive modeling of temperature-dependent degradation mechanisms in lithium iron phosphate batteries,\" J. Electrochem. Soc., vol. 165, no. 2, 2018."),
 ("[17]","Zawya, \"Oman MTCIT unveils plans for solar-powered street lights\" (expression of interest)."),
 ("[18]","Ministerial Decision 18/1993, Regulations on the Management of Hazardous Waste, amended by MD 56/2002 (FAOLEX / UNEP LEAP)."),
 ("[19]","IEC 60598-2-3:2002+AMD1:2011, Luminaires, Part 2-3: Luminaires for road and street lighting (Part 3 report ref [1])."),
 ("[20]","IEC 60529:1989+AMD1:1999+AMD2:2013, Degrees of protection provided by enclosures (IP Code) (Part 3 report ref [2])."),
 ("[21]","CIE 115:2010, Lighting of Roads for Motor and Pedestrian Traffic, 2nd ed. (Part 3 report ref [3])."),
 ("[22]","IEEE, IEEE Code of Ethics (Part 3 report ref [4]).")]
R['REFS']="".join(f'<tr><td style="white-space:nowrap">{a}</td><td>{b}</td></tr>' for a,b in refs)

NOTES=[
("≈ 35 s","Good morning. We are Team 1, and our project is a Smart Solar Street Lighting System, supervised by Dr El Manaa Brhoumi. We will cover the problem, our requirements, the system design and modeling, and the economic and ethical analysis. In one sentence: a street light that runs on the sun, dims when the road is empty, and tells the maintenance crew how it is doing."),
("≈ 45 s","Street lighting is basic infrastructure in Oman's cities and villages, but it has three problems. The grid runs on natural gas, so lighting adds emissions. Lights stay at full brightness all night, even at 2 a.m. when the road is empty; the chart shows that idea, and it is an illustrative shape, not measured data. And in rural areas long cables make grid lighting expensive. This conflicts with Oman Vision 2040, and the Ministry of Transport has itself asked companies for solar street-lighting proposals for main roads."),
("≈ 40 s","We set five objectives: identify the stakeholders' needs; size the panel and battery for Oman's heat and dust; cut lamp energy by at least 30 percent with adaptive dimming; report the light's status remotely; and check cost, ethics and standards. In scope are the design, sizing, control logic, a simulation and the cost and ethics analysis. A small prototype is planned; our report lists it as an assumption to be checked. A full-size installation and city-wide software are outside the scope."),
("≈ 50 s",f"We checked the literature against Omani data. A study on a 2-megawatt plant in Muscat measured a module coefficient of minus 0.41 percent per degree. Using PVGIS weather data, our panel averages about {R['TC_SUMMER']} degrees in summer, so it loses about {R['TL_SUMMER']} percent, and up to {R['TEMP_LOSS']} percent at peak. The same Muscat study measured dust losses of 18 percent after three weeks without cleaning. For the battery, lithium iron phosphate can only charge between 5 and 50 degrees, and heat speeds up ageing. The popular rule that battery life halves every 10 degrees comes from lead-acid batteries, so we do not use it. The lesson: design for the hot, dusty worst case."),
("≈ 45 s","We identified five stakeholders. Road users need steady light from dusk to dawn. The municipality pays, so it needs low installation and running cost. Maintenance crews want remote status so they visit only faulty lights. Rural residents want light without waiting for a grid extension, and without glare. Environmental bodies want less fossil fuel. Two conflicts stand out: cost against reliability, and energy saving against safety. These two tensions drive the rest of our design."),
("≈ 40 s","Our five functional requirements say what the light must do. FR-01: run on the solar panel and battery only. FR-02: charge the battery with overcharge and deep-discharge protection. FR-03: switch on at dusk and off at dawn. FR-04: dim when no one is near and brighten on detection. FR-05: send its status to a remote display. Under each card is how we plan to test it, so every requirement can be checked, not just stated."),
("≈ 45 s",f"The non-functional requirements give us numbers to design against. The battery must last three nights without sun; our design gives {R['AUT_DIM']} nights in December. Dimming must save 30 percent; over a year we reach {R['SAVING']} percent, but December alone gives {R['SAVING_DEC']}, just under, which we flag honestly. Illuminance must be at least 5 lux; a 40-watt LED gives about {R['LUX']} lux, which is class P4 in EN 13201. And the enclosure must be IP65 and work at 50 degrees."),
("≈ 35 s",f"We worked inside four constraints: a limited student budget, one semester, locally available components, and electrical safety and lighting standards. We also had four assumptions. The first is now verified: PVGIS data gives {R['PSH']} kilowatt-hours per square metre a day even in December, the worst month. For dust, the Muscat study supports our 10 percent allowance if panels are cleaned about every three weeks. The prototype and the supervisor's approval are still open."),
("≈ 45 s",f"We compared three concepts: a grid-tied LED with a timer; a solar light with fixed dimming by the clock; and a solar light with smart, motion-based dimming and remote monitoring. We scored them from 1 to 5 on six criteria, with night-time reliability weighted highest. Concept C scores {R['DM_C']}, the highest, and it still wins with equal weights, so the choice is robust. The weights and scores are the team's own judgement."),
("≈ 45 s","Here is the system as functions. Three inputs come in: sunlight, the darkness level and motion on the road. Our report breaks the system into five functions. F-01 generates energy: the panel captures sunlight and the MPPT charger converts it. F-02 stores energy: it charges the battery and supplies the lamp at night. F-03 controls lighting: it senses daylight and switches the LED. F-04 detects movement and brightens the LED. F-05 monitors the system: it measures status and sends the data. The outputs are light on the road, status on the maintenance dashboard, and fault alerts."),
("≈ 45 s","This flowchart follows the activity diagram in our report, with the detail our model needs. In the day the battery charges. When the panel voltage drops, the controller knows it is dusk and reads the battery level. If the battery is low it enters a low-energy mode, but it never turns the light off. Late at night the lamp idles at 30 percent; when the radar sees someone it goes to 100 percent and holds for two minutes. Every 15 minutes it sends its status. If anything fails, the light goes to full brightness."),
("≈ 45 s",f"Four component choices shape the design. MPPT instead of PWM: our calculation shows it harvests {R['GAIN70']} to {R['GAIN25']} percent more energy. Lithium iron phosphate instead of gel: the datasheets give 2,500 cycles against 500 at 80 percent depth. Its 50-degree charging limit means the battery box must be shaded. Microwave radar instead of PIR, because PIR looks for warm bodies and an Omani summer night can be as warm as a person. And a 12-volt LED with a dimmable driver, so no inverter is needed."),
("≈ 50 s",f"We size for December, the worst month: the nights are longest, 13.3 hours, and the sun is weakest. With dimming the lamp uses {R['E_LAMP_DIM']} watt-hours a night, plus 24 for electronics, so {R['E_LOAD_DIM']} a day. Three nights need {R['CBAT_REQ']} watt-hours, which is {R['AH_REQ']} amp-hours, so we chose 150. Our first choice, 120, gives only {R['AUT120']} nights and fails. The panel needs at least {R['PPV_MIN']} watts; we chose 200 so the battery refills in about {R['RECOVER']} sunny days."),
("≈ 50 s",f"We simulated an average December day minute by minute using PVGIS data. The top chart is battery charge; the bottom is lamp output; teal is smart dimming and dashed pink is constant full brightness. Over the year dimming saves {R['SAVING']} percent; in December it is {R['SAVING_DEC']}. Dimming is what makes three nights possible: {R['AUT_DIM']} nights with it, {R['AUT_NODIM']} without. We also ran 19 years of hourly weather: the lamp was fully lit on {R['LR_PCT']} percent of nights."),
("≈ 45 s",f"On the left is one complete solar light: about {R['SOLAR_CAPEX']} rials, with the pole and battery the biggest items. Panel and battery prices come from current online listings; the pole, installation and grid costs still need local quotes. On the right we compare it with a grid-connected light. In a city street with an existing feeder the grid light is cheaper, about 430 rials. On a new rural road the grid option needs its own cable, and the cost per light rises quickly with distance."),
("≈ 50 s",f"Here we look at the whole 20-year life, including battery replacements, with Oman's 10-year bond yield, 4.3 percent, as the discount rate and the 2025 government tariff of 25 baisa. The solar line is flat, the grid line rises with distance, and they cross at about {R['LBE_M']} metres. In a city street solar never pays back, because the electricity saved is worth less than cleaning the panel. On rural roads more than a kilometre from the grid it saves money. Battery price and network cost move the answer most."),
("≈ 45 s","Our main ethical question is energy saving against road safety. The IEEE Code of Ethics asks engineers to put the safety, health and welfare of the public first, so dimming can never come at the cost of safety. Our design keeps full brightness in busy hours, brightens on detection, still meets the lowest lighting class when dimmed, and goes to full brightness on any fault. The code also asks for honest, realistic claims, so we label simulation results as simulations. On the right is our report's issues table: reliable rather than cheap parts, following the standards, battery protection, responsible disposal, equal light for rural roads, and efficient, recyclable materials."),
("≈ 45 s",f"The standards marked with a dot are the ones in our report: IEC 60598-2-3 for road luminaire safety, CIE 115 for lighting levels, and IEC 60529 for IP65. We added IEC 61215 and 61730 for the panel, IEC 62619 for the lithium battery and IEC 62109 for the charger, and EN 13201 for the lighting classes. Locally, Oman's hazardous-waste regulations apply to battery disposal, so we plan supplier take-back and licensed recycling. With Oman's grid at about 0.49 kilograms of CO2 per kilowatt-hour, each light avoids about {R['CO2']} kilograms a year, supporting SDGs 7, 11 and 13."),
("≈ 45 s",f"To conclude, four findings. Smart dimming saves {R['SAVING']} percent of lamp energy over a year, but December is just under target, so the schedule needs tuning. A 150 amp-hour battery and a 200-watt panel give {R['AUT_DIM']} nights of autonomy in December and kept the light on through 19 years of real weather. Solar is the right choice where the grid is more than about {R['LBE_M']} metres away, not in city streets. And safety comes first: the light is never off at night. Next, we will get local quotes, build the small prototype and test it against the requirements."),
("≈ 15 s","Thank you for listening. We are happy to take your questions. (Press Q for the prep sheet with likely questions, the list of design values and the references.)")]
html="".join(open(f'/mnt/project-files/presentation/source/{p}.html').read() for p in ['t_head','t_s1','t_s2','t_s3','t_s4','t_tail'])
extra='''.wbtn{font:inherit;font-size:14px;color:var(--text);background:rgba(255,255,255,.05);border:1px solid var(--line);border-radius:8px;padding:6px 12px;cursor:pointer}
.wbtn.on{background:var(--teal);color:#05211d;border-color:var(--teal);font-weight:700}
.dmt{text-align:center;font-weight:800;font-size:20px;border:1px solid var(--line);border-radius:8px;height:46px}
.dmt.win{color:var(--yellow);border-color:var(--yellow)}
</style>'''
html=html.replace("</style>",extra,1)
missing=set()
def rep(m):
    k=m.group(1)
    if k not in R: missing.add(k); return m.group(0)
    return R[k]
html=re.sub(r"\{\{([A-Z0-9_]+)\}\}",rep,html)
if missing: print("MISSING",missing); sys.exit(1)
_it=iter(NOTES)
def _nrep(m):
    t,txt=next(_it); return f'<aside class="notes"><span class="who">{t}.</span> {txt}</aside>'
html=re.sub(r'<aside class="notes">.*?</aside>',_nrep,html,flags=re.S)
open('/mnt/project-files/presentation/SolarStreetLight_Presentation.html','w').write(html)
print("ok",len(html))
