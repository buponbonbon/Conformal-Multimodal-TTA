# Shared reference review for simultaneous AUROC superiority claims

Supplement to [Claim Audit](../claims/MANUSCRIPT.md), E042–E045. Theoretical results proposed for independent review.

## One review, multiple comparisons

A candidate B must exceed every comparator Aⱼ on the same cases by more than δ. All scores are fixed. Each case costs one unit to review once. The same reviewed label serves all q comparisons. At most r reviewed answers disagree with latent binary labels and every unreviewed answer is unrestricted. Define dⱼ as twice the vector of B minus Aⱼ midranks. For δ=b/10000, the claim requires every feasible z to satisfy

    Mⱼ(z) = 10000 dⱼ·z − 2b p(n−p) > 0,    p = Σ zᵢ.

A single-class assignment violates the rule. For a given plan the universal quantifiers over j and z commute. We therefore test each comparison with the full r. Optimizing the plan independently and taking the largest individual cost gives only a lower bound. The same plan must work on every comparison.

### Proposition 4. Common order and arbitrary numbers of comparators

If a common weak ascending order of the dⱼ exists on the unreviewed indices, the extreme-prefix exchange of [Theorem 3](../claims/FRONTIER.md) simultaneously improves every worst margin. Sort by the sum of the coefficients and verify monotonicity of every row. If the vectors are comparable coordinatewise, equal sums imply identical vectors. In this order the same two-pointer scan with q checks per point is exact for either optimistic or fixed new answers, in O(q[n log n + (m+1)(r+1)² log(n+2)]) time with m unreviewed. The common candidate alone does not imply a common order.

For any fixed integer r≥0 with existing reviews allowed, an input-dependent number of comparators and δ=0.01, deciding whether a joint plan of cost at most k exists is NP-complete, for either optimistic answers or fixed prospective answers. A single B and untied scores suffice.

**Proof.** For Set Cover with s≥1 sets, every element covered by some set, take k≤s without loss of generality. Put L=s+r+1 and n=20L. Use distinct scores in ascending order for B. All comparators exchange L+r disjoint pairs at rank distance L. These fit in the first 4L positions using L parallel swaps in the first block of 2L, then r in the next block. In each pair the lower member is reviewed 0 and the upper member reviewed 1. Each set i gets one adjacent pair after these blocks. Its lower member is reviewed 0 and its upper member unreviewed. For each element j, comparator Aⱼ also swaps precisely the adjacent pairs for sets containing j. All other positions are inert and unreviewed. The fixed-answer version prescribes 1 at each upper set member and 0 at inert positions.

Measure the margin in units of 20000, so each long swap contributes L times the difference in binary labels, and the penalty is 0.01p(n−p)≤L². Let tⱼ count selected upper set members with answer 1 whose sets contain j. Before disagreements the rank term is at least L(L+r)+tⱼ. Any disagreement loses at most L. Thus a cover with positive answers ensures every margin is at least 1. Conversely if some tⱼ=0, assign 0 to all free upper set members and flip r upper long-swap labels to 0. Respect all new reviews, including arbitrary inert answers. The rank term is now exactly L² for j. The number of positives so far is at most L+s. There are at least 16L−2s−k inert positions still free after the set blocks. Choose enough as positive to reach p=10L. The penalty equals L² and the strict claim fails. Therefore the selected positive sets must cover, even if reviews are spent on padding. Construction size is polynomial and a proposed plan is verifiable by Proposition 1. The separate zero-threshold argument uses only adjacent swaps [here](../claims/OVERLAP42.md).

This does not establish hardness for two competitors, nor for an initially empty review history. [E045](../results/E045/checks.json) compares 168 distinct small row configurations with direct pair counts and checks 8,232 cover combinations by recombining row incidences. It does not exhaust arbitrary padding or substitute for external proof review.

### Proposition 5. A computable joint lower bound

