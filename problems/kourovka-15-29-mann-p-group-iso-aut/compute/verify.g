# Independent check, run with: gap.sh -A verify.g  (no autoloaded packages => no AutPGrp)
# Input: LIST := [[N,i],...] given via -c. For each: |Aut(G)| via GAP library AutomorphismGroup,
# and if |Aut|=|G|, test G ~= Aut(G) via IsomorphismGroups on a permutation representation;
# if iso found, verify it explicitly (bijective homomorphism on generators).
LoadPackage("smallgrp");
Print("autpgrp loaded? ", IsPackageLoaded("autpgrp"), "\n");
KMFP15 := G -> [Size(G), AbelianInvariants(G), Size(Centre(G)), NilpotencyClassOfGroup(G),
   Collected(List(ConjugacyClasses(G), c -> [Order(Representative(c)), Size(c)]))];
for x in LIST do
  G := SmallGroup(x[1], x[2]);
  A := AutomorphismGroup(G);
  s := Size(A);
  res := "";
  if s = Size(G) then
    P := Image(IsomorphismPermGroup(A));
    fpG := KMFP15(G); fpP := KMFP15(P);
    iso := IsomorphismGroups(G, P);
    if iso = fail then res := Concatenation("NONISO fingerprints_equal=", String(fpG = fpP));
    else
      ok := IsBijective(iso) and ForAll(GeneratorsOfGroup(G), g -> ForAll(GeneratorsOfGroup(G),
             h -> Image(iso, g*h) = Image(iso, g)*Image(iso, h)));
      res := Concatenation("ISO verified=", String(ok));
    fi;
  fi;
  Print(x, " |Aut|=", s, " ", res, "\n");
od;
QUIT;
