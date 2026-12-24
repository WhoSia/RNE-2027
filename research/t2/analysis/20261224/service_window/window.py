"""Decision offset and conditional service opportunity; original discharge unchanged."""
import csv
import sys
from copy import copy
from collections import deque
from itertools import islice, product
from multiprocessing import Pool
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "admission_audit"))
import audit
sl = audit.sl
SLOT = 15
SEEDS = range(490, 498)
VARIANTS = ("L", "E", "S")


def opportunity(lane, queue, links, t, earliest, horizon):
    """Known current vehicles only; no actual future arrivals or alternate rollout."""
    if not queue or earliest >= t + horizon:
        return False
    targets = {k for _, k in islice(queue, 1 if lane == "fifo" else sl.CU)}
    for k in targets:
        source = links[k]
        shadow = copy(source)
        shadow.occupied = dict(source.occupied)
        shadow.exits = []
        for dt in range(horizon):
            if dt:
                shadow.tick(t + dt)
            if t + dt >= earliest and 0 not in shadow.occupied:
                return True
    return False


def simulate(variant, rule, lane, scenario, offset, seed):
    links = sl.make_links(scenario, 5)
    arr = sl.ab.demand(seed, 500)
    u = sl.dest_draws(seed)
    queues = [deque(), deque()]
    arrived, crossed = [0, 0], [0, 0]
    entered, left, in_queue = [0]*3, [0]*3, [0]*3
    last_dis = [-sl.HEADWAY]*2
    phase, ready_at = 0, 0
    out = dict.fromkeys(("wait", "upstream", "blocked_s", "behind_s",
                         "wait_S", "wait_T", "wait_B"), 0)
    for t in range(sl.HORIZON):
        for k in (sl.S, sl.T, sl.B):
            if links[k].tick(t) is not None:
                left[k] += 1
        for a in (0, 1):
            if arr[t][a]:
                k = sl.B if a == 1 else (sl.S if u[arrived[0]] < .5 else sl.T)
                queues[a].append((arrived[a], k))
                in_queue[k] += 1
                arrived[a] += 1
        if t and t % SLOT == offset:
            def can(a):
                if variant == "L":
                    return audit.LEGACY(lane, queues[a], links)
                if variant == "E":
                    return audit.exact(lane, queues[a], links)
                earliest = max(t, last_dis[a] + sl.HEADWAY, ready_at if a == phase else t)
                return opportunity(lane, queues[a], links, t, earliest, SLOT)
            available = [can(a) for a in (0, 1)]
            pick = max((0,1), key=lambda a: (round(sl.weight(rule, queues[a],links),9),
                                              available[a], a == phase))
            if not available[pick] and available[1-pick]:
                pick = 1-pick
            if pick != phase:
                phase, ready_at = pick, t  # fixed zero lost time
        if t >= ready_at and queues[phase] and t-last_dis[phase] >= sl.HEADWAY:
            k, blocked, behind = sl.discharge(lane, queues[phase], links, t, phase)
            if k is not None:
                in_queue[k] -= 1
                entered[k] += 1
                crossed[phase] += 1
                last_dis[phase] = t
            out["blocked_s"] += blocked
            out["behind_s"] += behind
        up = sum(map(len,queues))
        out["upstream"] += up
        out["wait"] += up + sum(map(len,links))
        for name,k in (("wait_S",sl.S),("wait_T",sl.T),("wait_B",sl.B)):
            out[name] += in_queue[k]+len(links[k])
    for a in (0,1):
        assert arrived[a] == len(queues[a])+crossed[a]
    for k in (sl.S,sl.T,sl.B):
        assert entered[k] == len(links[k])+left[k]
        assert in_queue[k] == sum(1 for q in queues for _,j in q if j==k)
    out["left"] = sum(left)
    out["crossed"] = sum(crossed)
    return out


def controls():
    for variant, lane, scenario, rule in product(("L","E"),sl.LANES,("one_block","two_block"),("g0","g1")):
        expected = audit.simulate("legacy" if variant=="L" else "exact",rule,lane,.5,scenario,5,500,0,490)
        got=simulate(variant,rule,lane,scenario,0,490)
        assert got == {k:expected[k] for k in got}, (variant,lane,scenario,rule)
    cfg=sl.base.LinkConfig(cells=2,downstream_green_s=0)
    link=sl.base.ReceivingCells(cfg)
    q=deque([(2,0)])
    link.accept((0,0,0))
    before=(link.snapshot(),link.last_exit,list(link.exits),link.max_occupied)
    assert not audit.exact("fifo",q,[link])
    assert opportunity("fifo",q,[link],0,0,2)
    assert before == (link.snapshot(),link.last_exit,list(link.exits),link.max_occupied)
    link.tick(1)
    link.accept((1,0,1))
    assert not opportunity("fifo",q,[link],1,1,15)
    assert not opportunity("bypass",deque(),[link],1,1,15)
    print("16 parity cases and four forecast controls passed",flush=True)


def cell(cond):
    lane,scenario,offset,rule=cond
    rows=[]
    for seed,variant in product(SEEDS,VARIANTS):
        rows.append(dict(lane=lane,scenario=scenario,offset=offset,rule=rule,seed=seed,variant=variant,
                         **simulate(variant,rule,lane,scenario,offset,seed)))
    head=dict(lane=lane,scenario=scenario,offset=offset,rule=rule)
    by={(r["seed"],r["variant"]):r for r in rows}
    for metric in ("wait","upstream","blocked_s","behind_s","left"):
        for v in VARIANTS:
            head[f"{metric}_{v}"]=mean(by[s,v][metric] for s in SEEDS)
        for a,b in (("E","L"),("S","L"),("S","E")):
            head[f"{metric}_{a}_minus_{b}"]=mean(by[s,a][metric]-by[s,b][metric] for s in SEEDS)
    return rows,head


def write(name,rows):
    with (HERE/name).open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def run():
    controls()
    conds=list(product(sl.LANES,("one_block","two_block"),(0,3,6,9,12),("g0","g1")))
    with Pool(4) as pool:
        res=pool.map(cell,conds)
    write("runs.csv",[r for rows,_ in res for r in rows])
    write("contrasts.csv",[c for _,c in res])
    print(len(conds)*len(SEEDS)*len(VARIANTS),"runs")


if __name__=="__main__":
    run()
