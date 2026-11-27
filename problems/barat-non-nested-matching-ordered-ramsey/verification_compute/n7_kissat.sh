cd /data/code/conjecturesgobrr/problems/barat-non-nested-matching-ordered-ramsey/verification_compute
SECONDS=0; /data/code/conjecturesgobrr/tools/kissat/build/kissat -q ../compute/prop/lazy_n7_m20.cnf > cnf/n7_lazy_kissat.out; echo "kissat on their validated monolithic lazy_n7_m20.cnf rc=$? wall $SECONDS" > n7_kissat.log
