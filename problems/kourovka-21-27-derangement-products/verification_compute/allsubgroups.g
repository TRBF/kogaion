# Numerical sanity check of the reduction: ALL core-free subgroups (up to conjugacy), not just maximal.
Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/verification_compute/vlib.g");
for e in [ ["A5", AlternatingGroup(5)], ["L3(2)", PSL(3,2)], ["A6", AlternatingGroup(6)], ["L2(11)", PSL(2,11)], ["A7", AlternatingGroup(7)], ["L2(8)", PSL(2,8)] ] do
  G := e[2]; nbad := 0; cnt := 0; mind := 1;
  for c in ConjugacyClassesSubgroups(G) do
    H := Representative(c);
    if Size(H) = Size(G) then continue; fi;
    cnt := cnt + 1;
    P := Image(FactorCosetAction(G, H));
    r := CheckDeltaSquared(P, "exhaustive", 0);
    if not r.ok then nbad := nbad + 1; Print("FAIL ", e[1], " |H|=", Size(H), "\n"); fi;
    mind := Minimum(mind, r.delta);
  od;
  Print("ALLSUB ", e[1], " proper subgroup classes=", cnt, " failures=", nbad, " min delta=", mind, "\n");
od;
QUIT;
