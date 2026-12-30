# Closed-link CTM receiving supply: exact prefix formula

Date: 2026-12-30. AI-assisted mathematical derivation and computational check; not a field measurement or a claim of literature novelty.

## Setting and result

Use the existing synchronous CTM in `20261224/ctm/ctm.py` at baseline `fd2f4f2`, with N=1, Q=0.5, C≥1 cells, an always-closed exit, no competing entry, and saturated entry demand every tick. Let v_i=1−n_i be the initial vacancies of cell i (numbered 1 to C from upstream), V_k=Σ_{i=1}^k v_i, and H be an integer number of steps.

The cumulative amount F(H) admitted is exactly the minimum of:

- QH;
- V_k+Q(H−k) for every 1≤k≤min(H,C−1);
- V_C if H≥C.

This is a spatial receiving envelope, not the travel-time-optimal control policy. Total free space alone gives only the upper bound min(QH,V_C).

## Proof

Index the upstream gate by 0, the downstream boundary by C, and denote cumulative upstream-directed vacancy flow over boundary i at time t by Y_i(t). In particular Y_0=F, Y_C=0, and Y_i(0)=0. Cell i+1 has vacancy v_{i+1}+Y_{i+1}(t)−Y_i(t). For 1≤i<C the synchronous sending/receiving rule implies

    Y_i(t+1)=min(Y_i(t)+Q,
                 v_{i+1}+Y_{i+1}(t),
                 N−v_i+Y_{i−1}(t)).

At i=0 omit the last term (saturated entry); at i=C use the fixed boundary Y_C=0. Unrolling this recursion backward gives a minimum over paths from (0,H) ending at time zero or at boundary C. Each step decreases time by one. Waiting costs Q; moving right across edge i→i+1 costs v_{i+1}; moving left costs N−v_{i+1} across that same edge. Any excursion which returns over an edge can be reduced by replacing nested pairs of opposite moves with two waits, since their joint cost N equals 2Q. Thus for paths not reaching C there is an equal-cost path with k right moves and H−k waits; its cost is V_k+Q(H−k), where 0≤k≤min(H,C−1). All such paths exist. A path reaching C requires H≥C; its cost is at least V_C because all weights are nonnegative and all C edges must be traversed rightward. The direct C-step path attains V_C and terminates at the fixed boundary. Taking the minimum proves the expression, including C=1 or H=0.

## Numerical check

Run from the repository root:

    python research/t2/analysis/20261230/ctm_supply/check_supply.py

Observed stdout:

    half-integral cases 177144 continuous cases 3000 max error 1.0658141036401503e-14
    same vacancy witness at H=2: 1.0 0.0

The exhaustive grid uses C=1..8, v_i∈{0,0.5,1}, H=0..2C+2; the continuous sample uses C=1..40, H=0..2C+2 and RNG seed 20261230. All cases passed the 1e−8 numerical tolerance, including mass balance and cell bounds in the simulated implementation. This is a code-level check against the existing model, not an independent physical validation.

## Constructive counterexample to a count-only forecast

C=5, H=2: A has v=(1,1,0,0,0), B has v=(0,0,0,1,1). Both have the same total vacancy 2; a count-only estimate min(QH,V_C) gives 1 for both. The exact admitted amounts are 1 and 0. Empty space beyond the causal propagation horizon is not instantly usable.

## Next falsification gate

Keep the 10 s GD-23 residual unresolved. Before integrating the envelope into a controller, separately preregister an open-exit / competing-demand extension, compare with the existing count and CTM forecasts on identical seeds and state snapshots, and check computational cost and delay outcomes. A closed-exit exact envelope cannot be substituted for a green-exit forecast without a new derivation.
