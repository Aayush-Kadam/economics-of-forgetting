"""Restricted binary-quality acceptance equilibrium with stochastic record attention.

A separate two-period model; does not replace the mechanical-score paper model.
Hidden effort, competitive one-period institution, risk-neutral worker.
Institution decisions use conditional posteriors at the represented rounded
worker effort, including the limiting Bayesian rule for information sets
with zero realized probability (attention=0 or attention=1).
"""
from dataclasses import dataclass
from itertools import product
import math
from fractions import Fraction
from decimal import Decimal
from numbers import Real


@dataclass(frozen=True)
class AttentionParameters:
    prior: float = .3
    productivity: float = .4
    accuracy: float = .8
    attention: float = .5
    cost: float = .5
    beta: float = .95
    private_value: float = 2.
    effort_cost: float = 1.

    def validate(self):
        v = tuple(vars(self).values())
        if not all(math.isfinite(x) for x in v):
            raise ValueError("Primitives must be finite")
        if not 0 < self.prior < 1 or not 0 <= self.productivity < 1 - self.prior:
            raise ValueError("Quality probability must remain strictly between zero and one")
        if not .5 <= self.accuracy < 1 or not 0 <= self.attention <= 1:
            raise ValueError("Invalid signal accuracy or attention")
        if not 0 <= self.cost <= 1 or not 0 < self.beta < 1:
            raise ValueError("Invalid institution cost or discount")
        if not self.private_value >= 0 or not self.effort_cost > 0:
            raise ValueError("Invalid worker value or effort cost")


def _normalize_policy(policy):
    """Canonical integer actions prevent Fraction × float arithmetic demotion."""
    try:
        actions = tuple(policy)
    except TypeError as exc:
        raise ValueError("Policy must be three binary actions") from exc
    if len(actions) != 3 or any(
        not isinstance(x, (Real, Decimal))
        or (isinstance(x, Decimal) and not x.is_finite())
        or x not in (0, 1) for x in actions
    ):
        raise ValueError("Policy must be three binary actions")
    return tuple(int(x) for x in actions)


def worker_best_response(p, policy):
    """Policy=(accept without update, accept bad signal, accept good signal)."""
    p.validate()
    policy = _normalize_policy(policy)
    derivative = (Fraction(p.beta)*Fraction(p.private_value)*Fraction(p.attention)
                  *(2*Fraction(p.accuracy)-1)*Fraction(p.productivity)*(policy[2]-policy[1]))
    return float(min(Fraction(1), max(Fraction(0), derivative/Fraction(p.effort_cost))))


def _joint_masses(p, effort):
    p.validate()
    if not math.isfinite(effort) or not 0 <= effort <= 1:
        raise ValueError("Effort must be in [0,1]")
    h = Fraction(p.prior) + Fraction(p.productivity) * Fraction(effort)
    low = 1-h
    s = Fraction(p.accuracy)
    return ((h, low), ((1-s)*h, s*low), (s*h, (1-s)*low))


def institution_posteriors(p, effort):
    # Rounded diagnostics only; decisions compare the joint masses exactly.
    return tuple(float(high/(high+low)) for high, low in _joint_masses(p, effort))


def institution_best_response(p, effort):
    """Accept iff conditional quality >= cost (ties accept; rounded effort)."""
    c = Fraction(p.cost)
    return tuple(int((1-c)*high >= c*low) for high, low in _joint_masses(p, effort))


def evaluate_policy(p, policy):
    policy = _normalize_policy(policy)
    e = worker_best_response(p, policy)
    joint = _joint_masses(p, e)
    q, cost = Fraction(p.attention), Fraction(p.cost)
    info_weights = (1-q, q, q)
    posteriors = institution_posteriors(p, e)
    h = posteriors[0]
    acceptance_fraction = sum(w*a*(high+low) for w,a,(high,low) in zip(info_weights,policy,joint))
    accept = float(acceptance_fraction)
    institution = float(sum(w*a*((1-cost)*high-cost*low) for w,a,(high,low) in zip(info_weights,policy,joint)))
    worker = float(Fraction(p.beta)*Fraction(p.private_value)*acceptance_fraction
                   - Fraction(p.effort_cost)*Fraction(e)**2/2)
    return {"policy": tuple(policy), "effort": e, "quality_probability": h,
            "acceptance": accept, "institution_surplus": institution,
            "worker_utility": worker, "posteriors": posteriors,
            "institution_best_response": institution_best_response(p,e)}


def pure_equilibria(p):
    """Enumerate eight integer policies under the declared conditional rule.

    No exact unrounded, mixed, general off-path, or uniqueness claim.
    """
    p.validate()
    result = []
    for policy in product((0,1), repeat=3):
        row = evaluate_policy(p,policy)
        if row["institution_best_response"] == policy:
            result.append(row)
    return result
