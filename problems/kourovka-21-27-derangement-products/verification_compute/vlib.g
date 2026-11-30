# Independent verifier code (written fresh; does NOT use derange.g/core.g/classical.g/myccc.g,
# no character tables, no ClassicalMaximals).
# A transitive action is given as a permutation group P on [1..n].
# x is a derangement  <=>  x moves every point of [1..n].

IsDer := function(x, n) return NrMovedPoints(x) = n and LargestMovedPoint(x) = n; end;
# (for x in a group transitive on [1..n], NrMovedPoints(x)=n already forces this; kept explicit)

# Returns rec(ok, delta, nclasses, failed) where failed = class reps for which no witness was found.
# Witness for g: x with x and x^-1*g both derangements.
# mode "exhaustive": loop over all elements of P (only for small |P|), deterministic.
# mode "random": uniform random x, up to T tries per class, then report failure (NOT a disproof).
CheckDeltaSquared := function(P, mode, T)
  local n, ccl, reps, delta, failed, g, found, x, t, els, D, i;
  n := LargestMovedPoint(P);
  Assert(0, IsTransitive(P, [1..n]));
  ccl := ConjugacyClasses(P);
  reps := List(ccl, Representative);
  delta := Sum(Filtered(ccl, c -> IsDer(Representative(c), n)), Size) / Size(P);
  failed := [];
  if mode = "exhaustive" then
    els := AsList(P);
    D := Filtered(els, x -> IsDer(x, n));
    Assert(0, Length(D) = delta*Size(P));
  fi;
  for g in reps do
    found := false;
    if mode = "exhaustive" then
      for x in D do
        if IsDer(x^-1*g, n) then found := true; break; fi;
      od;
    else
      for t in [1..T] do
        x := Random(P);
        if IsDer(x, n) and IsDer(x^-1*g, n) then found := true; break; fi;
      od;
    fi;
    if not found then Add(failed, g); fi;
  od;
  return rec(ok := Length(failed) = 0, delta := delta, nclasses := Length(ccl), failed := failed, ccl := ccl);
end;

# Fully explicit: compute the whole set Delta*Delta and compare with P (tiny groups only).
FullProductSet := function(P)
  local n, D, S, x, y;
  n := LargestMovedPoint(P);
  D := Filtered(AsList(P), x -> IsDer(x, n));
  S := Set([]);
  for x in D do for y in D do AddSet(S, x*y); od; od;
  return [Length(S), Size(P), Length(D)];
end;

# Single-class test: is G = {1} u C^2 for the class C of c ?  (random witnesses x in C with x^-1*g in C)
# membership in C: cycle type on [1..n] + order, then IsConjugate if needed.
CycKey := function(x, n) return [Order(x), CycleLengths(x, [1..n])]; end;
CycKeySorted := function(x, n) local l; l := ShallowCopy(CycleLengths(x, [1..n])); Sort(l); return [Order(x), l]; end;
SingleClassSquare := function(P, c, ccl, T)
  local n, keyc, uniq, g, found, t, x, y, failed;
  n := LargestMovedPoint(P);
  keyc := CycKeySorted(c, n);
  uniq := Number(ccl, cl -> CycKeySorted(Representative(cl), n) = keyc) = 1;
  failed := [];
  for g in List(ccl, Representative) do
    if IsOne(g) then continue; fi;
    found := false;
    for t in [1..T] do
      x := c^Random(P);
      y := x^-1*g;
      if CycKeySorted(y, n) = keyc and (uniq or IsConjugate(P, y, c)) then found := true; break; fi;
    od;
    if not found then Add(failed, g); fi;
  od;
  return failed;
end;

# For each derangement class C (smallest number of candidates first), try SingleClassSquare.
FindSquareClass := function(P, ccl, T)
  local n, dcl, cl, f;
  n := LargestMovedPoint(P);
  dcl := Filtered(ccl, cl -> IsDer(Representative(cl), n));
  # prefer large classes
  Sort(dcl, function(a, b) return Size(a) > Size(b); end);
  for cl in dcl do
    f := SingleClassSquare(P, Representative(cl), ccl, T);
    if Length(f) = 0 then return [Order(Representative(cl)), Size(cl)]; fi;
  od;
  return fail;
end;

Report := function(label, P, r)
  Print("RESULT ", label, " deg=", LargestMovedPoint(P), " |G|=", Size(P), " ncl=", r.nclasses,
        " delta=", r.delta, " ok=", r.ok, " nfailed=", Length(r.failed), "\n");
end;
