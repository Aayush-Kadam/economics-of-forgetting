"""Binary policy representations must not change model arithmetic."""
from decimal import Decimal
from fractions import Fraction as F

import pytest
import numpy as np
from economics_of_forgetting.attention_equilibrium import (
    AttentionParameters, evaluate_policy, worker_best_response,
    institution_best_response,
)


POLICIES = [(0,0,1), (0.,0.,1.), (False,False,True),
            (F(0),F(0),F(1)), (Decimal(0),Decimal(0),Decimal(1)),
            tuple(np.int64(v) for v in (0,0,1)),
            tuple(np.float32(v) for v in (0,0,1)),
            tuple(np.float64(v) for v in (0,0,1))]


@pytest.mark.parametrize('policy', POLICIES)
def test_equivalent_action_types_worker_effort(policy):
    p=AttentionParameters(prior=.3,productivity=.4,accuracy=.8,attention=1e-50,
                        cost=.5,beta=.5,private_value=1e-300,effort_cost=1e-320)
    expected=worker_best_response(p,(0,0,1))
    assert expected > 0
    assert worker_best_response(p,policy) == expected


@pytest.mark.parametrize('policy', POLICIES)
def test_equivalent_action_types_utility_before_probability_rounding(policy):
    p=AttentionParameters(prior=1e-100,productivity=0,accuracy=.9999999999999999,
                        attention=5e-324,cost=0,beta=.5,private_value=1e308,effort_cost=1)
    expected=evaluate_policy(p,(0,0,1))
    assert expected['worker_utility'] > 0 and expected['acceptance'] == 0
    got=evaluate_policy(p,policy)
    assert got == expected
    assert all(type(a) is int for a in got['policy'])


@pytest.mark.parametrize('policy', [(0,1), (0,1,0,1), (0,1,.5), (0,1,2),
                                    (0,1,float('nan')), (0,1,'1'), (0,1,1+0j),
                                    (0,1,[1]), (0,1,Decimal("sNaN")), None])
def test_malformed_binary_actions_rejected(policy):
    p=AttentionParameters()
    for f in (worker_best_response, evaluate_policy):
        with pytest.raises(ValueError):
            f(p,policy)


def test_reported_institution_decision_is_conditional_on_rounded_effort():
    p=AttentionParameters(prior=.11439812537861263,productivity=.1417277272438089,
        accuracy=.5531828428063881,attention=.8161159653509856,cost=.1417601301681779,
        beta=.95,private_value=2,effort_cost=1)
    e=F(p.beta)*F(p.private_value)*F(p.attention)*(2*F(p.accuracy)-1)*F(p.productivity)/F(p.effort_cost)
    rounded=worker_best_response(p,(0,0,1))
    assert F(rounded)<e
    h=F(p.prior)+F(p.productivity)*e
    good_high=F(p.accuracy)*h; good_low=(1-F(p.accuracy))*(1-h)
    assert (1-F(p.cost))*good_high >= F(p.cost)*good_low
    # The declared diagnostic evaluates the represented rounded effort, not e.
    assert institution_best_response(p,rounded)[2] == 0


@pytest.mark.parametrize('attention', [0,1])
def test_zero_probability_information_set_has_declared_conditional_rule(attention):
    p=AttentionParameters(prior=.5,productivity=0,accuracy=.8,attention=attention,cost=.5)
    result=evaluate_policy(p,(1,0,1))
    # Conditional posterior rules used even when update/no-update branch is off-path.
    assert result['institution_best_response'] == (1,0,1)
    assert result['acceptance'] == pytest.approx(1 if attention==0 else .5)
