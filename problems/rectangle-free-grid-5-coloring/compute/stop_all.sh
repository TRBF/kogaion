#!/bin/bash
for p in $(ps -eo pid,args | awk '/[s]ym_batch.sh/ {print $1}'); do kill $p; done
for p in $(ps -eo pid,args | awk '/[k]issat -q (cnf|sym|\/tmp\/rfg_)/ {print $1}'); do kill $p; done
for p in $(ps -eo pid,args | awk '/[c]adical -q (cnf|sym)/ {print $1}'); do kill $p; done
for p in $(ps -eo pid,args | awk '/[.]\/(tabu2?|swap|swap_multi) [0-9]/ {print $1}'); do kill $p; done
