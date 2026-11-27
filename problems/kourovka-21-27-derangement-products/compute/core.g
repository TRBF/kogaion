# Core test shared by phases.  tbl: character table; pi: permutation character values (list).
PairCheck := function(irr, D, ncl)
  local i, j, w, k, ok, s, deg;
  deg := List(irr, x -> x[1]);
  for i in D do
    for j in D do
      if j < i then continue; fi;
      w := List([1..Length(irr)], c -> irr[c][i]*irr[c][j]/deg[c]);
      ok := true;
      for k in [2..ncl] do
        s := Sum([1..Length(irr)], c -> w[c]*GaloisCyc(irr[c][k], -1));
        if s = 0 then ok := false; break; fi;
      od;
      if ok then return [i,j]; fi;
    od;
  od;
  return fail;
end;

AnalysePi := function(t, pi, label, out)
  local sizes, irr, ncl, cn, ord, D, Dsz, delta, S, N, k, exp, bad, ratio, minr, mink, pc, line;
  sizes := SizesConjugacyClasses(t);
  irr := List(Irr(t), ValuesOfClassFunction);
  ncl := NrConjugacyClasses(t);
  cn := ClassNames(t, "ATLAS");
  ord := Size(t);
  # sanity: pi is a character with <pi,1> = 1 (transitive)
  if ScalarProduct(t, ClassFunction(t, pi), TrivialCharacter(t)) <> 1 then
    AppendTo(out, "  REP ", label, " WARNING <pi,1> <> 1\n");
  fi;
  D := Filtered([1..ncl], i -> pi[i] = 0);
  Dsz := Sum(sizes{D});
  delta := Dsz/ord;
  S := List(irr, chi -> Sum(D, i -> sizes[i]*chi[i]));
  N := [];
  for k in [1..ncl] do
    N[k] := Sum([1..Length(irr)], c -> S[c]^2 * GaloisCyc(irr[c][k], -1) / irr[c][1]) / ord;
    if not IsInt(N[k]) or N[k] < 0 then Error("non-integer count ", label, " ", k); fi;
  od;
  exp := Dsz^2/ord;
  bad := Filtered([1..ncl], k -> N[k] = 0);
  ratio := List([2..ncl], k -> N[k]/exp);
  minr := Minimum(ratio);
  mink := Position(ratio, minr) + 1;
  if Length(bad) = 0 and ncl <= 130 then pc := PairCheck(irr, D, ncl);
    if pc <> fail then pc := Concatenation(cn[pc[1]], "*", cn[pc[2]]); fi;
  elif Length(bad) = 0 then pc := "skipped"; else pc := "n/a"; fi;
  line := Concatenation("  REP ", label, " index=", String(pi[1]),
      " delta=", String(delta), " (~", String(Float(delta)), ")",
      " Dclasses=", String(cn{D}), " BAD=", String(cn{bad}),
      " VERDICT=", ShallowCopy(String(Length(bad)=0)),
      " hardest=", cn[mink], " ratio=", String(Float(minr)),
      " pair1CD=", String(pc), "\n");
  AppendTo(out, line);
end;
