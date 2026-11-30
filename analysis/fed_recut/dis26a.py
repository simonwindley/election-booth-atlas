import json,re,collections,statistics as st
nk=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
LA=json.load(open('/mnt/user-data/uploads/Election Analyser/site/data/live/latest.json'))['contests']; LC=json.load(open('/mnt/user-data/uploads/Election Analyser/site/data/live/lc_latest.json'))['regions']
g=lambda p:'COAL' if p in('LIB','NAT') else p
lcb={}
for r in LC.values():
  G={x['group_id']:g(x['party'] or 'OTH') for x in r['groups']}
  for b in r['booths'].values():
    if b.get('type')=='ordinary' and b.get('fp'):
      d=collections.Counter(); [d.update({G.get(k,'OTH'):v}) for k,v in b['fp'].items()]; lcb[(r['region_id'],nk(b['name']))]=d
byname=collections.defaultdict(list)
for (rid,k),d in lcb.items(): byname[k].append(d)
def ratio(cid,p):
  c=LA[cid]; P={x['candidate_id']:g(x['party']) for x in c['candidates']}
  la=collections.Counter(); lc=collections.Counter(); n=0
  for b in c['booths'].values():
    k=nk(b['name'])
    if b.get('type')=='ordinary' and b.get('fp') and len(byname.get(k,[]))==1:
      for kk,v in b['fp'].items(): la[P[kk]]+=v
      lc+=byname[k][0]; n+=1
  if not n or not sum(la.values()) or not lc[p]: return None
  a=100*la[p]/sum(la.values()); u=100*lc[p]/sum(lc.values()); return a,u,a/u,n
out={}
for p,seat in (('ONP','vic-preston'),('COAL','vic-williamstown'),('FFP','vic-bendigo-west')):
  rs={cid:ratio(cid,p) for cid,c in LA.items() if any(g(x['party'])==p for x in c['candidates'])}
  rs={k:v for k,v in rs.items() if v}
  others=[v[2] for k,v in rs.items() if k!=seat]; med=st.median(others)
  a,u,r,n=rs[seat]; rank=sorted(v[2] for v in rs.values()).index(r)+1
  print(p,seat,'LA %.1f LC %.1f ratio %.2f | others median %.2f (n=%d) | kept %.0f%% | rank %d of %d | booths %d'%(a,u,r,med,len(others),100*r/med,rank,len(rs),n))
  out[seat]=dict(la=a,lc=u,exp=u*med,kept=100*r/med,n=len(others))
json.dump(out,open('dis26a.json','w'))
