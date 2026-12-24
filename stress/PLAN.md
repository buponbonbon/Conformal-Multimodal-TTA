# E046–053 | Exploratory protocol after E045

One matrix, separate aggregate files. Existing cohorts are development data. No changes to E043 gates. Do not claim clinical time savings, priority or a new external imaging validation.

* E046 compute first failing integer r at complete review under fixed answers, paired and joint, margins 0, .005, .01, .02, .03. Verify both sides and test the E043 plan at .01. Determine whether 0.1%, 0.5%, 1%, 2%, 5% survive. These are stress values, not measured error rates.
* E047 compare exact two-contrast fixed-answer MILP to exhaustive small cases, then Kermany with r=0,1 and NIH with r=1 (first two leave-one-out panels, then full panel versus first leave-one-out). Report timeout separately, validate incumbent, demand zero solver gap for optimum. Large RSNA stays bounded. No claim of polynomial complexity.
* E048 test r=floor(rate times reviewed) at plan and census. On NIH compare full-review tolerance to whole-patient error budgets allowing arbitrary within-patient changes. Report patient cost of rank policies.
* E049 NIH, fixed seed 4901, 500 repetitions. Compare uniform and targeted inverse probability sampling with historical control variates to deterministic rank review on adjudicated truth. Compare decision frequencies, errors and distinct images at margins .01 and .10 (negative control), not clinical risk. No claim to replicate a published implementation.
* E050 independent Wisconsin diagnostic breast cancer, single stratified 40% test, seed 5001. Histogram gradient boosting vs logistic regression and shallow tree. Fixed direction even on failure. Tests out-of-domain transport, not modern CXR replication.
* E051 sensitivity and specificity margins at fixed score .5 on Wisconsin, exact adversarial flip thresholds for both endpoints vs exhaustive toy results. No post hoc threshold tuning.
* E052 offline frontier and export, test mobile/desktop vs Python, preserve existing planner. E053 inspect overlapping methods, revise paper with results and limitations, check build and citations. Live literature coverage required for any priority claim.
