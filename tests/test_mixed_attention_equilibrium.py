"""Pre-frozen synthetic exact mathematical tests; not executed at author freeze."""
from fractions import Fraction as F
from itertools import product
from dataclasses import replace
import unittest

from economics_of_forgetting import mixed_attention_equilibrium as sut

def P(p,g,s,c,q,V,beta=F(1,2),k=1):
    return sut.Params(p,g,s,q,c,beta,V,k)

def reference(p):
    """Independent affine payoff zero roots and vertex intersection construction.
    Never call candidate thresholds, worker, face builder, or solver.
    """
    def masses(e):
        u=p.p+p.g*e
        return ((1-p.c)*u-p.c*(1-u),
                (1-p.c)*(1-p.s)*u-p.c*p.s*(1-u),
                (1-p.c)*p.s*u-p.c*(1-p.s)*(1-u))
    d=p.beta*p.V*p.q*(2*p.s-1)*p.g/p.k
    def effort(a):
        z=d*(a[2]-a[1])
        return F(0) if z<0 else F(1) if z>1 else z
    possible={F(0),F(1),min(F(1),d)}
    lo,hi=masses(F(0)),masses(F(1))
    for a,b in zip(lo,hi):
        if a!=b:possible.add(-a/(b-a))
    result={}
    for e in sorted(possible):
        if e<0 or e>1:continue
        ranges=[(F(0),) if m<0 else (F(1),) if m>0 else (F(0),F(1)) for m in masses(e)]
        hull=set(product(*ranges))
        # Intersect each one-dimensional coordinate edge with binding worker hyperplane.
        # Includes e=0/e=1 inequality boundary and interior equality.
        for j in (1,2):
            if len(ranges[j])!=2:continue
            for base in product(*ranges):
                trial=list(base)
                trial[j]=(base[1]+e/d) if j==2 else (base[2]-e/d)
                if ranges[j][0]<=trial[j]<=ranges[j][-1]:hull.add(tuple(trial))
        feasible={a for a in hull if effort(a)==e}
        if feasible:result[e]=tuple(sorted(feasible))
    return result

def actual(p):
    faces=sut.equilibrium_faces(p)
    assert len({f.effort for f in faces})==len(faces)
    return {f.effort:f.vertices() for f in faces}

def direct_utility(p,e,a):
    n,b,g=a;h=p.p+p.g*e
    acc=(1-p.q)*n + p.q*(b*((1-p.s)*h+p.s*(1-h))+g*(p.s*h+(1-p.s)*(1-h)))
    return p.beta*p.V*acc-p.k*e*e/2

class Tests(unittest.TestCase):
    def assert_equilibrium_parity(self,p):
        a=actual(p);r=reference(p)
        self.assertEqual(a,r)
        self.assertGreaterEqual(len(a),1);self.assertLessEqual(len(a),3)
        for e,vs in a.items():
            for v in vs:
                u=direct_utility(p,e,v)
                for z in (F(0),F(1),max(F(0),e-F(1,1000)),min(F(1),e+F(1,1000))):
                    self.assertGreaterEqual(u,direct_utility(p,z,v))
        return a
    def test_fixed_grid(self):
        count=raw=0;card={1:0,2:0,3:0};vertices=0
        for p,g,s,c,q,V in product((F(1,8),F(1,4),F(1,2),F(3,4)),
                               (F(1,8),F(1,4),F(3,8)),
                               (F(5,8),F(3,4),F(7,8)),
                               tuple(F(i,8) for i in range(1,8)),
                               (F(1,4),F(1,2),F(3,4)),(F(1,2),F(2),F(8),F(32))):
            raw+=1
            if p+g>=1:continue
            a=self.assert_equilibrium_parity(P(p,g,s,c,q,V))
            count+=1;card[len(a)]+=1;vertices+=sum(map(len,a.values()))
        self.assertEqual(raw,3024);self.assertEqual(count,2520)
        print("grid receipt raw valid cardinality vertices",raw,count,card,vertices)
    def test_attention_crossing_interior(self):
        common=P(F(1,8),F(1,4),F(3,4),F(1,2),F(1,8),32)
        for q,expected in ((F(1,8),{F(0)}),(F(1,4),{F(0),F(1,2)}),
                           (F(3,8),{F(0),F(1,2),F(3,4)})):
            self.assertEqual(set(self.assert_equilibrium_parity(replace(common,q=q))),expected)
        center=replace(common,q=F(1,4))
        for off,n in ((-F(1,1000),3),(F(1,1000),1)):
            self.assertEqual(len(self.assert_equilibrium_parity(replace(center,c=center.c+off))),n)
    def test_attention_saturation_and_unreachable(self):
        common=P(F(1,8),F(1,4),F(3,4),F(9,14),F(1,4),32)
        for q,expected in ((F(1,4),{F(0)}),(F(1,2),{F(0),F(1)}),
                           (F(3,4),{F(0),F(1)})):
            self.assertEqual(set(self.assert_equilibrium_parity(replace(common,q=q))),expected)
        a=self.assert_equilibrium_parity(replace(common,q=F(3,4)))
        self.assertEqual(a[F(1)],((F(0),F(0),F(2,3)),(F(0),F(0),F(1))))
        for q in (F(1,4),F(3,4),F(7,8)):
            self.assertEqual(set(self.assert_equilibrium_parity(replace(common,c=F(3,4),q=q))),{F(0)})
    def test_other_policy_faces(self):
        # Interior bad-threshold lottery: p below G*, b0<1, D>b0.
        p=P(F(1,8),F(3,4),F(3,4),F(1,2),F(3,4),8)
        a=self.assert_equilibrium_parity(p)
        self.assertEqual(set(a),{F(0),F(1,6),F(5,6)})
        self.assertEqual(a[F(5,6)],((F(1),F(7,27),F(1)),))
        # Bad threshold at saturation, plus zero at good bound.
        p=P(F(1,4),F(1,2),F(3,4),F(1,2),F(3,4),32)
        a=self.assert_equilibrium_parity(p)
        self.assertEqual(a[F(1)],((F(1),F(0),F(1)),(F(1),F(2,3),F(1))))
        # N tie: no direct incentive effect, interval remains.
        p=replace(p,V=F(8),q=F(1,2))
        a=self.assert_equilibrium_parity(p)
        self.assertEqual(a[F(1,2)],((F(0),F(0),F(1)),(F(1),F(0),F(1))))
        # Exact p=B* and p between thresholds.
        p=P(F(3,4),F(1,8),F(3,4),F(1,2),F(1,2),8)
        self.assertEqual(set(self.assert_equilibrium_parity(p)),{F(0)})
        p=P(F(3,8),F(1,4),F(3,4),F(1,2),F(1,2),2)
        self.assertEqual(set(self.assert_equilibrium_parity(p)),{F(1,16)})
    def test_domain_refusal(self):
        p=P(F(1,8),F(1,4),F(3,4),F(1,2),F(1,2),2)
        for change in ({"p":.125},{"q":True},{"q":0},{"q":1},{"s":F(1,2)},{"c":1},{"V":0},{"g":F(7,8)},{"beta":1},{"k":0}):
            with self.assertRaises(ValueError):replace(p,**change)
        with self.assertRaises(ValueError):sut.worker(p,(F(0),0,.5))

if __name__=="__main__":unittest.main(verbosity=2)
