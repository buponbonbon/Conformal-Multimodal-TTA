set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python stress/solver.py &
solver=$!
python stress/study.py && python stress/web.py
wait "$solver"
