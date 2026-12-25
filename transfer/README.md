# Paired AUROC budget audit
Open Frontier.html in a browser or serve the transfer directory on localhost. Select results/E089/input.json as a synthetic example, run the ten policies and export. Supply your own JSON with four equal-length numeric arrays. B is the candidate, A and C the controls, y the historical binary labels. Larger scores predict positives. Use 2 to 3000 rows. Local computation may take seconds. Review selections are one-based. The page is for planning under historical answers.

From the repository or extracted ZIP root, run

    python transfer/receipt.py results/E089/input.json results/E089/receipt.json

Replace the two paths with your original table and downloaded receipt. Use standard Python 3.12 with NumPy and SciPy, without optimization flags. The verifier recomputes bounds and checks decisive claims. It does not validate source provenance, timing, heuristic diagnostics or the optimality of a feasible plan. Unknown makes no claim. Use the same ordering and numeric precision for both programs.

## Reproduction
Run from the repository root. Use a fresh copy for each run with relevant output directories absent. ZIP evidence for E085 through E088 is under evidence/. For E089 move the provided example directory before a rerun. The UCI and sklearn checks require online access, scikit-learn, gzip, Node, Playwright Python and Chromium at /usr/bin/chromium. Inspect fresh.py and fixed.py for shared dataset and model code. Include the E086 source hashes at results/E086/sources.json for E088. Fixed costs use zero as the missing-plan sentinel. The six-source gate was saved before running E086. See protocol.md and overlap.md.

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=stress
    python transfer/build.py
    python transfer/test.py E085
    python transfer/fresh.py E086
    python transfer/fixed.py
    python transfer/receipt_test.py

These are exploratory comparisons. The application gate for additional feasible decisions failed. Cost improvements condition on matched success. The comparator orders are a subset of the portfolio. No independent clinical outcomes were measured.
