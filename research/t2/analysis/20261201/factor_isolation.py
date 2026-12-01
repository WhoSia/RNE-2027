"""Offline synthetic factor contrasts, not a real-road controller."""
from action_value import tape,features,FIELDS
from dual_lane_v11 import DualConfig,run
from spatial_v10 import Config
from itertools import product
from pathlib import Path
import hashlib,json,pickle,statistics
F={'seed':list(range(120201,120209)),'share':[.25,.75],'family':['dispersed','batched'],'pocket':[7.,28.],'cap':[2,4],'onset':[0,15],'alloc':[12,21,30]}
EXPECTED={'dual_lane_v11.py':'3fd3596cf68fb5233704e5e12c2b19ef39b1bf48','spatial_v10.py':'ffbf3fc3f8b9a64a819d4f73ce70b264b877e84e','receiving_cells_v15.py':'b078cf215c74b76ace6dffcbcbacab6ae22c3673','split_receiver_v1.py':'b91e1549b89de61e545fcabe6d13a918e707fd33','action_value.py':'706fad9cc353d08ed34ed816a83bcbe40388811e'}
def blob(p):
 b=Path(p).read_bytes();return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
def setup(r):
 b=Config(seed=r['seed'],duration_s=900,cycle_s=60,left_green_s=12,through_green_s=30,clearance_s=3,pocket_length_m=r['pocket'],approach_length_m=140.,cell_m=7.,demand_vph=0,left_fraction=r['share'])
 return DualConfig(base=b,through_B_share=.5,allow_lane_changes=True,receiver_slots=r['cap'],receiver_mode='cells',downstream_cycle_s=30,downstream_green_s=15,downstream_offset_s=r['onset']),tape(r['seed'],r['share'],r['family'])
def windows(l,rev):
 f,n=(42-l,'S') if rev else (l,'L');return ((60,60+f,n),(60+f,63+f,'-'),(63+f,105,'L' if rev else 'S'),(105,120,'-'))
def cost(r):return sum(r[k] for k in FIELDS)
def collect():
 rows=[];keys=list(F)[:-1]
 for v in product(*(F[k] for k in keys)):
  r=dict(zip(keys,v));c,e=setup(r);cp=run(c,e,checkpoint_at=60);b=pickle.dumps(cp)
  for l in F['alloc']:
   arms=[run(c,e,resume_from=cp,phase_overrides=windows(l,z)) for z in (False,True)];assert pickle.dumps(cp)==b
   for a in arms:assert a['generated']==a['network_out_L']+a['network_out_S']+a['remaining']==36
   cs=list(map(cost,arms));rows.append(dict(r,alloc=l,delta=cs[0]-cs[1],cost=cs,remaining=[a['remaining'] for a in arms],gate=[a['pocket_block_seconds'] for a in arms],receiver=[a['receiver_denied_attempts'] for a in arms],changes=[a['changes_A_to_B'] for a in arms],tape_hash=hashlib.sha256(json.dumps(e).encode()).hexdigest(),features=features(c,cp)))
 return rows
def stats(rows):
 d=[r['delta'] for r in rows];return dict(n=len(d),A=sum(x<0 for x in d),B=sum(x>0 for x in d),tie=d.count(0),regret_A=sum(max(0,x) for x in d),regret_B=sum(max(0,-x) for x in d),mean_delta=statistics.mean(d),total_A=sum(r['cost'][0] for r in rows),total_B=sum(r['cost'][1] for r in rows))
def pairs(rows,k,a,b):
 others=[x for x in F if x!=k];m={tuple(r[x] for x in others)+(r[k],):r for r in rows};return [(r,m[tuple(r[x] for x in others)+(b,)]) for r in rows if r[k]==a]
def contrasts(rows,k,a,b):
 p=pairs(rows,k,a,b);ds=[y['delta']-x['delta'] for x,y in p];return dict(n=len(ds),reversals=sum(x['delta']*y['delta']<0 for x,y in p),tie_changes=sum((x['delta']==0)!=(y['delta']==0) for x,y in p),mean_change=statistics.mean(ds),mean_abs_change=statistics.mean(map(abs,ds)),by_seed={str(s):statistics.mean(y['delta']-x['delta'] for x,y in p if x['seed']==s) for s in F['seed']})
def illustrative(rows):
 a,b=max(pairs(rows,'alloc',12,30),key=lambda z:(z[0]['delta']*z[1]['delta']<0,abs(z[0]['delta']-z[1]['delta'])));c,e=setup(a);cp=run(c,e,checkpoint_at=60,trace=True);out=[]
 for r in (a,b):
  for rev in (False,True):
   arm=run(c,e,resume_from=cp,phase_overrides=windows(r['alloc'],rev),trace=True);assert cost(arm)==r['cost'][int(rev)]
   out.append(dict(alloc=r['alloc'],order='B' if rev else 'A',cost=cost(arm),frames=arm['frames'][59:121],access=[x for x in arm['access_events'] if 60<=x['t']<120],service=[x for x in arm['service_events'] if 60<=x['t']<120]))
 return dict(context={x:a[x] for x in F if x!='alloc'},deltas=[a['delta'],b['delta']],arms=out,selection='strict reversal preferred, then largest absolute change; retrospective illustration only')
def main():
 assert all(blob(p)==v for p,v in EXPECTED.items());rows=collect();assert len(rows)==768;assert len({tuple(r[k] for k in F) for r in rows})==768
 result=dict(status='SYNTHETIC_UNCALIBRATED',n=len(rows),uncleared=sum(x>0 for r in rows for x in r['remaining']),tapes=len({r['tape_hash'] for r in rows}),alloc={str(l):stats([r for r in rows if r['alloc']==l]) for l in F['alloc']},contrasts={k+':'+str(a)+'->'+str(b):contrasts(rows,k,a,b) for k,v in F.items() if k!='seed' for a,b in zip(v,v[1:])},alloc_extreme=contrasts(rows,'alloc',12,30),by_seed={str(s):stats([r for r in rows if r['seed']==s]) for s in F['seed']})
 demo=illustrative(rows);result['illustration']={k:v for k,v in demo.items() if k!='arms'}
 for name,data in [('FACTOR_ROWS.json',rows),('FACTOR_RESULT.json',result),('FACTOR_DEMO.json',demo)]:Path(name).write_text(json.dumps(data,indent=2)+'\n')
 print(json.dumps(result,indent=2))
if __name__=='__main__':main()
