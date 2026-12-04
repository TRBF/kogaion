#!/bin/sh
# Compare independently generated snarks (geng + filter_snarks.py) with House of Graphs lists,
# via nauty labelg canonical forms.  LABELG must point to a working labelg binary
# (the one under tools/nauty2_8_9 is a Linux ELF; we rebuilt nauty 2.8.9 from tools/nauty.tar.gz).
cd "$(dirname "$0")"
LABELG=${LABELG:-labelg}
for n in 10 18 20 22; do
  [ -f gen/snarks_$n.g6 ] || continue
  a=$($LABELG -q gen/snarks_$n.g6 | sort | shasum | cut -c1-12)
  b=$($LABELG -q data_hog/Generated_graphs.$n.05.sn.cyc4.g6 | sort | shasum | cut -c1-12)
  echo "n=$n gen=$(wc -l < gen/snarks_$n.g6) hog=$(wc -l < data_hog/Generated_graphs.$n.05.sn.cyc4.g6) canon_hash_gen=$a canon_hash_hog=$b $( [ "$a" = "$b" ] && echo SAME || echo DIFFERENT)"
done
