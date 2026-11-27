# Phase 3: all maximal subgroups of a classical simple group G = L/Z(L) via the
# ClassicalMaximals package (complete lists for dimension <= 12, incl. class S).
#  - L = SL/SU/Sp/Omega (GAP standard forms), P = faithful perm rep of G = L/Z on the
#    L-orbit of a (singular/isotropic) 1-space (kernel = scalars in L).
#  - for each maximal M of L (M contains Z), H = image of M in P, and
#    pi(g) = |C_P(g)| * sum_{H-classes h^H in g^P} 1/|C_H(h)|  (exact fusion via IsConjugate).
#  - P's classes are matched to the ctbllib table (myccc.g, ambiguity enumerated as in permrep.g)
#  - then AnalysePi from core.g.
LoadPackage("classicalmaximals");
Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/core.g");
Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/myccc.g");

StdGroup := function(type, n, q)
  if type = "L" then return SL(n,q);
  elif type = "U" then return SU(n,q);
  elif type = "S" then return Sp(n,q);
  elif type = "O" then return Omega(n,q);
  elif type = "O+" then return Omega(1,n,q);
  elif type = "O-" then return Omega(-1,n,q);
  fi;
end;

PermRepOf := function(L, type, n, q)
  # orbit of a singular (isotropic) 1-space; for L, all points.
  local F, v, form, vecs, orb, hom, Q, B, i;
  F := DefaultFieldOfMatrixGroup(L);
  if type = "L" then
    orb := NormedRowVectors(F^n);
  else
    # find a nonzero isotropic / singular vector
    if type in ["O", "O+", "O-"] then
      Q := InvariantQuadraticForm(L).matrix;
      v := First(NormedRowVectors(F^n), w -> w*Q*w = Zero(F));
    else
      v := ZeroMutable(One(L)[1]); v[1] := One(F);  # e_1 is isotropic for antidiag forms
      if type = "U" then
        B := InvariantSesquilinearForm(L).matrix;
        Assert(0, v*B*List(v, x -> x^RootInt(Size(F),2)) = Zero(F));
      else
        B := InvariantBilinearForm(L).matrix;
      fi;
    fi;
    orb := Orbit(L, NormedRowVector(v), OnLines);
  fi;
  hom := ActionHomomorphism(L, orb, OnLines);
  return hom;
end;

