# Check the counting formula N(g) = (1/|G|) sum_chi S_chi^2 conj(chi(g))/chi(1), S_chi = sum_{C in Delta}|C| chi(C)
# against an exact brute-force count #{(x,y) in Delta^2 : xy = g}, using GAP's own Irr of the permutation group.
Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/verification_compute/vlib.g");
for e in [ ["L3(2)", PSL(3,2)], ["A6", AlternatingGroup(6)], ["M11", MathieuGroup(11)], ["U4(2)", PSp(4,3)] ] do
  G := e[2];
  for H in MaximalSubgroupClassReps(G) do
    P := Image(FactorCosetAction(G, H)); n := LargestMovedPoint(P);
    T := CharacterTable(P); ccl := ConjugacyClasses(T); irr := Irr(T);
    D := Filtered([1..Length(ccl)], i -> IsDer(Representative(ccl[i]), n));
    S := List(irr, chi -> Sum(D, i -> Size(ccl[i]) * chi[i]));
    Dels := Filtered(AsList(P), x -> IsDer(x, n));
    ok := true;
    for k in [1..Length(ccl)] do
      g := Representative(ccl[k]);
      Nf := Sum([1..Length(irr)], c -> S[c]^2 * ComplexConjugate(irr[c][k]) / irr[c][1]) / Size(P);
      Nb := Number(Dels, x -> IsDer(x^-1*g, n));   # y = x^-1 g determined by x
      if Nf <> Nb then ok := false; Print("MISMATCH ", e[1], " k=", k, " ", Nf, " ", Nb, "\n"); fi;
    od;
    Print("FORMULA ", e[1], " deg=", n, " agree=", ok, "\n");
  od;
od;
QUIT;
