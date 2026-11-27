#!/bin/bash
# Regenerate the table files used by report.md
cd /data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute
python3 summarize.py groups > tables_phase1_groups.md
python3 summarize.py maxes > tables_phase1_maxes.md
python3 newcases.py > tables_phase1_not_covered_by_BF.md
python3 summarize.py classical > tables_phase3_groups.md
python3 summarize.py classical_maxes > tables_phase3_maxes.md
python3 compare.py > out/compare_phase1_phase3.txt
python3 compare_fusionsrc.py > out/compare_fusionsrc.txt
python3 compare_p2.py > out/compare_p2.txt
