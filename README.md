# Conformal-Multimodal-TTA

[Lộ trình, trạng thái và nhật ký thực nghiệm](EXPERIMENTS.md)
A synthetic pilot on multimodal test-time adaptation and conformal prediction under modality-specific shifts. The source classifiers are trained once per seed. Adaptation uses pooled calibration and test features without test labels. Conformal thresholds require labeled calibration examples.

## Reproduce

Run `python -m pip install numpy==2.3.5 scipy==1.17.0` in a Python 3.12 virtual environment, then `OPENBLAS_NUM_THREADS=1 python pilot.py`. This regenerates `paired.csv` in the current directory. The pilot adapts the supplied Idea 4 stress simulation. No patient data are included.

Seeds 6001–6030 pair training and test observations across source and target calibration, with 60 calibration samples (80 in R3). Changing calibration features also changes pooled normalization and graph geometry. Methods include equal fusion, first modality alone, reliability gating and gating with graph diffusion. Columns report AUROC, empirical marginal coverage at nominal 90%, mean prediction set size, empty set rate and pooled second-modality variance in source-standardized coordinates.

## Interpretation

In R5, target modality 2 is replaced by near-zero noise. Including intact source calibration features raises pooled variance above the missingness cutoff of 0.05. Graph coverage averages 81.80% with source calibration and 91.40% with target calibration. Using modality 1 alone reaches 90.47% with source calibration. This diagnostic motivates explicit availability masks and matched calibration. It does not establish the cause of the entire gap.

Next compare mask-aware single-source fallback, gate only and graph diffusion under reversed missingness, partial missingness and class shifts. Require comparable coverage before interpreting smaller sets as a benefit. Report class-specific coverage and empty sets. These simulations establish neither a clinical guarantee nor superiority to published implementations.
