# Scope of the novelty claim after E087

This is a targeted overlap audit. E080 and E082 saved 132 search rows before deduplication. Many hits concern unrelated uses of verification. OpenAlex returned 429 on 21 requests. E087 checked direct records. Search counts do not demonstrate absence. The following distinctions are the relevant ones.

| Prior work and evidence inspected | Already known | Narrow distinction to test |
|---|---|---|
| [Kuboyama](https://arxiv.org/abs/2609.18622), paper and abstract | AUGRC comparison, lower bounds, sufficient sets, near-tight covering LP for fixed candidate count | Paired AUROC at positive margin depends on the completed prevalence. Zero-margin overlap is substantial. |
| [Goyal](https://doi.org/10.5281/zenodo.23812960), release and manuscript from E065 | Shared corrections, all error budgets, primal and dual checks | Choosing a reviewed subset while leaving every other bit unrestricted changes the optimization. A new metric alone would be weak. |
| [Li](https://arxiv.org/abs/2612.01729), abstract | Partial verification and optimal AUC bounds | Measurement assumptions and optimal scoring differ from comparing fixed scores under deterministic completions. |
| [Bertsimas and Sim](https://doi.org/10.1287/opre.1030.0065) and [Poss](https://doi.org/10.1007/s10288-012-0217-9), earlier audit and registry | Top losses and variable budgets | Do not claim novelty for either operation or the floor rule. |
| [Cheung et al.](https://arxiv.org/abs/1611.08832), abstract, and [MILP infeasibility certificates](https://doi.org/10.1016/j.orl.2008.08.003), registry | Solver-independent proof checking and infeasibility certificates | Browser execution, export and separate implementations are engineering features. The reusable AUROC-specific bound is the research claim. |
| [Chen and Poss](https://doi.org/10.1016/j.orl.2026.107586), metadata only | Directly adjacent information-discovery objective | Full-text comparison still needed. Do not claim priority for decision-dependent discovery. |

S16 interval composition is elementary given its limits. The more defensible result is the S13 integer sign requirement combined with an all-size, all-cap single-contrast envelope in quadratic time and linear working space, followed by joint rectangle proofs for the remaining sizes. Earlier claims/frontier.js solves a different single-cap question. This extension does not imply a faster exact joint optimizer. Matched effort in E086 describes the existing ordering portfolio. The new exclusion stage did not generate those savings.
