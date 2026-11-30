# V2: GAP identification + product check. Expects FILES (list of paths).
LoadPackage("json");
toP := l -> PermList(List(l, i -> i + 1));;
for f in FILES do
  r := JsonStringToGap(StringFile(f));
  G := Group(List(r.gens, toP));
  n := Size(G);
  Print(f, " |G|=", n, " stated=", r.order, " simple=", IsSimple(G), " type=", IsomorphismTypeInfoFiniteSimpleGroup(G).name);
  if n = 20160 then Print(" nrClasses=", NrConjugacyClasses(G), " (A8 has 14, L3(4) has 10)"); fi;
  Print("\n");
  for key in RecNames(r.results) do
    e := r.results.(key);
    if e.found = true then
      A := Set(List(e.A, toP)); B := Set(List(e.B, toP));
      # product check via counting: for each g in G count representations would be costly; use the set of products
      ok := Size(A) = e.a and Size(B) = e.b and e.a*e.b = n and IsSubset(G, A) and IsSubset(G, B);
      if ok then ok := Size(Set(ListX(A, B, \*))) = n; fi;
      Print("   a=", e.a, " b=", e.b, " ok=", ok, "\n");
    fi;
  od;
od;
QUIT;
