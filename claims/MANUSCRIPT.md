# When does a medical AI performance advantage survive imperfect reference review?

## A finite-sample certificate and a replayable audit for paired AUROC comparisons

Working methods paper, E034–E045. Secondary analysis of public prediction tables. Clinical deployment and priority claims remain open.

### Abstract

A higher observed area under the receiver operating characteristic curve (AUROC) can depend on a small number of reference labels. We study whether a prespecified advantage survives arbitrary assignments to unreviewed cases and a bounded number of disagreements with completed reviews. For fixed paired scores we derive an exact integer decision rule, construct a violating assignment when the rule fails, and bound the number of further reviews required to exclude that assignment. In a public chest radiograph test table, changing two of 502 labels could reduce either lead of DenseNet-121 over two comparator networks to at most 0.01. In a second table, the corresponding minima were 286 and 391 of 26,684. The exploratory criterion of susceptibility at 1% in both primary tables was unmet. The offline implementation reproduced exhaustive decisions in 900 small states. The findings quantify conditional vulnerability. They establish neither actual mislabeling nor population superiority.

### 1. Decision and scope

An evaluator considers a fixed claim that model B exceeds A by more than δ on the same n cases. The auditor observes reviewed labels on R. At most r of these may differ from the unknown binary reference. The labels on U, the remaining cases, are unrestricted. Each new review transfers one distinct case from U to R. The same absolute cap r must apply after each transfer. This is an assumption about evidence quality, not an estimate from scores. A cap selected after looking at results supports sensitivity analysis only.

We demand that both classes exist and the claim hold under **every** feasible assignment. One counterexample defeats this certificate. It does not prove the claim false in reality. With no restriction on any reviewed labels, a nontrivial unconditional guarantee is impossible because a single-class assignment is feasible. Even excluding such assignments, complementing every label reverses the sign of a paired AUROC difference.

### 2. Exact rule

Let dᵢ be twice the difference of increasing midranks B minus A. For a label vector z with p positives, the Mann–Whitney identity gives Δ(z)=d·z/[2p(n−p)]. The triangular terms cancel because both models use the same cases. With δ=b/10000 define

    M(z) = 10000 d·z − 2b p(n−p).

At p=0 or n this margin is zero because the ranks have equal sums. Thus min M>0 enforces class existence as well as strict superiority. The minimum of this numerator is a decision statistic. It need not minimize the AUROC difference itself.

**Proposition 1.** Partition R into reviewed negatives and positives. Sort negative coefficients ascending, positive coefficients descending, and U ascending. Let L,H,F be prefix sums in these three orders, each starting at zero. With a reviewed positives and C their coefficient sum, the exact worst margin is

    min 10000 [C + L(u) − H(v) + F(s)] − 2b (a+u−v+s)(n−a−u+v−s)

over feasible nonnegative u,v,s with u+v≤r. Here u and v count reviewed labels changed in the two directions, s counts positives assigned in U.

*Proof.* For fixed counts the denominator is constant. Exchange any selected negative or unreviewed positive for an available case with smaller d in the same group. Apply the reverse exchange to positives being removed. These exchanges cannot increase the margin. The three prefixes attain the bound. For fixed u,v the forward difference in s is 10000 d_(s+1)−2b[n−2(a+u−v+s)−1], nondecreasing for b≥0. Binary search therefore finds a minimum including endpoints. Reconstructing the chosen prefixes gives a witness. Complexity is O(n log n + (r+1)² log(n+2)) time and O(n) space. For multiple fixed contrasts with common labels, a conjunction holds exactly when each contrast passes separately. The witnesses need not coincide. For paired reader averages sum d across readers and multiply the threshold term by their number.

**Proposition 2.** Let h be the fewest reviewed disagreements among violating assignments. At least r−h+1 additional distinct reviews are necessary for certification under any sequence of new answers, including adaptive queries.

*Proof.* Fix a violating assignment using h disagreements. Each further answer adds at most one disagreement with that assignment, leaving it feasible for the first r−h queries. If fewer than r−h+1 cases remain, new reviews alone cannot certify under this model. For this single assignment the bound is attainable when enough unreviewed cases exist and all answers oppose the assignment. It is only a necessary bound for the entire family. It does not apply if adjudicators tighten r, revise older reviews, or establish trusted labels outside the cap. The implementation searches for the first failure by disagreement count separately from the worst margin.

**Connection to earlier work.** With U empty the first failing radius gives the distance to failure, including undefined AUROC. With r=0 the rule reduces to the budget-free missing-label audit in [E029](../a3/DERIVATION.md). E034 separately computes distance among two-class assignments and reports the distance to an undefined AUROC. This distinguishes a clinical margin, a tie and a reversal. Classical ranks, exchange arguments, and certificate or hitting-set reasoning are established tools. The proposed contribution is their joint use for imperfect review with replayable evidence. No claim of first discovery is made.

### 2.1. Sharp cost of a possible certificate

[Theorem 3 and proof](FRONTIER.md) replace the single-witness bound with an exact test for whether *any* future review outcomes could suffice for one fixed contrast. An exchange argument and a monotone scan solve both this optimistic problem and the known-answer problem in O(n log n) time for fixed residual cap. In 4,320 comparisons both costs agreed with exhaustive search. On NIH a historical-label forecast of 521 images failed under adjudicated responses. Sequential replanning used 616 images versus 627 for the strongest tested control, missing the target of at most 5% overhead over the hindsight optimum of 544. The prespecified 25% budget exclusion criterion also failed on both primary CNN samples. See the linked supplement for all costs and assumptions.

### 2.2. Simultaneous comparisons

