#!/bin/bash
# usage: run.sh tag n gengflags mod [residues...]  -- runs residues in parallel (<=6)
G=/data/code/conjecturesgobrr/tools/nauty2_8_9/geng
tag=$1; n=$2; fl=$3; mod=$4; shift 4
mkdir -p out
for r in "$@"; do
  ( $G -cq $fl $n $r/$mod | ./rcv > out/${tag}_$r.out 2> out/${tag}_$r.err ) &
done
wait
