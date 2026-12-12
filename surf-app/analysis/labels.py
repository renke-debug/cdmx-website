import json,re,csv,sys,datetime as dt,collections
S=sys.argv[1]
msgs=json.load(open(S+'/msgs.json'))
days=['maandag','dinsdag','woensdag','donderdag','vrijdag','zaterdag','zondag']
dayre=re.compile(r'(?i)\b(maandag|dinsdag|woensdag|donderdag|vrijdag|zaterdag|zondag|vandaag|morgen)\b')
be=re.compile(r'\b(BE|Belg\w*|zuiderburen|Oostende|Knokke|Wenduine)\b')
neg=re.compile(r'(?i)flat|te klein|te mini|niets|\bgeen\b|te zuid|te weinig|niet veel|niet de moeite|niet echt|mist de boot|te west|helaas|blijft klein|weinig|rommel|verwaaid|onshore')
pos=re.compile(r'(?i)alert|\bgo\b|clean|heuphoog|borst|schouder|hoofd|\b1m\b|1,5m|\b2m\b|mooi|prima|goed|de moeite|leuk|top|lijn')
fc=[m for m in msgs if len(m['text'])>300 and re.search(r'(?i)tobias|surfweer|\*(maandag|dinsdag|woensdag|donderdag|vrijdag|zaterdag|zondag)\*',m['text'])]
lab=collections.defaultdict(list)
for m in fc:
    p=dt.datetime.fromisoformat(m['ts']); cur=None
    for s in re.split(r'(?<=[.!?])\s+|\n+',m['text']):
        d=dayre.search(s)
        if d:
            w=d.group(1).lower()
            if w=='vandaag': cur=p.date()
            elif w=='morgen': cur=p.date()+dt.timedelta(days=1)
            else:
                off=(days.index(w)-p.weekday())%7
                # posted in evening about same weekday -> next week unlikely; keep 0
                cur=p.date()+dt.timedelta(days=off)
        if be.search(s) and cur and (cur-p.date()).days<=3:
            n=bool(neg.search(s)); q=bool(pos.search(s))
            v=1 if (q and not n) else (0 if (n and not q) else None)
            if v is not None: lab[cur].append((v,(cur-p.date()).days,s.strip()))
# keep shortest lead per date
rows=[]
for d,l in sorted(lab.items()):
    ml=min(x[1] for x in l); l=[x for x in l if x[1]==ml]
    v=sum(x[0] for x in l)/len(l)
    rows.append({'date':d.isoformat(),'tobias':1 if v>0.5 else (0 if v<0.5 else ''),'lead':ml,'txt':' || '.join(x[2] for x in l)[:300]})
# group reports
gpos=re.compile(r"(?i)(t?was|wast) (wel |echt |mega |super )*(nice|goe|goed|top|mooi|epic|leutig|fun|de moeite)|epic|clean as|mega clean|nice sessie|goeie sessie|schoon golfjes|lekker gesurf|was clean")
gneg=re.compile(r"(?i)\bflat|flatness|niks|nie de moeite|hotseklots|bagger|kak|te klein|blown out|choppy|rommel")
grp=collections.defaultdict(lambda:[0,0])
for m in msgs:
    if len(m['text'])>300: continue
    d=m['ts'][:10]
    if gpos.search(m['text']): grp[d][0]+=1
    if gneg.search(m['text']): grp[d][1]+=1
alld=sorted(set(r['date'] for r in rows)|set(grp))
tb={r['date']:r for r in rows}
with open(S+'/labels.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['date','tobias','lead','grp_pos','grp_neg','txt'])
    for d in alld:
        r=tb.get(d,{}); g=grp.get(d,[0,0])
        w.writerow([d,r.get('tobias',''),r.get('lead',''),g[0],g[1],r.get('txt','')])
t=[r['tobias'] for r in rows]
print('dates with tobias BE label',len(rows),collections.Counter(t))
print('days grp pos',sum(1 for g in grp.values() if g[0]),'neg',sum(1 for g in grp.values() if g[1]))
both=[(tb[d]['tobias'],grp[d]) for d in tb if d in grp and tb[d]['tobias']!='']
print('overlap',len(both))
for v in (0,1):
    b=[g for t_,g in both if t_==v]; print('tobias',v,'n',len(b),'grp_pos days',sum(1 for g in b if g[0]>g[1]),'grp_neg days',sum(1 for g in b if g[1]>g[0]))
import random; random.seed(5)
for r in random.sample(rows,12): print(r['date'],r['tobias'],r['lead'],'|',r['txt'][:170])
