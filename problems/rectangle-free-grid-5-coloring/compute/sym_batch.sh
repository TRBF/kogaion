#!/bin/bash
# usage: sym_batch.sh listfile tmo ; each line: name|gen_sym args.  Keeps solver output only for SAT.
P=/data/code/conjecturesgobrr/.venv/bin/python; KIS=/data/code/conjecturesgobrr/tools/kissat/build/kissat
cd /data/code/conjecturesgobrr/problems/rectangle-free-grid-5-coloring/compute
while IFS='|' read -r name args; do
  [ -z "$name" ] && continue
  $P gen_sym.py $args --out /tmp/rfg_$name.cnf
  start=$SECONDS; timeout $2 $KIS -q /tmp/rfg_$name.cnf > sym/$name.out 2>&1
  res=$(grep -m1 '^s' sym/$name.out || echo TIMEOUT)
  echo "$name [$args] -> $res $((SECONDS-start))s" >> sym/batch_log.txt
  [ "$res" = "s SATISFIABLE" ] || rm -f sym/$name.out
  rm -f /tmp/rfg_$name.cnf
done < $1
