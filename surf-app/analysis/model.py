import json,glob,sys,numpy as np,pandas as pd
S=sys.argv[1]
def load(pref):
    fr=[]
    for f in sorted(glob.glob(f'{S}/hist/{pref}_*.json')):
        h=json.load(open(f))['hourly']; fr.append(pd.DataFrame(h))
    d=pd.concat(fr); d=d.apply(lambda c: pd.to_numeric(c,errors='coerce') if c.name!='time' else c); d['time']=pd.to_datetime(d['time']); return d.set_index('time')
h=load('marine').join(load('wind')).dropna(subset=['wave_height'])
OFF=155 # wind FROM this dir = pal offshore (kust kijkt ~335)
h['off']=np.cos(np.radians(h.wind_direction_10m-OFF))*h.wind_speed_10m   # + = aflandig km/u
h['onsh_wave']=np.cos(np.radians(h.wave_direction-335))               # 1 = golf recht op kust
h['hour']=h.index.hour; h['date']=h.index.date.astype(str)
dl=h[(h.hour>=8)&(h.hour<=17)]
# beste uur-score proxy: hoogte * clean
g=dl.groupby('date')
D=pd.DataFrame({
 'hs_max':g.wave_height.max(),'hs_mean':g.wave_height.mean(),'tp':g.wave_period.mean(),
 'swell':g.swell_wave_height.mean(),'windsea':g.wind_wave_height.mean(),
 'wdir_wave':g.wave_direction.apply(lambda x: np.degrees(np.arctan2(np.sin(np.radians(x)).mean(),np.cos(np.radians(x)).mean()))%360),
 'onsh_wave':g.onsh_wave.mean(),'wind':g.wind_speed_10m.mean(),'wind_min':g.wind_speed_10m.min(),
 'off_mean':g.off.mean(),'off_max':g.off.max(),
 'wind_dir':g.wind_direction_10m.apply(lambda x: np.degrees(np.arctan2(np.sin(np.radians(x)).mean(),np.cos(np.radians(x)).mean()))%360)})
# voorgaande nacht/avond: wind die de swell opbouwt
prev=h[(h.hour>=18)|(h.hour<=6)].copy(); prev['d2']=(prev.index+pd.Timedelta(hours=6)).date.astype(str)
D['hs_prevnight']=prev.groupby('d2').wave_height.mean()
D.to_csv(S+'/daily_features.csv')
L=pd.read_csv(S+'/labels.csv').set_index('date')
X=D.join(L,how='inner'); X=X[X.tobias.notna()]
print('gelabelde dagen met golfdata',len(X),'go-aandeel',round(X.tobias.mean(),2))
print(X.groupby('tobias')[['hs_max','hs_mean','tp','swell','windsea','onsh_wave','wind','off_mean','hs_prevnight']].median().round(2).T)
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.tree import DecisionTreeClassifier,export_text
from sklearn.model_selection import cross_val_score,TimeSeriesSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
F=['hs_max','hs_mean','tp','swell','windsea','onsh_wave','wind','wind_min','off_mean','off_max','hs_prevnight']
X=X.sort_index(); y=X.tobias.astype(int); A=X[F].fillna(0)
cv=TimeSeriesSplit(5)
for n,m in [('logreg',make_pipeline(StandardScaler(),LogisticRegression(max_iter=500))),('tree3',DecisionTreeClassifier(max_depth=3,min_samples_leaf=25)),('gbm',GradientBoostingClassifier(n_estimators=80,max_depth=2))]:
    print(n,'acc',cross_val_score(m,A,y,cv=cv).mean().round(3),'auc',cross_val_score(m,A,y,cv=cv,scoring='roc_auc').mean().round(3))
print('baseline acc',max(y.mean(),1-y.mean()).round(3))
t=DecisionTreeClassifier(max_depth=3,min_samples_leaf=25).fit(A,y); print(export_text(t,feature_names=F))
lr=make_pipeline(StandardScaler(),LogisticRegression(max_iter=500)).fit(A,y); print(dict(zip(F,lr[-1].coef_[0].round(2))))
# go-kans per golfrichting-sector en windsector
X['wsec']=pd.cut(X.wind_dir,[0,45,90,135,180,225,270,315,360],labels=['N-NO','NO-O','O-ZO','ZO-Z','Z-ZW','ZW-W','W-NW','NW-N'])
X['vsec']=pd.cut(X.wdir_wave,[0,45,90,180,225,270,315,360],labels=['N-NO','NO-O','O-Z','Z-ZW','ZW-W','W-NW','NW-N'])
print(X.groupby('wsec',observed=True).tobias.agg(['mean','count']).round(2))
print(X.groupby('vsec',observed=True).tobias.agg(['mean','count']).round(2))
X['hb']=pd.cut(X.hs_max,[0,.3,.5,.7,1,1.5,5]); print(X.groupby('hb',observed=True).tobias.agg(['mean','count']).round(2))
# groep
G=D.join(L,how='inner'); G=G[(G.grp_pos>0)|(G.grp_neg>0)]
G['g']=np.where(G.grp_pos>G.grp_neg,1,np.where(G.grp_neg>G.grp_pos,0,np.nan)); G=G.dropna(subset=['g'])
print('groep-dagen',len(G)); print(G.groupby('g')[['hs_max','tp','onsh_wave','wind','off_mean']].median().round(2).T)
import pickle; pickle.dump((lr,F),open(S+'/model.pkl','wb'))
