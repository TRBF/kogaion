Read("lib.g"); Read("libB.g");
SetPrintFormattingStatus("*stdout*", false);
LoadPackage("classicalmaximals");
RunGroupList := function(nm, G, mx, T, single)
  local S, H, m, bad, d, s;
  S := SetupG(G);
  Print("GROUP ", nm, " |G|=", Size(G), " ncl=", Length(S.ccl), " nmax=", Length(mx), "\n");
  for H in mx do
    m := Meets(S, H); d := DeltaB(S, m);
    bad := WitnessB(S, m, T);
    s := "-"; if single then s := FindSingleB(S, m, 400); fi;
    Print("  MAX |H|=", Size(H), " index=", Size(G)/Size(H), " delta=", d, " (", Float(d), ") unwitnessed=", Length(bad), " singleclass=", s, "\n");
  od;
end;
for pr in [[4,4],[4,5],[5,3],[4,9]] do
  n := pr[1]; q := pr[2];
  L := SL(n,q); orb := NormedRowVectors(GF(q)^n); hom := ActionHomomorphism(L, orb, OnLines); G := Image(hom);
  ML := ClassicalMaximalsGeneric("L", n, q);
  zz := Size(L)/Size(G);
  mx := List(ML, M -> Group(List(GeneratorsOfGroup(M), x -> ImageElm(hom, x))));
  for i in [1..Length(mx)] do SetSize(mx[i], Size(ML[i])/zz); od;
  # only P1 and P_{n-1} (index (q^n-1)/(q-1)) plus all maxes for L4(4)
  if pr <> [4,4] then mx := Filtered(mx, H -> Size(G)/Size(H) = (q^n-1)/(q-1)); fi;
  RunGroupList(Concatenation("L", String(n), "(", String(q), ")"), G, mx, 3000, true);
od;
QUIT;
