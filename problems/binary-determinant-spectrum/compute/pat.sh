#!/bin/sh
# usage: pat.sh n a  -> alternating class pattern with a E's at odd positions 1,3,..,2a-1
n=$1; a=$2; p=""; i=1
while [ $i -le $n ]; do if [ $i -le $((2*a)) ] && [ $((i%2)) -eq 1 ]; then p="${p}E"; else p="${p}O"; fi; i=$((i+1)); done
echo $p
