# Fourier rank test for the double-coset method in M12, a=270, b=352 (and both orientations).
# If G = A B exactly with A = H X, B = Y K then for each nontrivial irreducible rho:
#   rank rho(A) + rank rho(B) <= deg rho,  rank rho(A) <= m_H(rho) := <1_H^G, rho>,  rank rho(B) <= m_K(rho),
# and  sum_rho deg(rho)*rank rho(B) >= |A|,  sum_rho deg(rho)*rank rho(A) >= |B|.
# We test feasibility of these integer constraints by DP (necessary condition only).
LoadPackage("json");
r := JsonStringToGap(ReplacedString(StringFile("groups/M12_full.json"), "\\\n", ""));;
toP := l -> PermList(List(l, i -> i + 1));;
G := Group(List(r.gens, toP));;
tbl := CharacterTable(G);; irr := Irr(tbl);;
subs := Concatenation([rec(order := 1, gens := [], desc := "1")], r.subgroups);;
mult := function(H)
  local pc; pc := PermutationCharacter(G, H);
  return List(irr, chi -> ScalarProduct(tbl, pc, chi));
end;;
for s in subs do
  if s.gens = [] then s.grp := TrivialSubgroup(G); else s.grp := Subgroup(G, List(s.gens, toP)); fi;
  s.m := mult(s.grp);
od;
degs := List(irr, chi -> chi[1]);;
feasible := function(mH, mK, a, b)
  # maximize sum d*rB subject to sum d*rA >= b-1 over nontrivial irreps (index 1 = trivial)
  local best, i, d, nb, rA, rB, v, key, newbest;
  best := [ 0 ];  # best[t+1] = max sum d*rB achievable with sum d*rA = t (capped at b-1)
  for i in [2..Length(degs)] do
    d := degs[i];
    newbest := ListWithIdenticalEntries(b, -1);
    for v in [0..Length(best)-1] do
      if best[v+1] >= 0 then
        for rA in [0..Minimum(mH[i], d)] do
          rB := Minimum(mK[i], d - rA);
          key := Minimum(v + d*rA, b-1);
          if best[v+1] + d*rB > newbest[key+1] then newbest[key+1] := best[v+1] + d*rB; fi;
        od;
      fi;
    od;
    best := newbest;
  od;
  return best[b] >= a - 1;
end;;
a := 270;; b := 352;;
for sw in [false, true] do
  if sw then aa := b; bb := a; else aa := a; bb := b; fi;
  for H in subs do
    if aa mod H.order <> 0 then continue; fi;
    for K in subs do
      if bb mod K.order <> 0 or Gcd(H.order, K.order) <> 1 then continue; fi;
      N := Size(G)/(H.order*K.order);
      if N > 3000 then continue; fi;
      Print("swapped=", sw, " h=", H.order, " ", H.desc, " k=", K.order, " ", K.desc, " N=", N, " feasible=", feasible(H.m, K.m, aa, bb), "\n");
    od;
  od;
od;
QUIT;
