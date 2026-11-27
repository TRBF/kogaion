# Worker: for SmallGroup(N,i), i in [LO..HI], non-nilpotent:
#   k = NrConjugacyClasses(G); prod = prod over p | N of k(SylowSubgroup(G,p))
#   red = 1 if G is "Hall-reducible" (inequality then follows from Gallagher):
#         nilpotent, or has a normal Sylow p with Hall p'-complement reducible,
#         or a normal Hall p'-subgroup that is reducible (only checked for solvable G).
# Output line per non-nilpotent group: N i k prod red
# Usage: gap -c 'JOBS:=[[N,lo,hi],...];OUT:="..";' worker.g
N := 0;; k := 0;; G := 0;;
Reducible := function(G)
  local ps, p, P, H;
  if IsNilpotentGroup(G) then return true; fi;
  ps := Set(Factors(Size(G)));
  for p in ps do
    P := SylowSubgroup(G, p);
    if IsNormal(G, P) then
      if IsSolvableGroup(G) then H := HallSubgroup(G, Difference(ps,[p]));
      else H := fail; fi;
      if H <> fail and Reducible(H) then return true; fi;
    fi;
    if IsSolvableGroup(G) then
      H := HallSubgroup(G, Difference(ps,[p]));
      if IsNormal(G, H) and Reducible(H) then return true; fi;
    fi;
  od;
  return false;
end;;
out := OutputTextFile(OUT, false);; SetPrintFormattingStatus(out, false);
for job in JOBS do
N := job[1];
for i in [job[2]..job[3]] do
  G := SmallGroup(N, i);
  if IsNilpotentGroup(G) then continue; fi;
  k := NrConjugacyClasses(G);
  pr := Product(Set(Factors(N)), p -> NrConjugacyClasses(SylowSubgroup(G,p)));
  red := Reducible(G);
  AppendTo(out, N, " ", i, " ", k, " ", pr, " ", red, "\n");
  if pr < k then AppendTo(out, "VIOLATION ", N, " ", i, "\n"); fi;
od;
od;
AppendTo(out, "DONE\n");
CloseStream(out);
QUIT;
