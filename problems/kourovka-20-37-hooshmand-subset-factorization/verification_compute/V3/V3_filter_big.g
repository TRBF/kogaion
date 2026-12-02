# V3: BGV residue R1 from full subgroup class lists for the groups beyond Sz(8) that the report calls settled.
for G in [PSL(2,41), PSL(2,43), PSL(2,47), PSL(2,49), PSU(3,4), PSL(2,53)] do
  G := Image(IsomorphismPermGroup(G)); n := Size(G);
  cc := ConjugacyClassesSubgroups(G);
  prop := Filtered(Set(List(cc, c -> Size(Representative(c)))), o -> o < n);
  D := Filtered(DivisorsInt(n), a -> a*a <= n);
  R1 := Filtered(D, a -> ForAll(prop, m -> m mod a <> 0 and m mod (n/a) <> 0));
  Print(IsomorphismTypeInfoFiniteSimpleGroup(G).name, " n=", n, " maxproper=", Maximum(prop), " R1=", R1, "\n");
od;
QUIT;
