set -eu
export PYTHONPATH=stress OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python gate/theory.py
python gate/large.py &
pid=$!
python gate/evaluate.py
wait "$pid"
