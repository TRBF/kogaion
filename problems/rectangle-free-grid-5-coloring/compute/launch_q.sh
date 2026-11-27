#!/bin/bash
cd /data/code/conjecturesgobrr/problems/rectangle-free-grid-5-coloring/compute
for q in sym/Q*_0*; do nohup ./sym_batch.sh $q 60 > /dev/null 2>&1 & done
