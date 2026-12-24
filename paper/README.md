# How Much Reference Review Is Enough?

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

The main paper cites 65 works and two data sources. The audit covers 59 DOI-bearing works (55 Crossref and four DataCite) plus six conference records retained without a verified proceedings DOI. The registry check compares normalized full titles and identifiers. It does not check all author lists or the scientific accuracy of citations. The earlier secondary evidence is retained for provenance. The year of the HiGHS paper follows its print issue (2018), following online publication in 2017.

Run `python3 check_doi.py` with Crossref and DataCite access. A nonzero exit indicates mismatches or incomplete access. The script never overwrites the audit. For the offline refinement, see stress/refine.py and results/E062/summary.json in the source repository.
