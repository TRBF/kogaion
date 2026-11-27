LoadPackage("json");
files := ["results_g1.json","results_g2.json","results_g5.json","results_rem_g4.json","results_rem2_g4.json","results_g8.json","found_M12_135.json"];
toP := l -> PermList(List(l, i -> i + 1));;
for f in files do
  r := JsonStringToGap(StringFile(Concatenation("/data/code/conjecturesgobrr/problems/kourovka-20-37-hooshmand-subset-factorization/compute/", f)));
  G := Group(List(r.gens, toP));
  Print(f, " ", Size(G), " simple=", IsSimple(G), " ", IsomorphismTypeInfoFiniteSimpleGroup(G).name, " ", r.name, "\n");
  if Size(G)=20160 then Print("  nrClasses=", NrConjugacyClasses(G), " (A8:14, L3(4):10)\n"); fi;
od;
Print("Simple groups order 2..40000:\n");
for G in AllSmallNonabelianSimpleGroups([1..40000]) do
  Print(Size(G), " ", IsomorphismTypeInfoFiniteSimpleGroup(G).name, " maxorders=", SortedList(List(MaximalSubgroupClassReps(G), Size)), "\n");
od;
QUIT;
