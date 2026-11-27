# Independent brute-force check of the counting formula on small permutation groups:
# for each class rep g of P, N_bf(g) = #{x in Delta : x^-1 g in Delta} by enumeration,
# compared with N_chi(g) = (1/|G|) sum_chi S_chi^2 conj(chi(g))/chi(1) using the character
# table computed by GAP directly from P (Dixon-Schneider, no ctbllib).
LoadPackage("atlasrep");
Check := function(P, label)
  local deg, els, isder, Delta, ccl, t, irr, sizes, D, S, Nchi, Nbf, k, g, ord, ok;
  deg := LargestMovedPoint(P);
  els := AsList(P);
  Delta := Filtered(els, x -> NrMovedPoints(x) = deg);
  isder := x -> NrMovedPoints(x) = deg;
  t := CharacterTable(P);
  ccl := ConjugacyClasses(t);
  irr := List(Irr(t), ValuesOfClassFunction);
  sizes := SizesConjugacyClasses(t);
  ord := Size(P);
  D := Filtered([1..Length(ccl)], i -> NrMovedPoints(Representative(ccl[i])) = deg);
  S := List(irr, chi -> Sum(D, i -> sizes[i]*chi[i]));
  ok := true;
  for k in [1..Length(ccl)] do
    g := Representative(ccl[k]);
    Nchi := Sum([1..Length(irr)], c -> S[c]^2*GaloisCyc(irr[c][k], -1)/irr[c][1])/ord;
    Nbf := Number(Delta, x -> isder(x^-1*g));
    if Nchi <> Nbf then ok := false; Print("MISMATCH ", label, " class ", k, " ", Nchi, " ", Nbf, "\n"); fi;
  od;
  Print(label, " |G|=", ord, " deg=", deg, " |Delta|=", Length(Delta), " min_N=", 
        Minimum(List(ccl, c -> Number(Delta, x -> isder(x^-1*Representative(c))))), " formula_matches_bruteforce=", ok, "\n");
end;
for nm in ["A5", "L3(2)", "A6", "L2(11)", "M11", "U3(3)", "L3(3)", "U4(2)", "A7"] do
  for r in AllAtlasGeneratingSetInfos(nm, IsPermGroup, true) do
    if r.p <= 200 then Check(AtlasGroup(r), Concatenation(nm, " on ", String(r.p), " points (", String(r.repnr), ")")); fi;
  od;
od;
QUIT;
