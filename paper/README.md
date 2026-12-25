# One Label Audit for AUROC, F-beta and Net Benefit

Compile each document independently from this directory with TeX Live (including IEEEtran class and bibliography style, TikZ and Times fonts).

```sh
for name in main supplementary
do
  pdflatex -halt-on-error "$name" &&
  bibtex "$name" &&
  pdflatex -halt-on-error "$name" &&
  pdflatex -halt-on-error "$name" || exit 1
done
```

Both documents use references.bib. Reference numbering is local to each PDF. Replace the anonymous author and metadata before submission. The supplementary experiment map uses paths relative to the repository root.

## Reference checks

The main paper cites 79 works and two data sources. The audit covers 71 DOI-bearing works (66 Crossref and five DataCite) and eight publications retained without verified DOIs. The registry check compares normalized full titles and identifiers. It does not check all author lists or the scientific accuracy of citations. The earlier secondary evidence is retained for provenance. The year of the HiGHS paper follows its print issue (2018), following online publication in 2017.

Run `python3 check_doi.py` with Crossref and DataCite access. A nonzero exit indicates mismatches or incomplete access. The script never overwrites the audit. For the independent implementation see review/audit.py and review/certificate.py. Run them at the repository root with the external RSNA files in /tmp/cxr34 and claims/inputs.sha256 available. Use an empty results directory for E074 and E075.

In the ZIP, the archived E074 and E075 outputs are under evidence/. Run from the extraction root. Create paper/ before running review/report.py with ReportLab and DejaVu fonts. External patient data are excluded.

## Integrated study

The files remain in the anonymous IEEEtran research layout. Verify journal-specific requirements before submission. The manuscript is not a submission package. Read metric/JOINT.md for joint optimization. The browser planner covers AUROC and F-beta. The Python extension decisioncurve/cover.py accepts probability scores, historical labels, an integer error cap and optional zero-based retained indices. Convert web indices by subtracting one. Use rational thresholds via fractions.Fraction. For the published experiments, run from the extracted root on a Linux system with the dependencies in metric/JOINT.md, including a C++17 compiler and internet access to UCI.

    export PYTHONPATH=stress OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
    g++ -O3 -std=c++17 metric/boxes.cpp -o /tmp/jointboxes
    mkdir -p results/new_panel results/new_lp
    python decisioncurve/panel.py new_panel
    python decisioncurve/lp.py new_lp

The LP script compares against archived E112. No patient-level records are included. Empirical timing depends on the machine. A fixed plan is retained for the net-benefit augmentation. The result need not minimize all three requirements jointly.
