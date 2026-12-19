exec(open('/mnt/project-files/presentation/source/hourly.py').read().split('# monthly stats')[0])
def run2(Ah, Ppv, lowmode=True):
    C=P['V']*Ah; usable=C*P['DoD']; soc=usable; unmet=0; bad=set(); low_h=0; mins=1
    for (y,m,dd,lh,G,T,Tc,epv,night,f) in rows:
        e=epv*Ppv/200
        ff=f
        if lowmode and night and soc<0.25*usable:
            ff = 0.2*0.8+0.7*0.2 if f<1 else 0.7   # idle 20%, boost/full 70%
            low_h+=1
        load=(ff*P['Plamp']+P['Psb'])/P['eta']
        soc+=e-load
        if soc<0: unmet+=-soc; bad.add((y,m,dd)); soc=0
        soc=min(soc,usable); mins=min(mins,soc/usable)
    return round(unmet), len(bad), low_h
for Ah in (120,150,200):
    for Ppv in (200,250,300):
        print(Ah,Ppv,run2(Ah,Ppv), run2(Ah,Ppv,False))
