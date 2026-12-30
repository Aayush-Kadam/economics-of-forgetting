"""Analytic local controls: no empirical observation or new benchmark data."""
import math
from dataclasses import replace
import pytest
import numpy as np
from economics_of_forgetting.reputation import reputation_path,recovery_time,continuous_recovery_time
from economics_of_forgetting.m4 import PlannerParameters,misconduct_rate,access,effort_choice
from economics_of_forgetting.dynamic import DynamicState,transition,adverse_bellman_step
from economics_of_forgetting.market import logistic_access
from economics_of_forgetting.parameters import BaselineParameters


@pytest.mark.parametrize("signal,expected",[(.49,math.inf),(.5,1),(.51,1)])
def test_zero_persistence_discrete_threshold_including_equality(signal,expected):
    path=reputation_path(0.,.1,signal,2)
    crossing=np.flatnonzero(path>=.5)
    assert (int(crossing[0]) if len(crossing) else math.inf)==expected
    assert recovery_time(0.,.1,.5,signal)==expected


@pytest.mark.parametrize("phi",[.3,.8,1.])
def test_positive_persistence_equality_never_crosses_in_finite_time(phi):
    assert math.isinf(recovery_time(phi,.1,.5,.5))
    assert math.isinf(continuous_recovery_time(phi,.1,.5,.5))


@pytest.mark.parametrize("phi",[0.,.5,1.])
def test_initially_at_threshold_needs_no_recovery(phi):
    assert recovery_time(phi,.5,.5,.1)==0


@pytest.mark.parametrize("phi",[-.1,1.1,float("nan")])
def test_invalid_persistence_rejected_even_if_already_at_threshold(phi):
    with pytest.raises(ValueError,match="phi must lie"):
        recovery_time(phi,.6,.5,.9)


def test_exact_integer_crossing_not_one_period_late():
    assert recovery_time(.5,0.,.75,1.)==2


def test_planner_zero_persistence_at_equal_signal_uses_one_period_penalty():
    p=PlannerParameters(good_signal=.5,threshold=.5,bad_record=.1)
    # Actual discrete R_1=good_signal=threshold. PV loss is V(1-beta).
    expected=np.clip(1-p.detection_probability*(p.opportunity_value*(1-p.beta)+p.direct_penalty)/p.private_benefit_max,0,1)
    assert misconduct_rate(0.,p)==pytest.approx(expected)


def test_planner_initially_at_threshold_uses_no_delay():
    p=PlannerParameters(good_signal=.4,threshold=.5,bad_record=.5)
    expected=np.clip(1-p.detection_probability*p.direct_penalty/p.private_benefit_max,0,1)
    assert misconduct_rate(.8,p)==pytest.approx(expected)


def test_invalid_reputation_path_parameters_rejected():
    with pytest.raises(ValueError):reputation_path(-.1,.1,.5,2)
    with pytest.raises(ValueError):reputation_path(.5,.1,.5,-1)


def test_actual_bellman_operator_matches_analytic_linear_continuation():
    state=DynamicState(.2,.4,True);phi=.5;rho=.7;alpha=.8;beta=.9;kappa=1.;value=2.
    # E(e) = constant + beta*(1-phi)*alpha*e - .5*kappa*e^2.
    expected_effort=beta*(1-phi)*alpha/kappa
    expected=value*logistic_access(state.reputation,.5,6)-.5*kappa*expected_effort**2+beta*transition(state,expected_effort,phi,rho,alpha).reputation
    val,effort=adverse_bellman_step(state,lambda nxt:nxt.reputation,phi,rho,alpha,beta,kappa,value,grid_size=501)
    assert effort==pytest.approx(expected_effort)
    assert val==pytest.approx(expected)


@pytest.mark.parametrize("changes",[{"phi":1.1},{"rho":-1.},{"alpha":-1.},{"beta":1.},{"kappa":0.},{"horizon":0}])
def test_invalid_baseline_parameter_domain(changes):
    with pytest.raises(ValueError):replace(BaselineParameters(),**changes).validate()


def test_planner_parameter_boundaries_do_not_fake_effort():
    assert effort_choice(.5,.3,.4,0,PlannerParameters())==0
    assert effort_choice(.5,.3,.4,2,PlannerParameters(alpha=0.))==0
    with pytest.raises(ValueError):access(.5,PlannerParameters(opportunity="invalid"))
