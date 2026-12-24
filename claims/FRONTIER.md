# Exact review budgets for partially verified AUROC claims

## Question

Before paying for more reviews, can any possible sequence of answers yield a certificate within the available budget? In [Proposition 2](MANUSCRIPT.md) a single violating assignment gave a necessary bound. We now optimize over the entire family for **one fixed contrast**. This extension uses the same absolute residual-error cap r after every query, distinct cases with identical cost, a fixed direction and threshold δ≥0, and no change to earlier reviews. It does not solve the joint multi-panel problem. Multiple panels may require incompatible review sets.

Let the existing review state have entries 0, ?, 1. A completion plan replaces some question marks with proposed review answers. The true labels may still differ from up to r of all reviewed entries, old and new. For a given plan, success means the exact margin in Proposition 1 is strictly positive for every allowed true labeling. Define K★ as the minimum number of new reviews over all successful plans, infinity if none exists. Define K(a) similarly when answers on newly selected cases must match a fixed vector a. Thus K★ ≤ K(a). With the unknown actual answers a, even a successful adaptive policy must spend at least K(a). Substitution of historical labels for a is a forecast only. K★ is attainable for some answers, never a promise of success for all answers.

## Theorem 3. Extreme prefixes suffice

Sort the m unreviewed cases in ascending order of their signed rank coefficients d. For fixed counts x of new zero answers and y of new one answers, assigning zero to the first x and one to the last y maximizes the worst margin. For fixed answer vector a, use instead the first x eligible zeros and last y eligible ones in this order. The rule also applies when d is summed over paired readers with a common denominator.

**Proof.** Consider an inversion of two planned review states on positions i,j with dᵢ≤dⱼ, ordering states by 0 < ? < 1. Swap the states to put them in order. Take any adversarial true labeling feasible after the swap. If the two true labels are equal, keep them. If they are 0,1, swap them back along with the review states. This preserves the disagreement count and moves the positive label to the lower coefficient. If the true labels are 1,0, keep them when reverting the review states. Reverting cannot increase disagreements, as is seen separately for (0,?), (?,1) and (0,1). In each case a feasible labeling before sorting has the same number of positives and no greater margin. Thus the minimum after sorting cannot decrease. Repeated exchanges give the first assertion. For fixed answers, exchange a selected zero only with an earlier unselected eligible zero and a selected one only with a later unselected eligible one. These swaps use the same argument without changing any available answer. This proves the restricted assertion as well. Ties can be broken by case order.

**Monotone scan.** For either construction success persists on increasing x or y within the domain. Adding a review can only shrink the adversarial set for fixed r. Scan x upward, keeping the smallest successful y so far, initially the largest available y. Clip y to m−x. At a failed test every smaller y also fails. At a success decrease y until the next decrement fails. Keep the smallest x+y over successful points. The minimum successful y cannot increase with x when the old point remains feasible. At the triangular boundary the clipped value is already the largest allowed. At most O(m+1) tests are needed because the y pointer never increases. This includes impossible and already certified instances.

**Efficient tests.** Sort existing negatives in ascending and positives in descending coefficient order. Merge only the first r of each with the new selected prefixes for the two adverse flip sums. Store prefixes of coefficients and eligibility counts along the original free order. In any original prefix of length j, the number removed at the low end is min(x, eligible zeros in that prefix). At the high end it is max(0, eligible ones in that prefix minus total eligible ones plus y). In the unrestricted-answer search both eligibility counts equal j and the two removal sets are disjoint. Subtract their sums and counts to recover the remaining prefix in constant time. Binary search the forward difference from Proposition 1 using the remaining count before each original position. The difference is nondecreasing even at deleted positions, so the first nonnegative crossing selects exactly the minimizing retained prefix, up to ties. With n total cases this gives O(n log n + (m+1)(r+1)² log(n+2)) time and O(n) space. With fixed r this is O(n log n). Direct implementations that resort at every point do not have this bound.

**Decision consequence.** If the available additional budget is less than K★, no adaptive policy can issue a valid positive certificate under the stated assumptions. A budget of K★ or greater establishes existence only. When all labels are initially unknown and r=1, a single-witness lower bound may be two even when thousands of reviews are necessary. The optimistic answer vector must never be presented as a target for adjudicators.

## Validation and negative results

[Protocol](FRONTIER_PLAN.md) · [Code](frontier.js) · [Exhaustive checks](../results/E037/summary.json) · [Costs](../results/E038/budgets.csv) · [NIH replay](../results/E041/online.json).

The exhaustive checker evaluated 2,160 small states and both cost definitions using independent pair counts and all compatible labelings. All 4,320 comparisons agreed. In 1,255 states even optimistic certification was impossible. In 98 it was already achieved. The new finite lower bound strictly improved on Proposition 2 in 671 states. These are correlated test cases, not population frequencies.

For r=1 and δ=0.01 with no cases verified, the previous bound was 2 throughout. The following values treat the supplied CNN reference labels as hypothetical review answers only.

| Sample | B over A | K★ | K(historical) | Absolute-rank order |
|---|---|---:|---:|---:|
| Kermany | DenseNet over EfficientNet | 109 | 233 | 435 |
| Kermany | DenseNet over ResNet | 109 | 233 | 435 |
| Kermany | ResNet over EfficientNet | 110 | infeasible | infeasible |
| RSNA | DenseNet over EfficientNet | 6467 | 9979 | 17688 |
| RSNA | DenseNet over ResNet | 6295 | 9876 | 18306 |
| RSNA | ResNet over EfficientNet | 6303 | infeasible | infeasible |

No K★ exceeded the prespecified 25% budget. The operational gate failed. Both searches together took at most 337 ms per CNN setting on this runtime, one timing per setting, excluding input and scoring. No throughput or user-time claim follows.

For the full NIH reader contrast of E028, K★=211, K(historical)=521 and K(adjudicated)=544. The 521-image plan did not certify after actual reviews. E041 then replayed the answer stream one image at a time, rebuilding the historical-label plan each time and querying its largest absolute rank contrast, with the v1 heuristic as fallback. The algorithm saw each adjudicated answer only after selecting its image. Prior aggregate results had already been viewed by the investigator. The replay required 616 images, versus 627 for the single-blocker heuristic, 644 for absolute contrast and 645 for a fixed initial batch continued by absolute contrast. The 11-image improvement over the best control is 1.75%. The 13.24% overhead over the hindsight optimum exceeded the 5% target. Only one full panel was tested with r=1. E029–E031 used six panels and r=0, so their costs are not comparable.

## Scope of the research claim

This result strengthens a single necessary witness bound to an exact possibility test. The ingredients resemble rearrangement inequalities, monotone matrix search, constrained sufficient reasons and value-of-information bounds. Independent prior-art review and proof review remain necessary. The optimization does not estimate latent truth or certify a population effect. The tool can determine when a positive conclusion is impossible within a budget. Clinical utility, better human decisions and reduced user time require prospective evidence. No such claim is made.