ClassicalRun := function(type, n, q, name, out, maxlist)
  local L, hom, P, tbl, ccl, reps, cents, ords, nat, r, base, blocks, mi, M, H, cH, piP, h, j, cand, k,
        perms, cands, newc, c, vals, pi, irr, b, ZL, idx, lab, t0, fixnat, ncomb;
  t0 := Runtime();
  L := StdGroup(type, n, q);
  hom := PermRepOf(L, type, n, q);
  P := Image(hom);
  tbl := CharacterTable(name);
  if Size(P) <> Size(tbl) then AppendTo(out, "GROUP ", name, " ORDER MISMATCH ", Size(P), "\n"); return; fi;
  ccl := ConjugacyClasses(P);
  reps := List(ccl, Representative);
  cents := List(ccl, c -> Size(P)/Size(c));
  ords := List(reps, Order);
  fixnat := List(reps, x -> NrMovedPoints(P) - NrMovedPoints(x));
  r := MyCCC(P, ccl, tbl, rec());
  if r = fail then AppendTo(out, "GROUP ", name, " CLASSID INCONSISTENT\n"); return; fi;
  if not IsRecord(r) then r := rec(bijection := r, pi1 := [], pi2 := []); fi;
  irr := Irr(tbl);
  if maxlist = fail then maxlist := ClassicalMaximalsGeneric(type, n, q); fi;
  AppendTo(out, "GROUP ", name, " via ClassicalMaximals(", type, ",", n, ",", q, ") permdeg=", NrMovedPoints(P),
       " nmaxes=", Length(maxlist), " ambiguous_blocks=", Length(r.pi1), " setup_ms=", Runtime()-t0, "\n");
  ZL := Size(L)/Size(P);
  for mi in [1..Length(maxlist)] do
    M := maxlist[mi];
    H := Group(List(GeneratorsOfGroup(M), g -> ImageElm(hom, g)));
    idx := Size(P) / (Size(M)/ZL);
    SetSize(H, Size(M)/ZL);
    cH := ConjugacyClasses(H);
    piP := List(ccl, c -> 0);
    for h in cH do
      k := Representative(h);
      cand := Filtered([1..Length(ccl)], j -> ords[j] = Order(k) and cents[j] mod (Size(H)/Size(h)) = 0
                                         and fixnat[j] = NrMovedPoints(P) - NrMovedPoints(k));
      if Length(cand) > 1 then
        cand := Filtered(cand, j -> k in ccl[j]);
      fi;
      if Length(cand) <> 1 then Error("fusion failure"); fi;
      piP[cand[1]] := piP[cand[1]] + cents[cand[1]] * Size(h) / Size(H);
    od;
    Assert(0, piP[Position(reps, One(P))] = idx);
    # transfer to tbl ordering, enumerating ambiguity
    base := [];
    for j in [1..Length(r.bijection)] do
      if IsBound(r.bijection[j]) then base[j] := piP[r.bijection[j]]; fi;
    od;
    # number of candidate assignments; if too many, use the conservative test (see below)
    ncomb := Product(List([1..Length(r.pi1)], b -> NrPermutationsList(piP{r.pi2[b]})));
    if ncomb > 2000 then
      # CONSERVATIVE: classes whose pi-value is 0 under every assignment form a subset D0 of the true
      # derangement classes; D0^2 = G (minus nothing) implies Delta^2 = G.  pseudo-pi = 0 on D0, 1 elsewhere.
      pi := List([1..Length(irr)], j -> 1);
      for j in [1..Length(r.bijection)] do
        if IsBound(r.bijection[j]) and piP[r.bijection[j]] = 0 then pi[j] := 0; fi;
      od;
      for b in [1..Length(r.pi1)] do
        if ForAll(piP{r.pi2[b]}, x -> x = 0) then pi{r.pi1[b]} := List(r.pi1[b], x -> 0); fi;
      od;
      lab := Concatenation(name, " M", String(mi), " |H|=", String(Size(H)));
      AppendTo(out, "  MAXSUB ", lab, " index=", idx, " surviving_pi_candidates=1 CONSERVATIVE(ncomb=", ncomb, ")\n");
      AnalysePi(tbl, pi, Concatenation(lab, " cand1 CONSERVATIVE-lowerbound"), out);
      continue;
    fi;
    cands := [ base ];
    for b in [1..Length(r.pi1)] do
      perms := Set(PermutationsList(piP{r.pi2[b]}));
      newc := [];
      for c in cands do for vals in perms do
        pi := ShallowCopy(c); pi{r.pi1[b]} := vals; Add(newc, pi);
      od; od;
      cands := newc;
    od;
    cands := Filtered(cands, pi -> ForAll(irr, chi -> IsInt(ScalarProduct(tbl, chi, ClassFunction(tbl, pi)))
                    and ScalarProduct(tbl, chi, ClassFunction(tbl, pi)) >= 0)
                    and ScalarProduct(tbl, TrivialCharacter(tbl), ClassFunction(tbl, pi)) = 1);
    lab := Concatenation(name, " M", String(mi), " |H|=", String(Size(H)));
    AppendTo(out, "  MAXSUB ", lab, " index=", idx, " surviving_pi_candidates=", Length(cands), "\n");
    for k in [1..Length(cands)] do
      AnalysePi(tbl, cands[k], Concatenation(lab, " cand", String(k)), out);
    od;
  od;
  AppendTo(out, "ENDGROUP ", name, " total_ms=", Runtime()-t0, "\n");
end;
