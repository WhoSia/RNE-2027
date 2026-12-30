"""Exact saturated receiving supply for the closed downstream CTM link."""
import itertools
import math
import random
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"20261224"/"ctm"))
import ctm


def supply(v,H,Q=ctm.Q):
    """Min-plus prefix formula; vacancies at the start of the first step."""
    if H<0 or not v:
        raise ValueError("positive link length and nonnegative horizon required")
    prefix=0.0
    result=Q*H
    for k,x in enumerate(v,1):
        prefix+=x
        if k<=H:
            result=min(result,prefix if k==len(v) else prefix+Q*(H-k))
    return result


def actual(v,H):
    link=ctm.Link(ctm.LinkSpec(len(v)))
    link.n=[ctm.N-x for x in v]
    total=0.0
    for t in range(H):
        room=link.room()
        link.step(t,exit_open=False)
        link.add(room)
        total+=room
        assert all(-1e-9<=n<=ctm.N+1e-9 for n in link.n)
    assert math.isclose(sum(link.n),len(v)-sum(v)+total,abs_tol=1e-8)
    return total


def verify():
    nfull=0
    for C in range(1,9):
        for v in itertools.product((0.,.5,1.),repeat=C):
            for H in range(2*C+3):
                got,expected=actual(v,H),supply(v,H)
                assert math.isclose(got,expected,abs_tol=1e-8),(v,H,got,expected)
                nfull+=1
    rng=random.Random(20261230)
    nr=3000
    maxerr=0.
    for _ in range(nr):
        C=rng.randint(1,40)
        v=tuple(rng.random() for _ in range(C))
        H=rng.randint(0,2*C+2)
        got,expected=actual(v,H),supply(v,H)
        maxerr=max(maxerr,abs(got-expected))
        assert math.isclose(got,expected,abs_tol=1e-8),(v,H,got,expected)
    a=(1.,1.,0.,0.,0.)
    b=(0.,0.,0.,1.,1.)
    assert sum(a)==sum(b) and actual(a,2)==1 and actual(b,2)==0
    print("half-integral cases",nfull,"continuous cases",nr,"max error",maxerr)
    print("same vacancy witness at H=2:",actual(a,2),actual(b,2))


if __name__=="__main__":
    verify()
