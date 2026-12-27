# ESWA research freeze 1

This is a blinded research draft. The corresponding author must provide author information, affiliations, funding, conflicts of interest, writing-assistance disclosure, rights and any declarations required by the journal. No author approvals or submission are implied. Check possible overlap with audit-v1.0 and any related work by the same authors before submission.

Build in this directory using latexmk -pdf main.tex and latexmk -pdf supplementary.tex. The vector figures are included. plots.py regenerates them from the bundled result files, using Matplotlib. Table S1 was typeset from sources.tex.

## Replaying the evidence

Use a clean isolated Linux copy of the release. Run from the release root, outside this directory. The research scripts refer to fixed results directories and temporary paths. Do not use a populated shared cache. The training and solver environment was Python 3.12, pandas 2.2.3, numpy 2.3.5, scipy 1.17.0, scikit-learn 1.8.0, ortools 9.15.6755. The benchmark mirror and pip require network access. In a fresh virtual environment run

    python -m pip install pandas==2.2.3 numpy==2.3.5 scipy==1.17.0 scikit-learn==1.8.0 ortools==9.15.6755 matplotlib
    export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
    python budgetlab/fetch243.py > fetched.txt
    diff results/E243/files.txt fetched.txt
    python budgetlab/fit244.py > fitted.txt
    diff results/E244/fit.txt fitted.txt
    python budgetlab/assessment.py

Stop if the checksum comparisons fail. Rebuilding scores can be platform dependent. assessment.py independently verifies the stored packets and summarizes the registered comparison. It needs the regenerated scores. To run the full solver comparison again, create a new destination with mkdir results/E900 and use python budgetlab/external.py 900. The computational budget depends on timing. Do not expect byte-identical optimizer packets. The optional control247.py writes results/E247/control.csv directly. Use a disposable copy when rerunning it. Its split field is an offset (0 or 1024), while E245 uses panel indices (0 or 1).

## Browser and local files

Open budgetlab/audit.html in an offline-capable browser. Use the included synthetic demonstration. A JSON object with keys scores (20 lists of length 1024), y (1024 binary integers) and m (10 or 20) can be passed to python budgetlab/export.py input.json output.json. Load the resulting packet through Open JSON. This output includes all input outcomes. The archive bundled here contains solver packets with row indices and prices, without the underlying per-row labels or model scores. Public dataset licensing and access terms remain those of the original sources.
