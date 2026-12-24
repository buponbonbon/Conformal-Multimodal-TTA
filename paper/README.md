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

The main paper cites 55 academic works and two data resources. The CSV covers the 55 works. For 47, we matched the full title after punctuation and case normalization and the exact DOI in the same bibliographic context. The CSV identifies the evidence and records access limitations. The other eight use conference records without asserting DOI availability. These checks do not establish that all publication metadata are correct. Direct registry access returned HTTP 403 during preparation.

Run `python3 check_doi.py` with Crossref access to independently compare titles and identifiers. A nonzero exit indicates records that require inspection, including network failures. The script does not modify the audit.
