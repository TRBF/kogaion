#!/bin/bash
# usage: export_all.sh idx...   (exports groups/g$idx.json), 3 parallel
cd "$(dirname "$0")"
for i in "$@"; do
  (echo "IDX:=$i; OUT:=\"groups/g$i.json\";"; cat export_group.g) > /tmp/eg$i.g
  echo "timeout 2400 ../../../tools/gap.sh /tmp/eg$i.g < /dev/null > groups/g$i.log 2>&1"
done | xargs -P 3 -I{} bash -c "{}"
