"""Source-pinned synthetic paired experiment; not a road controller."""
from collections import defaultdict
from dataclasses import replace
from itertools import product
from pathlib import Path
import hashlib, json, pickle, random
from dual_lane_v11 import DualConfig,run
from spatial_v10 import Config

TRAIN=tuple(range(120101,120109)); TEST=tuple(range(120109,120117))
PARTS=('G','GT','GTH','GTR','GTHR','Gzones')
FIELDS=('outside_vehicle_seconds','upstream_vehicle_seconds','receiver_vehicle_seconds')
def tape(seed,share,family):
    rng=random.Random(seed); labels=['L']*int(36*share)+['S']*(36-int(36*share));rng.shuffle(labels)
    clock=random.Random(seed+1000000)
    ts=[4*i+clock.randrange(4) for i in range(36)] if family=='dispersed' else [16*(i//4)+i%4 for i in range(36)]
    return tuple(zip(ts,labels))
def bucket(n):return 0 if n==0 else 1 if n<=3 else 2
def features(c,cp):
    s=cp['state']; a,b,p,r=s['A'],s['B'],s['pocket'],s['receiver'].occupied
    o=sum(map(len,s['outside'].values())); k=int(c.base.pocket_length_m/c.base.cell_m);cap=c.receiver_slots
    n=o+len(a)+len(b)+len(p)+len(r)
    return {'G':[k,cap,c.downstream_offset_s], 'T':[0 if n<8 else 1 if n<16 else 2], 'H':[int(a.get(-k-1,(None,None))[1]=='L'),int(-k in p),int(-1 in p)], 'R':[int(0 in r),int(cap-1 in r),0 if not r else 2 if len(r)==cap else 1], 'zones':[bucket(x) for x in (len(a),len(b),len(p),len(r),o)]}
def key(row,part):
    f=row['features']; groups={'G':('G',),'GT':('G','T'),'GTH':('G','T','H'),'GTR':('G','T','R'),'GTHR':('G','T','H','R'),'Gzones':('G','zones')}
    return tuple(x for g in groups[part] for x in f[g])
def sign(d):return int(d>0)-int(d<0)
def train(rows,part,loss=True):
    fallback=int(sum(r['delta'] for r in rows)>0); sums=defaultdict(int)
    for r in rows:sums[key(r,part)]+=r['delta'] if loss else sign(r['delta'])
    return fallback,{k:(int(v>0) if v else fallback) for k,v in sums.items()}
def predict(model,row,part):
    fixed,table=model; k=key(row,part);return table.get(k,fixed),k in table
def regret(d,a):return max(-d,0) if a else max(d,0)
def evaluate(rows,pred,base):
    rs=[regret(r['delta'],a) for r,(a,_) in zip(rows,pred)]; baseline=[regret(r['delta'],base) for r in rows]
    return dict(n=len(rows),regret=sum(rs),mean=sum(rs)/len(rows),extra_vs_fixed=sum(rs)-sum(baseline),correct=sum(r['delta']!=0 and x==0 for r,x in zip(rows,rs)),non_tied=sum(r['delta']!=0 for r in rows),supported=sum(s for _,s in pred),choose_B=sum(a for a,_ in pred),by_seed={str(seed):sum(x-y for r,x,y in zip(rows,rs,baseline) if r['seed']==seed) for seed in sorted({r['seed'] for r in rows})})
def collect(seeds):
    rows=[]
    for seed,share,family,pocket,cap,onset in product(seeds,(.25,.75),('dispersed','batched'),(7.,28.),(2,4),(0,15)):
        events=tape(seed,share,family)
        b=Config(seed=seed,duration_s=900,cycle_s=60,left_green_s=12,through_green_s=30,clearance_s=3,pocket_length_m=pocket,approach_length_m=140.,cell_m=7.,demand_vph=0,left_fraction=share)
        c=DualConfig(base=b,through_B_share=.5,allow_lane_changes=True,receiver_slots=cap,receiver_mode='cells',downstream_cycle_s=30,downstream_green_s=15,downstream_offset_s=onset)
        cp=run(c,events,checkpoint_at=60); before=pickle.dumps(cp);f=features(c,cp)
        a=run(c,events,resume_from=cp);z=run(c,events,resume_from=cp,phase_overrides=((60,90,'S'),(90,93,'-'),(93,105,'L'),(105,120,'-')))
        assert pickle.dumps(cp)==before
        costs=[sum(r[k] for k in FIELDS) for r in (a,z)]
        for r in (a,z):assert r['generated']==r['remaining']+r['network_out_S']+r['network_out_L']==36
        rows.append(dict(seed=seed,share=share,family=family,pocket=pocket,cap=cap,onset=onset,tape_sha256=hashlib.sha256(json.dumps(events).encode()).hexdigest(),features=f,costs=costs,delta=costs[0]-costs[1],remaining=[a['remaining'],z['remaining']]))
    return rows
def main():
    tr=collect(TRAIN)
    cv={}
    for part in PARTS:
        cv[part]=sum(regret(r['delta'],predict(train([x for x in tr if x['seed']!=s],part),r,part)[0]) for s in TRAIN for r in tr if r['seed']==s)
    chosen=min(PARTS,key=lambda p:cv[p]); models={p:train(tr,p) for p in PARTS}; majority={p:train(tr,p,False) for p in PARTS};fallback=models['G'][0]
    # Freeze before executing holdout.
    frozen=dict(selected=chosen,cv=cv,base=fallback,tables={p:[[list(k),v] for k,v in m[1].items()] for p,m in models.items()},majority_tables={p:[[list(k),v] for k,v in m[1].items()] for p,m in majority.items()})
    Path('FROZEN_ACTION_VALUE.json').write_text(json.dumps(frozen,indent=2)+'\n')
    te=collect(TEST); assert len(tr)==len(te)==256 and not ({r['tape_sha256'] for r in tr}&{r['tape_sha256'] for r in te})
    result=dict(status='SYNTHETIC_UNCALIBRATED',selected=chosen,cv=cv,base=fallback,train_tapes=len({r['tape_sha256'] for r in tr}),test_tapes=len({r['tape_sha256'] for r in te}),uncleared=sum(n>0 for r in tr+te for n in r['remaining']),train_wins=[sum(r['delta']<0 for r in tr),sum(r['delta']>0 for r in tr),sum(r['delta']==0 for r in tr)],test_wins=[sum(r['delta']<0 for r in te),sum(r['delta']>0 for r in te),sum(r['delta']==0 for r in te)],fixed={str(a):evaluate(te,[(a,True)]*len(te),fallback) for a in (0,1)},cost={p:evaluate(te,[predict(models[p],r,p) for r in te],fallback) for p in PARTS},majority={p:evaluate(te,[predict(majority[p],r,p) for r in te],fallback) for p in PARTS})
    # Empirical within-test partition oracle is an optimistic diagnostic, NOT fitted policy performance.
    result['test_partition_floor']={p:sum(regret(r['delta'],predict(train(te,p),r,p)[0]) for r in te) for p in PARTS}
    Path('ACTION_VALUE_ROWS.json').write_text(json.dumps({'train':tr,'test':te},indent=2)+'\n');Path('ACTION_VALUE_RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
