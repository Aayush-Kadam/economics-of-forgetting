"""Restricted exact-rational boundary checks; not general equilibrium validation."""
from fractions import Fraction as F
from itertools import product
import math
import random

import pytest
from economics_of_forgetting.attention_equilibrium import (
    AttentionParameters, worker_best_response, institution_best_response,
    institution_posteriors, pure_equilibria, evaluate_policy,
)

def test_near_rounded_high_quality():
    p=AttentionParameters(prior=.9999999999999998,productivity=1.6653345369377348e-16,
                         accuracy=.9999999999999998,attention=1,cost=.9,private_value=1e20)
    assert worker_best_response(p,(1,0,1))==1
    assert institution_best_response(p,1)==(1,0,1)
    assert institution_posteriors(p,1)[1]==.8

@pytest.mark.parametrize("cost,expect", [(0,(1,1,1)),(1,(0,0,0))])
def test_cost_endpoints(cost,expect):
    p=AttentionParameters(prior=.9999999999999998,productivity=0,accuracy=.9999999999999998,
                         attention=.5,cost=cost)
    assert institution_best_response(p,0)==expect
    assert [r["policy"] for r in pure_equilibria(p)]==[expect]

def test_exact_ties_accept():
    p=AttentionParameters(prior=.5,productivity=0,accuracy=.5,cost=.5)
    assert institution_best_response(p,0)==(1,1,1)

def test_worker_underflow_before_effort_cost_division():
    p=AttentionParameters(prior=.3,productivity=.4,accuracy=.8,attention=1e-50,
                        cost=.5,beta=.5,private_value=1e-300,effort_cost=1e-320)
    expected=float(F(p.beta)*F(p.private_value)*F(p.attention)*(2*F(p.accuracy)-1)
                   *F(p.productivity)/F(p.effort_cost))
    assert expected>0
    assert worker_best_response(p,(0,0,1))==expected

def test_worker_utility_before_acceptance_probability_rounds():
    p=AttentionParameters(prior=1e-100,productivity=0,accuracy=.9999999999999999,
                         attention=5e-324,cost=0,beta=.5,private_value=1e308,effort_cost=1)
    h,s=F(p.prior),F(p.accuracy)
    expected=float(F(p.beta)*F(p.private_value)*F(p.attention)*(s*h+(1-s)*(1-h)))
    assert expected>0
    result=evaluate_policy(p,(0,0,1))
    assert result["acceptance"]==0
    assert result["worker_utility"]==expected

def test_256_independent_moderate_joint_probability_oracle():
    rng=random.Random(123)
    checked=0
    for _ in range(32):
        p=AttentionParameters(prior=rng.uniform(.05,.7),productivity=rng.uniform(0,.2),
           accuracy=rng.uniform(.5,.98),attention=rng.random(),cost=rng.random(),
           beta=.95,private_value=2,effort_cost=1)
        for a in product((0,1),repeat=3):
            e=min(1.,max(0.,p.beta*p.private_value*p.attention*(2*p.accuracy-1)*p.productivity*(a[2]-a[1])/p.effort_cost))
            h=p.prior+p.productivity*e
            good=p.accuracy*h+(1-p.accuracy)*(1-h)
            post=(h,(1-p.accuracy)*h/(1-good),p.accuracy*h/good)
            w=(1-p.attention,p.attention*(1-good),p.attention*good)
            accept=sum(v*x for v,x in zip(w,a))
            surplus=sum(v*x*(k-p.cost) for v,x,k in zip(w,a,post))
            worker=p.beta*p.private_value*accept-.5*p.effort_cost*e**2
            row=evaluate_policy(p,a)
            assert row["institution_best_response"]==tuple(int(v>=p.cost) for v in post)
            for k,v in zip(("effort","quality_probability","acceptance","institution_surplus","worker_utility"),(e,h,accept,surplus,worker)):
                assert math.isclose(row[k],v,abs_tol=1e-12)
            checked+=1
    assert checked==256
