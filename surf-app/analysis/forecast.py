"""Go-kans per dag voor Blankenberge: traint op daily_features.csv + labels.csv, past toe op de 7-daagse forecast."""
import json,sys,urllib.request,numpy as np,pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
S=sys.argv[1]; LAT,LON,OFF,COAST=51.33,3.10,155,335
F=['hs_max','hs_mean','tp','swell','windsea','onsh_wave','wind','wind_min','off_mean','off_max','hs_prevnight']
def get(u): return pd.DataFrame(json.load(urllib.request.urlopen(u,timeout=60))['hourly'])
q=f'latitude={LAT}&longitude={LON}&past_days=1&forecast_days=7&timezone=Europe/Brussels'
m=get(f'https://marine-api.open-meteo.com/v1/marine?{q}&hourly=wave_height,wave_period,wave_direction,wind_wave_height,swell_wave_height')
w=get(f'https://api.open-meteo.com/v1/forecast?{q}&hourly=wind_speed_10m,wind_direction_10m')
h=m.merge(w,on='time'); h['time']=pd.to_datetime(h.time); h=h.set_index('time').dropna()
h['off']=np.cos(np.radians(h.wind_direction_10m-OFF))*h.wind_speed_10m
h['onsh_wave']=np.cos(np.radians(h.wave_direction-COAST)); h['hour']=h.index.hour; h['date']=h.index.date.astype(str)
g=h[(h.hour>=8)&(h.hour<=17)].groupby('date')
D=pd.DataFrame({'hs_max':g.wave_height.max(),'hs_mean':g.wave_height.mean(),'tp':g.wave_period.mean(),'swell':g.swell_wave_height.mean(),'windsea':g.wind_wave_height.mean(),'onsh_wave':g.onsh_wave.mean(),'wind':g.wind_speed_10m.mean(),'wind_min':g.wind_speed_10m.min(),'off_mean':g.off.mean(),'off_max':g.off.max()})
p=h[(h.hour>=18)|(h.hour<=6)].copy(); p['d2']=(p.index+pd.Timedelta(hours=6)).date.astype(str); D['hs_prevnight']=p.groupby('d2').wave_height.mean()
D=D.dropna()
T=pd.read_csv(S+'/daily_features.csv',index_col=0).join(pd.read_csv(S+'/labels.csv').set_index('date'),how='inner'); T=T[T.tobias.notna()]
gb=GradientBoostingClassifier(n_estimators=80,max_depth=2,random_state=0).fit(T[F].fillna(0),T.tobias.astype(int))
D['go_kans']=gb.predict_proba(D[F])[:,1].round(2)
# beste uur: hoogste golf met minste aanlandige wind
def best(x):
    s=x.wave_height*np.clip(1+x.off/30,0.3,1.5); i=s.idxmax(); return f'{i.hour:02d}u'
D['beste_uur']=h[(h.hour>=8)&(h.hour<=17)].groupby('date').apply(best)
dirs=['N','NO','O','ZO','Z','ZW','W','NW']
D['windricht']=g.wind_direction_10m.apply(lambda x: dirs[int(((np.degrees(np.arctan2(np.sin(np.radians(x)).mean(),np.cos(np.radians(x)).mean()))%360)+22.5)//45)%8])
print(D[['go_kans','hs_max','tp','wind','windricht','off_mean','beste_uur']].round(2).to_string())
