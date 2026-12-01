#!/bin/sh
# usage: pat2.sh n a -> block class pattern: O^(n-a) E^a  (odd class first, then the a E's)
n=$1; a=$2; p=""; i=1
while [ $i -le $n ]; do if [ $i -gt $((n-a)) ]; then p="${p}E"; else p="${p}O"; fi; i=$((i+1)); done
echo $p
