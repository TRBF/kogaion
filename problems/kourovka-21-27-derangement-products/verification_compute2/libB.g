# Natural-rep method: no coset action, no character table.
# meets[j] = (G-class j intersects H); class j is a derangement class on G/H iff not meets[j].
SetupG := function(G)
  local ccl, keys;
  ccl := ConjugacyClasses(G);
  keys := List(ccl, c -> Key(Representative(c)));
  return rec(G := G, ccl := ccl, keys := keys, reps := List(ccl, Representative));
end;
ClassIdx := function(S, x)
  local k, cand;
  k := Key(x);
  cand := Filtered([1..Length(S.ccl)], j -> S.keys[j] = k);
  if Length(cand) = 1 then return cand[1]; fi;
  return First(cand, j -> x in S.ccl[j]);
end;
Meets := function(S, H)
  local m, hc;
  m := List(S.ccl, c -> false);
  for hc in ConjugacyClasses(H) do m[ClassIdx(S, Representative(hc))] := true; od;
  return m;
end;
WitnessB := function(S, m, T)
  local bad, g, t, x, ok;
  bad := [];
  for g in S.reps do
    ok := false;
    for t in [1..T] do
      x := PseudoRandom(S.G);
      if not m[ClassIdx(S, x)] and not m[ClassIdx(S, x^-1*g)] then ok := true; break; fi;
    od;
    if not ok then Add(bad, g); fi;
  od;
  return bad;
end;
DeltaB := function(S, m) return Sum(Filtered([1..Length(S.ccl)], j -> not m[j]), j -> Size(S.ccl[j]))/Size(S.G); end;
# single class j: every nonidentity class lies in C_j^2
SingleB := function(S, j, T)
  local c, bad, g, t, x, ok;
  c := S.reps[j]; bad := [];
  for g in S.reps do
    if IsOne(g) then continue; fi;
    ok := false;
    for t in [1..T] do
      x := c^PseudoRandom(S.G);
      if ClassIdx(S, x^-1*g) = j then ok := true; break; fi;
    od;
    if not ok then Add(bad, g); fi;
  od;
  return bad;
end;
FindSingleB := function(S, m, T)
  local D, j, res;
  D := Filtered([1..Length(S.ccl)], j -> not m[j]);
  SortBy(D, j -> -Size(S.ccl[j]));
  res := [];
  for j in D do
    if Length(SingleB(S, j, T)) = 0 then Add(res, [Order(S.reps[j]), Size(S.ccl[j])]); return res; fi;
  od;
  return fail;
end;
RunGroup := function(nm, G, T, single)
  local S, mx, H, m, bad, d, s;
  S := SetupG(G);
  mx := ShallowCopy(MaximalSubgroupClassReps(G));
  SortBy(mx, H -> -Size(H));
  Print("GROUP ", nm, " |G|=", Size(G), " ncl=", Length(S.ccl), " nmax=", Length(mx), "\n");
  for H in mx do
    m := Meets(S, H); d := DeltaB(S, m);
    bad := WitnessB(S, m, T);
    s := "-";
    if single then s := FindSingleB(S, m, 400); fi;
    Print("  MAX |H|=", Size(H), " index=", Size(G)/Size(H), " solvable=", IsSolvable(H), " delta=", d, " (", Float(d), ") unwitnessed=", Length(bad), " singleclass=", s, "\n");
  od;
end;
