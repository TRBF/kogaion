# V3: list simple groups of order <= 32736 and compute, from ALL conjugacy classes of subgroups,
#  R0 = {a <= sqrt n : no subgroup of order a and none of order n/a}
#  R1 = {a <= sqrt n : neither a nor n/a divides the order of a proper subgroup}  (BGV Prop 1(ii) residue)
L := AllSmallNonabelianSimpleGroups([1..32736]);;
Print("count=", Length(L), "\n");
for G in L do
  n := Size(G);
  Print(n, " ", IsomorphismTypeInfoFiniteSimpleGroup(G).name, " nrcc=", NrConjugacyClasses(G), "\n");
od;
for G in Filtered(L, g -> Size(g) > 10000) do
  n := Size(G);
  cc := ConjugacyClassesSubgroups(G);
  ords := Set(List(cc, c -> Size(Representative(c))));
  prop := Filtered(ords, o -> o < n);
  maxcf := 1;
  for c in cc do
    if Size(Representative(c)) < n then
      for f in CompositionSeries(Representative(c)) do od;
    fi;
  od;
  D := Filtered(DivisorsInt(n), a -> a*a <= n);
  R0 := Filtered(D, a -> not (a in ords) and not (n/a in ords));
  R1 := Filtered(D, a -> ForAll(prop, m -> m mod a <> 0 and m mod (n/a) <> 0));
  Print(IsomorphismTypeInfoFiniteSimpleGroup(G).name, " n=", n, " nclasses_subgroups=", Length(cc), " maxproper=", Maximum(prop), "\n   R0=", R0, "\n   R1=", R1, "\n");
od;
QUIT;
