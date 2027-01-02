# Exact mixed attention equilibrium (restricted research extension)

This additive module does not modify the original record-persistence paper,
historical output, mechanical-score model, or the prior rounded-effort
pure-policy attention diagnostic. It describes a separate, two-period binary
quality screening model with hidden effort and noncommitted institutional
acceptance. No empirical claim, policy advice, universal welfare claim,
dynamic stability conclusion, or arbitrary private-information theorem.

## Assumptions and result

All primitives are exact integers or rational Fractions. Prior quality
probability p and positive effort productivity g satisfy 0 < p < p+g < 1.
Signal accuracy s lies strictly in (1/2,1); attention q, acceptance cost c,
and discount beta lie strictly in (0,1); private benefit V and quadratic
effort cost k are positive. A worker chooses e in [0,1], giving quality
probability h=p+g*e. A risk-neutral one-period institution observes no
signal (N) with probability 1-q, or the noisy binary signal (B,G).
It accepts iff the posterior net payoff is positive, rejects iff negative,
and can use any behavioral acceptance probability on an exact payoff tie.
All information sets occur with positive probability in this strict domain.
The worker chooses a unique best response to a fixed institutional policy;
there is no voluntary exit, wage bargaining, screening commitment, or
endogenous choice of attention.

Set D=beta*V*q*(2*s-1)*g/k and E=min(D,1). The equality cutoffs on h are

    G = c*(1-s)/((1-c)*s+c*(1-s))
    N = c
    B = c*s/((1-c)*(1-s)+c*s)

with G < N < B. Define eG=(G-p)/g and eB=(B-p)/g. The complete equilibrium
effort set is the union of:

- 0 when p<=G or p>=B;
- eG when 0<=eG<=E;
- ep=min(E,eB) when eB>=0, 0<=ep<=E and p+g*ep>=G.

Coincident efforts are deduplicated. For each effort the exact institution
policy face has coordinates (N,B,G); each is fixed at rejection/acceptance
by the posterior sign, or an interval at indifference. Imposing
e=clip(D*(aG-aB),0,1) restricts the sole possible free coordinate. The module
returns closed rational interval endpoints; a face can be a point.

Existence follows because zero is feasible outside (G,B) and the active
branch is feasible inside. There are at most three distinct effort levels.
If p<G and 0<eG<1, when E first reaches eG the first positive effort
(second total) becomes feasible, and when E>eG three distinct efforts
appear. If eG=1, E can never exceed it: even above an attainable attention
threshold only {0,1} remains. If eG>1 the positive branch is unreachable.
The upper active effort is capped by eB (bad-signal indifference) or 1,
so stronger attention need not increase effort at that boundary.
No equilibrium selection or stability is implied.

## Reproduction and scope

Run the test module with the repository's existing environment:

    python -m pytest -q tests/test_mixed_attention_equilibrium.py

The frozen test specification includes 3,024 Cartesian configurations,
2,520 within the declared domain, an independently expressed affine
payoff-root and policy-vertex reference, direct utility comparisons,
and exact threshold, saturation, and refusal controls. A preceding
independent private BigInt audit verified 2,520 admissible grid cases and
3,030 policy vertices. The source-only integration still requires native
candidate and unchanged baseline test execution. These finite controls
do not prove the theorem, external validity, economic originality, or a
production claim.

The existing 3,200-comparison pure-policy attention diagnostic is a
distinct result using represented rounded effort and a fixed tie-accept
rule, and is not reclassified by this extension.

## Closely related prior work

Generic investment/screening feedback and multiplicity are established,
not claimed novel here. See Coate and Loury (1993), "Will Affirmative-Action
Policies Eliminate Negative Stereotypes?", American Economic Review 83,
1220-1240 ([paper](https://cpi.stanford.edu/_media/pdf/Reference%20Media/Coate%20and%20Loury_1993_Discrimination%20and%20Prejudice.pdf));
Hayashi (2019), "Self-fulfilling regression and statistical discrimination",
International Journal of Economic Theory 15, 289-295
([DOI](https://doi.org/10.1111/ijet.12190)); and "Equilibrium Screening and
Categorical Inequality" (2023), American Economic Journal: Microeconomics
([DOI](https://doi.org/10.1257/mic.20210391)), which studies endogenous
screening. This extension is a specialized exact computational
correspondence with explicit randomization and saturation, not a claim of
priority over those wider theories.
