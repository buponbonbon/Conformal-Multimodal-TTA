set -eu
export PYTHONPATH=stress OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python gate/evaluate.py
cmp results/E070/summary.json results/E071/summary.json
python gate/edge.py
