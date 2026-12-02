# Independent verifier library (v2). No character tables, no project code.
# Action of G on cosets of H as a permutation group P; x derangement <=> moves all points.
IsDerP := function(x, n) return NrMovedPoints(x) = n; end;

# Exhaustive: for each class rep g of P, is there x in Delta with x^-1 g in Delta?
Exhaustive := function(P)
  local n, D, reps, bad, g;
  n := NrMovedPoints(P);
  D := Filtered(AsList(P), x -> IsDerP(x, n));
  reps := List(ConjugacyClasses(P), Representative);
  bad := Filtered(reps, g -> not ForAny(D, x -> IsDerP(x^-1*g, n)));
  return rec(delta := Length(D)/Size(P), bad := bad, nreps := Length(reps));
end;

# Random witnesses (positive witnesses are proofs; failure is NOT a disproof).
Witness := function(P, T)
  local n, reps, bad, g, t, x, ok;
  n := NrMovedPoints(P);
  reps := List(ConjugacyClasses(P), Representative);
  bad := [];
  for g in reps do
    ok := false;
    for t in [1..T] do
      x := PseudoRandom(P);
      if IsDerP(x, n) and IsDerP(x^-1*g, n) then ok := true; break; fi;
    od;
    if not ok then Add(bad, g); fi;
  od;
  return rec(bad := bad, nreps := Length(reps));
end;

# Exact delta from classes of P.
DeltaP := function(P)
  local n; n := NrMovedPoints(P);
  return Sum(Filtered(ConjugacyClasses(P), c -> IsDerP(Representative(c), n)), Size)/Size(P);
end;

# Single class test: G = {1} u C^2, C = class of c. Positive witness per nonidentity class.
Key := function(x) return [Order(x), Collected(CycleLengths(x, MovedPoints(x)))]; end;
SingleClass := function(P, c, T)
  local reps, kc, nsame, bad, g, t, x, y, ok, ccl;
  ccl := ConjugacyClasses(P);
  reps := List(ccl, Representative);
  kc := Key(c);
  nsame := Number(reps, r -> Key(r) = kc);
  bad := [];
  for g in reps do
    if IsOne(g) then continue; fi;
    ok := false;
    for t in [1..T] do
      x := c^PseudoRandom(P); y := x^-1*g;
      if Key(y) = kc and (nsame = 1 or IsConjugate(P, y, c)) then ok := true; break; fi;
    od;
    if not ok then Add(bad, g); fi;
  od;
  return bad;
end;

FindSingleClass := function(P, T)
  local n, dcl, cl, b;
  n := NrMovedPoints(P);
  dcl := Filtered(ConjugacyClasses(P), cl -> IsDerP(Representative(cl), n));
  Sort(dcl, function(a,b) return Size(a) > Size(b); end);
  for cl in dcl do
    b := SingleClass(P, Representative(cl), T);
    if Length(b) = 0 then return [Order(Representative(cl)), Size(cl)]; fi;
  od;
  return fail;
end;