[Shared review supplement](../joint/PAPER.md) extends certification to a fixed winner against multiple competitors. It gives a tractable common-order case, a proposed hardness proof for a variable number of competitors at margin 0.01, and lower and upper cost bounds for two competitors. With one residual error, the RSNA maximum individual requirement of 9979 understates the joint requirement by at least 2475 cases if future answers match historical labels. Only RSNA met the joint planning targets. The supplementary application distinguishes fixed forecasts from verified outcomes.

### 3. Design

The [protocol](PLAN.md) was committed before computing the distances, after inspecting repository documentation including some reported performance. Three CNNs were selected because they shared a score format in the [public snapshot](https://github.com/xulinpan/cxr-densenet121/tree/61e12a6c6e6ce6372f29c8cfb2b0d5b8ee4b48a8). We matched unique filenames for Kermany and patientId for RSNA and required complete scores. The unit is a supplied row. We did not train or independently authenticate the networks. We oriented each observed contrast toward its empirical winner for descriptive analysis. A confirmatory study must freeze direction before opening outcomes. Kermany pneumonia and RSNA lung opacity are different endpoints. RSNA clean excludes abnormal cases without lung opacity. It overlaps the primary table. The 0.01 margin and 1% perturbation rate are exploratory choices, without clinical endorsement.

For a separate review sensitivity check we reused [E028](../a3/PROTOCOL.md) and its source citations, including Majkowska et al. and Nabulsi et al. Here five four-reader vote scores were compared with single readers on 810 PA radiographs from 532 people, with the adjudicated label as the reviewed value. These data are not a CNN replication. NIH and RSNA provenance precludes assuming independent patient cohorts.

### 4. Results

| Table | B over A | Δ | Lose >0.01 | Lose positive sign | Strict reversal |
|---|---|---:|---:|---:|---:|
| Kermany | DenseNet-121 over EfficientNet-B0 | .025000 | 2 | 4 | 4 |
| Kermany | DenseNet-121 over ResNet-50 | .022482 | 2 | 3 | 3 |
| Kermany | ResNet-50 over EfficientNet-B0 | .002518 | 0 | 1 | 1 |
| RSNA | DenseNet-121 over EfficientNet-B0 | .052632 | 391 | 502 | 502 |
| RSNA | DenseNet-121 over ResNet-50 | .047767 | 286 | 375 | 375 |
| RSNA | ResNet-50 over EfficientNet-B0 | .004865 | 0 | 34 | 34 |
| RSNA clean | DenseNet-121 over EfficientNet-B0 | .061658 | 428 | 530 | 530 |
| RSNA clean | DenseNet-121 over ResNet-50 | .051638 | 270 | 348 | 348 |
| RSNA clean | ResNet-50 over EfficientNet-B0 | .010020 | 1 | 62 | 62 |

Counts are minima. Zero means the observed difference already fails the margin. The clean-subset result of one change versus 62 for reversal illustrates the distinction between losing a margin and changing the winner. On full RSNA, 266 changes are within 1% and 286 exceed it. Neither observed lead above 0.01 failed within 1%. The primary criterion therefore failed.

In a sensitivity scenario treating the supplied labels as completed reviews, both Kermany DenseNet leads survived one residual error but neither survived two. Both RSNA leads survived five. All six NIH reader contrasts remained above 0.01 for all four radii tested. No residual error rate was estimated. See [distances](../results/E034/pairs.csv) and [conditional certificates](../results/E036/residual.csv).

### 5. System and checks

The [offline tool](ClaimAudit.html) separates historical labels from verified responses, keeps model direction fixed, and distinguishes an undefined outcome from an insufficient margin. It displays a minimum-disagreement blocker, a lower bound on additional reviews and a heuristic queue. The queue has no claim of optimality. A second user with the source arrays may recompute a report using its parameters and ordered log. SHA-256 detects changes relative to a supplied digest. Replay also rejects inconsistent computed results when the digest is regenerated. Neither check authenticates reviewers or prevents a consistent fabricated history. Treat reports as sensitive.

E034 checked 300 threshold problems using independent direct comparisons. An initial E035 check failed because the cross-check doubled a midrank scaling factor twice. E036 corrected this in the checker, leaving the decision engine unchanged. All 900 small states matched exhaustive margins and witness checks, including checks of favorable answers below the bound. The same engine agreed with the radius predictions in 36 CNN settings. Offline Chromium passed 14 threshold checks per viewport and mismatch tests for altered reports and different input. Tests used a locally fulfilled secure origin, not a deployed service.

### 6. Interpretation and missing evidence

The strongest surviving finding is that the number of changes required to erase a margin can differ substantially from the number needed to reverse a ranking. Robustness to worst-case changes is distinct from statistical uncertainty, error prevalence, benefit to patients and resistance to site shift. No repeated-sampling estimates are inferred from these fixed-table minima. Shared images and correlated model scores make the nine comparisons unsuitable for estimating a prevalence of false claims.

The priority review remains incomplete. [Active Testing](https://proceedings.mlr.press/v139/kossen21a.html) concerns efficient evaluation, while [imperfect-reference ROC methods](https://doi.org/10.1093/biometrics/ujae063) address measurement error using other assumptions. The latter comparison is based on previously inspected implementation material. [Prior overlap review](../RANK_REVIEW.md) also identifies sufficient reasons and multicover. Before a journal submission, an independent review should attempt to derive both propositions from existing partial-identification, rank-sensitivity and robust-query results. The prior [A3 requirements](../a3/STATUS.md) remain open. No participant time benefit, superiority over clinical practice or guarantee of editorial acceptance was demonstrated.
