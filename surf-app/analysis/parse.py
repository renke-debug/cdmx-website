import re,sys,json,collections
path=sys.argv[1]; out=sys.argv[2]
hdr=re.compile(r'^‎?\[(\d{1,2})/(\d{1,2})/(\d{4}), (\d{1,2}):(\d{2}):(\d{2})\] ([^:]+): (.*)$')
msgs=[];cur=None
for line in open(path,encoding='utf-8'):
    line=line.rstrip('\n')
    m=hdr.match(line)
    if m:
        d,mo,y,h,mi,s,who,txt=m.groups()
        cur={'ts':f'{y}-{int(mo):02d}-{int(d):02d}T{int(h):02d}:{mi}','who':who.strip(),'text':txt}
        msgs.append(cur)
    elif cur: cur['text']+='\n'+line
json.dump(msgs,open(out,'w'),ensure_ascii=False)
print('msgs',len(msgs))
print(collections.Counter(m['who'] for m in msgs).most_common(12))
fc=[m for m in msgs if len(m['text'])>300]
print('long msgs',len(fc))
print('per year',sorted(collections.Counter(m['ts'][:4] for m in fc).items()))
be=re.compile(r'\b(BE|Belg\w*|Vlaander\w*|Oostende|Blankenberge|Knokke|Wenduine|De Haan|Bredene|Zeebrugge|Heist|Westkust|De Panne|Nieuwpoort|Koksijde|Middelkerke|zuiderburen)\b')
bem=[m for m in fc if be.search(m['text'])]
print('long msgs mentioning BE',len(bem))
c=collections.Counter()
for m in fc:
    for x in be.findall(m['text']): c[x]+=1
print(c.most_common(25))
