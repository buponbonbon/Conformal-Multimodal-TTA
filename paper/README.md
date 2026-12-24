# Robust Paired AUROC Comparisons with Partially Reviewed Labels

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

The main paper cites 71 works and two data sources. The audit covers 65 DOI-bearing works (60 Crossref and five DataCite) plus six conference records retained without a verified proceedings DOI. The registry check compares normalized full titles and identifiers. It does not check all author lists or the scientific accuracy of citations. The earlier secondary evidence is retained for provenance. The year of the HiGHS paper follows its print issue (2018), following online publication in 2017.

Run `python3 check_doi.py` with Crossref and DataCite access. A nonzero exit indicates mismatches or incomplete access. The script never overwrites the audit. For the independent implementation see review/audit.py and review/certificate.py. Run them at the repository root with the external RSNA files in /tmp/cxr34 and claims/inputs.sha256 available. Use an empty results directory for E074 and E075.

In the ZIP, the archived E074 and E075 outputs are under evidence/. Run from the extraction root. Create paper/ before running review/report.py with ReportLab and DejaVu fonts. External patient data are excluded.
