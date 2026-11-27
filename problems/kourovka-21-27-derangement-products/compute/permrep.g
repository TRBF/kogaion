# Phase 2: analyse explicit transitive permutation representations P of a simple group G
# whose ctbllib table lacks Maxes.  Classes of P are matched to the ctbllib table with a
# modified copy of GAP's CompatibleConjugacyClassesDefault (myccc.g) which returns the
# partial identification if ambiguous.  pi(g) = #fixed points of class representatives.
# If ambiguity remains, ALL assignments of pi-values within ambiguous blocks are enumerated,
# those that are not characters with <pi,1>=1 are discarded, and every survivor is tested
# (the verdict is true only if it is true for every surviving candidate).
LoadPackage("atlasrep");
Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/core.g");
Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/myccc.g");

AnalysePerm := function(name, P, label, out)
  local t, ccl, deg, fixg, r, base, blocks, cands, i, b, vals, perms, newc, c, pi, irr, ok, lab, k, sp;
  t := CharacterTable(name);
  if Size(P) <> Size(t) then AppendTo(out, "  REP ", label, " ORDER MISMATCH\n"); return; fi;
  deg := NrMovedPoints(P);
  ccl := ConjugacyClasses(P);
  fixg := List(ccl, c -> deg - NrMovedPoints(Representative(c)));
  r := MyCCC(P, ccl, t, rec());
  if r = fail then AppendTo(out, "  REP ", label, " CLASSID INCONSISTENT\n"); return; fi;
  base := [];
  if IsRecord(r) then
    for i in [1..Length(r.bijection)] do
      if IsBound(r.bijection[i]) then base[i] := fixg[r.bijection[i]]; fi;
    od;
    blocks := List([1..Length(r.pi1)], i -> [r.pi1[i], fixg{r.pi2[i]}]);
  else
    base := fixg{r};
    blocks := [];
  fi;
  cands := [ base ];
  for b in blocks do
    perms := Set(PermutationsList(b[2]));
    newc := [];
    for c in cands do
      for vals in perms do
        pi := ShallowCopy(c);
        pi{b[1]} := vals;
        Add(newc, pi);
      od;
    od;
    cands := newc;
  od;
  irr := Irr(t);
  cands := Filtered(cands, pi -> ForAll(irr, chi -> IsInt(ScalarProduct(t, chi, ClassFunction(t, pi))) and ScalarProduct(t, chi, ClassFunction(t, pi)) >= 0)
                      and ScalarProduct(t, TrivialCharacter(t), ClassFunction(t, pi)) = 1);
  AppendTo(out, "  REP ", label, " deg=", deg, " primitive=", IsPrimitive(P, [1..deg]),
     " ambiguous_blocks=", Length(blocks), " surviving_pi_candidates=", Length(cands), "\n");
  for k in [1..Length(cands)] do
    AnalysePi(t, cands[k], Concatenation(label, " cand", String(k)), out);
  od;
end;
