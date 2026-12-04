#!/bin/sh
# Run the pipeline on n=28 (all snarks, full processing only for bicritical ones)
# and on the House of Graphs lists of 4-vertex-critical (= bicritical) snarks on 30 and 32 vertices.
cd "$(dirname "$0")"
PY=../../../.venv/bin/python
while pgrep -f "pipeline.py data_hog/Generated_graphs.26" > /dev/null; do sleep 10; done
$PY pipeline.py data_hog/Generated_graphs.28.05.sn.cyc4.g6 results/snarks_28.jsonl 4 --only-bicritical > logs/pipeline_28.log 2>&1
$PY pipeline.py data_hog/4_vertex_critical_snarks.30.g6 results/vcrit_30.jsonl 4 --only-bicritical > logs/pipeline_vc30.log 2>&1
$PY pipeline.py data_hog/4_vertex_critical_snarks.32.g6 results/vcrit_32.jsonl 3 --only-bicritical > logs/pipeline_vc32.log 2>&1
