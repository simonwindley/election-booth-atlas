import json,gzip,collections,re,statistics as st
D='eba/site/data/'; L=lambda f:(lambda c:[dict(zip(c['cols'],r)) for r in c['rows']])(json.load(gzip.open(D+f)))
g=lambda p:'COAL' if p in('LIB','NAT') else p
cand={r['candidate_id']:g(r['party']) for r in L('candidates.json.gz') if r['election_id']=='vic2022'}
bt={r['booth_id']:r for r in L('booths.json.gz') if r['election_id']=='vic2022' and r['booth_type']=='ordinary'}
nk=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
B22=collections.defaultdict(collections.Counter)
for r in L('fp.json.gz'):
  if r['election_id']=='vic2022' and r['booth_id'] in bt: b=bt[r['booth_id']]; B22[(b['contest_id'],nk(b['booth_name']))][cand.get(r['candidate_id'],'?')]+=r['votes']
F=json.load(open('/mnt/user-data/uploads/Election Analyser/site/data/live/latest.json'))['contests']
B26={}
for cid,c in F.items():
  P={x['candidate_id']:g(x['party']) for x in c['candidates']}
  for b in c['booths'].values():
    if b.get('type')=='ordinary' and b.get('fp'):
      d=collections.Counter(); [d.update({P[k]:v}) for k,v in b['fp'].items()]; B26[(cid,nk(b['name']))]=d
keys=[k for k in B26 if k in B22]; print('matched booths',len(keys),'of',len(B26))
sh=lambda c,p:100*c[p]/sum(c.values())
def case(cid,p):
  mine=[k for k in keys if k[0]==cid]; rest=[k for k in keys if k[0]!=cid]
  agg=lambda ks,y: sum((y[k] for k in ks), collections.Counter())
  # state change: matched booths elsewhere, in seats where the party stood both times
  rs=[k for k in rest if B22[k][p]>0 and B26[k][p]>0]
  ch=sh(agg(rs,B26),p)-sh(agg(rs,B22),p)
  then=sh(agg(mine,B22),p); now=sh(agg(mine,B26),p); exp=then+ch
  return dict(seat=cid,party=p,booths=len(mine),then=round(then,2),change=round(ch,2),exp=round(exp,2),now=round(now,2),kept=round(100*now/exp,1))
out=[case('vic-williamstown','COAL'),case('vic-bendigo-west','FFP')]
for o in out: print(o)
json.dump(out,open('dis26_rows.json','w'))
