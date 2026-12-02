# V3: identify the group of each JSON file (rebuild from gens) and list the a values with found=true.
LoadPackage("json");
toP := l -> PermList(List(l, i -> i + 1));;
for f in FILES do
  r := JsonStringToGap(StringFile(f));
  G := Group(List(r.gens, toP));
  Print(f, " |G|=", Size(G), " simple=", IsSimple(G), " type=", IsomorphismTypeInfoFiniteSimpleGroup(G).name);
  if Size(G) = 20160 then Print(" nrClasses=", NrConjugacyClasses(G), " (L3(4):10, A8:14)"); fi;
  Print("\n   found a: ", SortedList(List(Filtered(RecNames(r.results), k -> r.results.(k).found = true), k -> r.results.(k).a)), "\n");
od;
QUIT;
