"""Exact mixed institutional acceptance equilibrium for restricted attention game.

Separate rational specification: does not replace historical floating, tie-accept
pure-policy module or mechanical-record paper. No off-path, welfare, empirical,
dynamic stability, or general equilibrium claim. Institutional lottery only at tie.
"""
from dataclasses import dataclass, fields
from fractions import Fraction as F
from itertools import product

def Q(x):
    if type(x) is int or isinstance(x,F):
        return F(x)
    raise ValueError("Primitives must be exact int or Fraction, not float or bool")

@dataclass(frozen=True)
class Params:
    p:F
    g:F
    s:F
    q:F
    c:F
    beta:F
    V:F
    k:F

    def __post_init__(self):
        for f in fields(self):
            object.__setattr__(self,f.name,Q(getattr(self,f.name)))
        if not (0<self.p<1 and 0<self.g and self.p+self.g<1
                and F(1,2)<self.s<1 and 0<self.q<1 and 0<self.c<1
                and 0<self.beta<1 and self.V>0 and self.k>0):
            raise ValueError("Outside strict interior specification")

    @property
    def D(self):
        return self.beta*self.V*self.q*(2*self.s-1)*self.g/self.k

    @property
    def cutoffs(self):
        c,s=self.c,self.s
        G=c*(1-s)/((1-c)*s+c*(1-s))
        B=c*s/((1-c)*(1-s)+c*s)
        return G,c,B

def clamp(x):
    return min(F(1),max(F(0),x))

def worker(p,policy):
    if not isinstance(p,Params) or len(policy)!=3:
        raise ValueError("Expected Params and (N,B,G) probability tuple")
    N,B,G=map(Q,policy)
    if not all(0<=a<=1 for a in (N,B,G)):
        raise ValueError("Acceptance probabilities outside [0,1]")
    return clamp(p.D*(G-B))

@dataclass(frozen=True)
class Face:
    effort:F
    # Policy coordinates N, B, G; intervals exact closed endpoints.
    bounds:tuple
    def vertices(self):
        return tuple(sorted(set(product(*[(a,b) if a!=b else (a,) for a,b in self.bounds]))))

def _face(p,e):
    G,N,B=p.cutoffs
    h=p.p+p.g*e
    bounds=[(F(0),F(0)) if h<z else (F(1),F(1)) if h>z else (F(0),F(1))
            for z in (N,B,G)]
    free=[i for i,(a,b) in enumerate(bounds) if a!=b]
    # Strict s and h interior guarantee at most one pay-off tie.
    if len(free)>1:
        raise AssertionError("Unexpected tie multiplicity in strict domain")
    if not free or free[0]==0:
        if worker(p,tuple(a for a,b in bounds))!=e:
            raise AssertionError("Projected effort has no institutional face")
    else:
        j=free[0];other=3-j
        fixed=bounds[other][0]
        x=F(0) if e==0 else F(1)/p.D if e==1 else e/p.D
        # Worker accepts differences <=0 at e0, >=1/D at e1, equal e/D interior.
        # Other coordinate fixed; N never enters incentive derivative.
        threshold=fixed+x if j==2 else fixed-x
        if 0<e<1:
            lo=hi=threshold
        elif (e==0 and j==2) or (e==1 and j==1):
            lo,hi=F(0),min(F(1),threshold)
        else:
            lo,hi=max(F(0),threshold),F(1)
        if not 0<=lo<=hi<=1:
            raise AssertionError("Empty policy face for admitted effort")
        bounds[j]=(lo,hi)
    return Face(e,tuple(bounds))

def equilibrium_faces(p):
    if not isinstance(p,Params):
        raise ValueError("Expected Params")
    G,_,B=p.cutoffs
    eG=(G-p.p)/p.g;eB=(B-p.p)/p.g
    E=min(p.D,F(1))
    out=set()
    if p.p<=G or p.p>=B:
        out.add(F(0))
    if 0<=eG<=E:
        out.add(eG)
    ep=min(E,eB)
    if eB>=0 and 0<=ep<=E and p.p+p.g*ep>=G:
        out.add(ep)
    if not out:
        raise AssertionError("Existence violated in strict domain")
    return tuple(_face(p,e) for e in sorted(out))
