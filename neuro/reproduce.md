# Two-query extension

Use the repository root on Linux. Python 3.12, NumPy, SciPy and scikit-learn are required. Use a separate environment for the extra solvers if necessary. The published results for E165–177 are immutable. The commands below use a scratch checkout with empty results directories for the regenerated runs. Preserve the original aggregates for comparison. Each regeneration requires a fresh local /tmp/E165 and /tmp/E166 to avoid stale holdouts. Never commit the generated score panels.

    export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
    g++ -O3 -shared -fPIC neuro/stop.cpp -o /tmp/stop.so
    python neuro/holdouts.py 165
    python neuro/retry.py 166
    python neuro/frontier.py 167
    python neuro/inference.py
    python neuro/ablate.py
    python neuro/exhaust175.py

The first two commands after compilation download public data. LIBSVM sonar and ionosphere were unavailable, so retry.py uses UCI. Keep one copy per dataset as in the two archived data.csv files. The 145-row liver dataset is excluded by the minimum training size. The current code evaluates the two-query case from scores and a partial answer table. Feed frontier(B,A,s.copy(),True) one-dimensional NumPy score arrays and a contiguous int32 array of -1/0/1 answers with at least two unknowns, threshold 0.5 and at least one positive prediction per model. The result is status bits, optimal STOP probability in quarters and number of oracle calls. Bit 4 denotes existence of a joint success. Bit 8 denotes universal success. The implementation fixes the error cap at zero.

For independent constraints install python-sat 1.9.dev27, ortools 9.15.6755, highspy 1.16.1 and z3-solver 5.5.0.0. Run the first command alone. The last three processes ran concurrently, so their times are descriptive and should not be used as paired speed ratios. The 10-second nominal limit can be exceeded while native code returns.

    python neuro/engines.py 168
    python neuro/lazy.py cp 177
    python neuro/lazy.py mip 177
    python neuro/lazy.py z3 177

Open StopAudit.html locally, choose two models and cap zero. With 2–24 hidden labels and an unresolved decision the separate unit-cost two-query panel reports queries, branch scores and work. It ignores the configurable budget used by the other panel. Export JSON and use the following command after compiling stop.cpp.

    python neuro/verify_plan.py /path/to/plan.json

This verifies the included scores, assumptions, branch outcomes and optimum. It does not authenticate the supplied dataset or timing. Through eight hidden labels the verifier uses pair counts. Above eight it uses the shared C++ completion test. The browser regression needs Playwright and Chromium at /usr/bin/chromium.

    python neuro/web169.py

See gates.md for the criteria. The E154 application endpoint remains negative. Generic optimization packages are not a literature leaderboard.

For the timeout follow-up run all three engines again replacing 177 by 178, then 179. E178 reads the E177 timeout subset. E179 restores the common terminal guard and uses endpoint filtering for every case. A run can finish in preprocessing without calling the optimization engine when no leaf remains. Do not interpret these hybrid checks as independent algorithm wins. E175 enumerates 473 partial states per table, including all states with at least two unanswered cases, for seven caps. E176 uses the project paper directory and source records from E161–174.

## Release extension

Run from a scratch checkout with regenerated /tmp/E165 and /tmp/E166 as above. Archive original results before creating fresh empty directories E181, E182, E187 and E190 under results. Regenerating E187 needs E154/cases.csv. Use a single BLAS thread. The ABI for the compiled search uses 32-bit case arrays, input copies and a Linux long for call counts. The implementation is for at most 512 total cases, 2–5 queries in the reported benchmark, caps 0 or 1, and denominator 2 or 4. The tree values are integer numerators over D raised to the budget. A negative numerator denotes timeout.

    g++ -std=c++17 -O3 -shared -fPIC neuro/depth.cpp -o /tmp/depth.so
    g++ -O3 -shared -fPIC neuro/projections.cpp -o /tmp/projection.so
    python neuro/deadline_search.py
    python neuro/check182.py
    python neuro/run187.py 187
    python neuro/project190.py

The paper reports the full-width timings for the new search separately from E167. E190 materializes successful projections and should be used only through 16 hidden labels. See release_review.md for limits.