For two claims we derive a necessary condition on a fixed prospective answer table a starting with no verified cases. For each row choose a worst unconstrained assignment zⱼ by Proposition 1, with positive count pⱼ. Preselect up to r exceptional cases Eⱼ that will be ignored even if selected. For any proposed S, construct the adversarial labeling by replacing zⱼᵢ with aᵢ on S outside Eⱼ. This labeling is feasible since disagreements occur at most on Eⱼ. Different rows may use different adversaries.

The quadratic penalty term f(p)=−2bp(n−p) is convex. Its two secants through pⱼ on [0,pⱼ] and [pⱼ,n] have slopes −2b(n−pⱼ) and 2bpⱼ. Their maximum through f(pⱼ) upper bounds f everywhere on the domain, also at endpoints. With slope t from one of the two branches define

    gⱼᵢ(t) = max(0, (aᵢ−zⱼᵢ)(10000 dⱼᵢ + t)) outside Eⱼ, and 0 on Eⱼ.

For every successful plan there exists one branch per row such that Σᵢ∈S gⱼᵢ(t) ≥ 1−Mⱼ(zⱼ). This follows by upper bounding the adversarial margin on the branch containing its new positive count and using integer strictness. For each branch pair combine the two inequalities with nonnegative weights (w,10−w), w=0,…,10. Sum the largest combined gains until the required weighted total is reached. Maximize this necessary count over weights, then **minimize** over branch pairs. Take the maximum with the two individual exact fixed-answer costs. The result is a lower bound even with a finite weight grid. The implementation chooses Eⱼ from the top r positive-part tangent gains. Any fixed choice with at most r entries is valid. For n≤30000 and b≤10000, each gain is at most 40000n and combined sums stay within the JavaScript safe integer range.

The upper bound starts with the union of individual plans, prunes low-impact blocks, and tests prefixes ordered by weighted normalized tangent gains. Every retained plan is checked again against both exact worst margins. The interval is deterministic, not a confidence interval. It applies only if the prospective responses are the actual ones. Equal bounds give an optimal plan. No approximation ratio independent of the instance is asserted.

## Results and interpretation

[Locked protocol](PLAN.md) · [Exhaustive test](../results/E042/summary.json) · [Secondary analysis](../results/E043/joint.json)

In 600 small settings all feasibility decisions and interval checks agreed with exhaustive paired comparisons. Among 199 feasible instances, 121 intervals closed, 47 improved the maximum of the single costs, and 15 returned a smaller plan than the pruned union. Configurations are correlated and were designed for correctness testing.

DenseNet-121 against both EfficientNet-B0 and ResNet-50. Fixed responses equal the public reference labels used in E034. No prospective adjudication took place.

| Table | r | Max single | Joint lower | Feasible upper | Union | Pruned union | Gap / upper |
|---|---:|---:|---:|---:|---:|---:|---:|
| Kermany | 1 | 233 | 287 | 303 | 313 | 304 | 5.28% |
| RSNA | 1 | 9979 | 12454 | 12916 | 14221 | 13101 | 3.58% |
| Kermany | 0 | 213 | 263 | 276 | 291 | 276 | 4.71% |
| RSNA | 0 | 9970 | 12442 | 12902 | 14209 | 13089 | 3.57% |

At r=1 an RSNA budget of 11000 can support either individual comparison but provably cannot support both under the same answer assumptions. Even 12000 is insufficient. The improved feasible plan saves 185 cases versus the pruned control on RSNA and one on Kermany. Only RSNA met the predeclared savings and gap criteria. No user-time benefit or patient-care effect follows from these figures.

## Overlap and intended claim

The shared logical formulation reduces to constrained multicover. Hitting-set duality, Set Cover hardness in unrestricted incidence systems, secants of convex functions and weighted aggregation are familiar. The specific questions for external review are whether previous work already realizes the shared-reference restriction with one untied candidate at positive margin and whether stronger known relaxations dominate the two-branch bound. See [overlap memo](../claims/OVERLAP42.md). The secondary analyses reuse E034 subjects. They cannot validate population effects or establish priority. The strongest defensible empirical statement concerns the budget shortfall from planning multiple comparisons separately.
