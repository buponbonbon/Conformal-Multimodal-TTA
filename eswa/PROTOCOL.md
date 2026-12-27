# ESWA decision protocol • locked before E193

Fork of audit-v1.0. Primary question: when each of 19 challengers must be compared with one incumbent after each of 10 updates, does joint prioritization reduce cumulative distinct label requests relative to strong policies with the same label memory? We study AUROC alone at a strict 0.01 margin, fixed cases, no residual label error, binary targets. Do not extrapolate to the joint F-score guarantee or a changing cohort. Historical scores never grant access to new answers. At each version resolve every pair by universal success or universal failure over remaining completions. Single-class completions count as failure. No access to future predictions. Count the first version and all repairs.

Use E165 LIBSVM sources with at least 3000 rows (a9a, w8a, cod-rna, ijcnn1, phishing, mushrooms, svmguide1). All seven are required. Fixed stratified test of 2048 per source, seed 19301, nested shuffled prefixes 256/512/1024/2048. Training complement capped at 4000 stratified rows. A panel with a single true class is invalid and will be reported. One static depth-4 tree incumbent and 19 training trajectories of 30 randomized trees each. Checkpoints every three trees. Model totals 5/10/20 including incumbent. Scores are learned, labels replayed. One task per source, no treating snapshots as independent.

Primary panel 2048 rows and 20 models. Policies share labels across all pairs and versions. Max absolute rank effect and sum absolute effect across unresolved pairs are the controls. Proposed sum normalized by each unresolved pair's remaining total absolute effect, tie by smallest index. Strongest fixed control is the smaller total over sources. Also disable reuse of proofs alone with identical proposed order. No new label benefit can be attributed to cached bounds if the same exact decision rule and query order apply. Measure proof reuse before new labels at each transition. Report wall clock from rank construction to all decisions excluding training, and timeouts (120 s per policy cell). No threshold tuning or selection of favorable panels.

| Gate | Required for ESWA |
|---|---|
| ES1 | Search reuse, sequential model evaluation, verification and active comparison. No direct coverage identified after primary-source assessment. Unknown coverage blocks GO. |
| ES2 | Prove a sufficient transport condition for old certificates and specify invalidation. Separate novelty of proof from correctness. |
| ES3 | At least 10% fewer cumulative distinct requests versus the strongest fixed control. |
| ES4 | Strict improvement on at least 70% of the seven sources against the same control. |
| ES5–7 | Complete all three model counts, ten checkpoints and four widths. |
| ES8 | 95% paired source bootstrap percentile interval for pooled relative savings excludes zero in the beneficial direction. 10000 draws, seed 19302. |
| ES9 | Timed replay with proof ablation and auditable working system. Full UI integration only after positive label gate. |
| ES10 | No decision disagreements against direct completed labels, exact fresh audit or small exhaustive checks. |

All required. Failure means retain Applied Intelligence freeze, no submission. Trial logs in EXPERIMENTS.md. This is an internal screen, not editorial policy.
