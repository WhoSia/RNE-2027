"""Exact empirical partition risk audit; retrospective, not new holdout."""
import json
from itertools import product
from collections import defaultdict
from action_value import PARTS,key,regret
from pathlib import Path

def floor(groups):
    return sum((sum(abs(d) for d in ds)-abs(sum(ds)))//2 for ds in groups.values())
def report(rows):
    groups={p:defaultdict(list) for p in PARTS}
    for p,g in groups.items():
        for r in rows:g[key(r,p)].append(r['delta'])
    return {p:{'floor':floor(g),'cells':len(g),'mixed_sign_cells':sum(min(ds)<0<max(ds) for ds in g.values()),'positive_net_cells':sum(sum(ds)>0 for ds in g.values())} for p,g in groups.items()}
checks=0
for ds in product(range(-2,3),repeat=4):
    for bits in product((0,1),repeat=4):
        a={0:list(ds)};b=defaultdict(list)
        for i,d in enumerate(ds):b[bits[i]].append(d)
        assert floor(a)==min(sum(regret(d,act) for d in ds) for act in (0,1))
        assert floor(b)<=floor(a)
        assert floor(b)==min(sum(regret(d,act[bits[i]]) for i,d in enumerate(ds)) for act in product((0,1),repeat=2))
        checks+=1
r=json.loads(Path('ACTION_VALUE_ROWS.json').read_text());out={'exhaustive_checks':checks,'train':report(r['train']),'test':report(r['test']),'test_positive_seed_blocks':sorted({x['seed'] for x in r['test'] if x['delta']>0})}
Path('PARTITION_AUDIT.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
