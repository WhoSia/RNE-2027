"""Exact no-exit vacancy propagation identity for frozen ReceivingCells."""
from itertools import product
from collections import deque
from blind import blind_opportunity
import window as w


def first_gap(link):
    return next((i for i in range(link.config.cells) if i not in link.occupied), None)


def run():
    q=deque([(100,0)])
    count=0
    for n in range(1,9):
        for mask in range(1<<n):
            link=w.sl.base.ReceivingCells(w.sl.base.LinkConfig(cells=n,downstream_green_s=0))
            link.occupied={i:(i,0,0) for i in range(n) if mask>>i&1}
            gap=first_gap(link)
            for horizon in range(1,n+2):
                for earliest in (0,horizon-1):
                    assert blind_opportunity("fifo",q,[link],0,earliest,horizon)==(gap is not None and gap<horizon)
                    count+=1
    link=w.sl.base.ReceivingCells(w.sl.base.LinkConfig(cells=20,downstream_green_s=0))
    link.occupied={i:(i,0,0) for i in range(15)}
    assert w.audit.LEGACY("fifo",q,[link])
    assert not blind_opportunity("fifo",q,[link],0,0,15)
    assert blind_opportunity("fifo",q,[link],0,0,16)
    print(count,"exhaustive finite cases and long-link boundary passed")


if __name__=="__main__":
    run()
