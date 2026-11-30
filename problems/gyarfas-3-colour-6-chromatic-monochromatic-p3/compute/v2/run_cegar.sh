#!/bin/bash
# usage: run_cegar.sh n nworkers   -> runs every class-0 type of cegar.py in parallel; log out/cegar_n<n>.log
cd "$(dirname "$0")"
PY=../../../../.venv/bin/python
n=$1; P=$2
T=$($PY -c "import cegar; print(len(cegar.class0_types($n)))")
echo "n=$n types=$T start $(date)" > out/cegar_n$n.log
seq 0 $((T-1)) | xargs -P $P -I{} sh -c "$PY cegar.py $n 0 {} | grep type# >> out/cegar_n$n.log"
echo "n=$n done $(date)" >> out/cegar_n$n.log
