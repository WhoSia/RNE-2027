"""Clock-blind conservative forecast: assume no downstream exits within window."""
from collections import deque
from copy import copy
from dataclasses import replace
from itertools import product
from multiprocessing import Pool
from statistics import mean
import window as w

ORIGINAL=w.opportunity
VARIANTS=("L","E","S","B")
SEEDS=range(510,518)


def blind_opportunity(lane,queue,links,t,earliest,horizon):
    shadow=[]
    for link in links:
        clone=copy(link)
        clone.config=replace(link.config,downstream_green_s=0,closure_windows=())
        shadow.append(clone)
    return ORIGINAL(lane,queue,shadow,t,earliest,horizon)


def simulate(variant,*args):
    if variant!="B":
        return w.simulate(variant,*args)
    w.opportunity=blind_opportunity
    try:
        return w.simulate("S",*args)
    finally:
        w.opportunity=ORIGINAL


def controls():
    count=0
    q=deque([(123,0)])
    for n,t,mask in ((n,t,m) for n in range(1,5) for t in (0,1,19,20,59)
                     for m in range(1<<n)):
        link=w.sl.base.ReceivingCells(w.sl.base.LinkConfig(cells=n,downstream_green_s=20))
        link.occupied={i:(i,0,0) for i in range(n) if mask>>i&1}
        before=(link.snapshot(),link.last_exit,list(link.exits),link.config)
        for earliest in (t,t+2):
            assert not blind_opportunity("fifo",q,[link],t,earliest,15) or ORIGINAL("fifo",q,[link],t,earliest,15)
            count+=1
        assert before==(link.snapshot(),link.last_exit,list(link.exits),link.config)
    link=w.sl.base.ReceivingCells(w.sl.base.LinkConfig(cells=2,downstream_green_s=60))
    link.accept((0,0,0))
    assert blind_opportunity("fifo",q,[link],0,0,2)
    link.tick(1)
    link.accept((1,0,1))
    assert ORIGINAL("fifo",q,[link],1,1,15)
    assert not blind_opportunity("fifo",q,[link],1,1,15)
    for v in ("L","E","S"):
        args=("g0","fifo","two_block",6,510)
        assert simulate(v,*args)==w.simulate(v,*args)
    assert w.opportunity is ORIGINAL
    print(count,"subset checks, witness and replay controls passed",flush=True)


def cell(cond):
    lane,scenario,offset,rule=cond
    rows=[]
    for seed,v in product(SEEDS,VARIANTS):
        val=simulate(v,rule,lane,scenario,offset,seed)
        rows.append(dict(lane=lane,scenario=scenario,offset=offset,rule=rule,seed=seed,variant=v,**val))
    by={(r["seed"],r["variant"]):r for r in rows}
    head=dict(lane=lane,scenario=scenario,offset=offset,rule=rule)
    for metric in ("wait","upstream","blocked_s","behind_s","left"):
        for v in VARIANTS:
            head[f"{metric}_{v}"]=mean(by[s,v][metric] for s in SEEDS)
        for a,b in (("B","L"),("B","E"),("B","S"),("S","L")):
            head[f"{metric}_{a}_minus_{b}"]=mean(by[s,a][metric]-by[s,b][metric] for s in SEEDS)
    return rows,head


def run():
    controls()
    conds=list(product(w.sl.LANES,("one_block","two_block"),(0,6,12),("g0","g1")))
    with Pool(4) as p:
        result=p.map(cell,conds)
    w.write("blind_runs.csv",[r for rows,_ in result for r in rows])
    w.write("blind_contrasts.csv",[c for _,c in result])
    print(len(conds)*len(SEEDS)*len(VARIANTS),"runs")


if __name__=="__main__":
    run()
