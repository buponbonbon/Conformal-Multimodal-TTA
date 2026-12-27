# When does adaptive label auditing help? Joint guarantees for classifier comparisons

Applied Intelligence scientific freeze audit-v1.0. No submission made. Compile independently with TeX Live, BibTeX, TikZ and Times fonts. The Springer Nature sn-jnl class and numerical sn-mathphys-num style are from the mirror https://github.com/DanySK/template-latex-springer-nature-sn-jnl at 2acc65a7388e6ea1dc293102aff5d27aa6976a1d. The journal guidelines returned HTTP 503. Check current length, style and review requirements before upload.

The five vector PDF assets are required for compilation and included in the archive. Regenerate with python diagrams.py from this directory using Matplotlib. S34 reports E159 and E160. Run python neuro/orbits.py N and python neuro/orbit_check.py M from the project root with fresh results directories and the E154 environment for the latter.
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

The main and supplement together cite 126 distinct entries. E148 contains five additional bibliographic records. The 25 related records added after E136 have metadata in results/E137, E140 and E143. See S27 for query costs, S28 for the adaptivity tests and S29–S32 for the additional planning and imaging results. The prior DOI audit covers the original records. Additional entry sbfe was checked separately against Crossref (10.1137/1.9781611973402.107, SODA 2014, online 2013).
See S33 and neuro/bench.md for E151–E158. Six new entries cover the policies and solver families. The original DOI audit does not cover these additions.

The E192 ledger covers 109 DOI-bearing titles and 17 other source records. E188–192 contain the update checks, including five notices recorded in references.bib. S36 covers the fixed-depth theorem checks and recent comparators. Read neuro/release_review.md before submission. The author and affiliation fields are intentionally unresolved. The original doi-audit.csv is historical. S35 and neuro/reproduce.md describe the two-query extension. E164–174 record overlap searches, including inaccessible services. Bibliographic matches do not certify novelty or absence of retractions.

Run `python3 check_doi.py` with Crossref and DataCite access. A nonzero exit indicates mismatches or incomplete access. The script never overwrites the audit. For the independent implementation see review/audit.py and review/certificate.py. Run them at the repository root with the external RSNA files in /tmp/cxr34 and claims/inputs.sha256 available. Use an empty results directory for E074 and E075.

In the ZIP, the archived E074 and E075 outputs are under evidence/. Run from the extraction root. Create paper/ before running review/report.py with ReportLab and DejaVu fonts. External patient data are excluded.

## Integrated study

See neuro/stop.md for the sequential stopping study and metric/JOINT.md for the earlier planning study. Historical venue assessments and review-vi.pdf refer to earlier manuscripts. Author identity, affiliations, contributions, ethics and data use determinations, funding and conflicts must be supplied or confirmed before submission. Review the AI disclosure and the repository link for the applicable anonymity policy.

    export PYTHONPATH=stress OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
    g++ -O3 -std=c++17 metric/boxes.cpp -o /tmp/jointboxes
    mkdir -p results/new_panel results/new_lp
    python decisioncurve/panel.py new_panel
    python decisioncurve/lp.py new_lp

The LP script compares against archived E112. No patient-level records are included. Empirical timing depends on the machine. A fixed plan is retained for the net-benefit augmentation. The result need not minimize all three requirements jointly.
