#!/bin/bash
for p in $(ps -eo pid,args | awk '/[s]ym_batch.sh sym\/Q/ {print $1}'); do kill $p; done
for p in $(ps -eo pid,args | awk '/[k]issat -q \/tmp\/rfg_/ {print $1}'); do kill $p; done
