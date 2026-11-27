# All M12-classes of subgroups with order dividing 270*32*11 (i.e. relevant to a in {135,270,297}), as permutation gens on 12 points
LoadPackage("json");
G := MathieuGroup(12);;
toL := g -> List([1..12], i -> i^g - 1);;
mx := MaximalSubgroupClassReps(G);;
ccG := ConjugacyClasses(G);; Print(List(ccG, c -> Order(Representative(c))), "\n");
reps := [];;
for M in mx do
  for c in ConjugacyClassesSubgroups(M) do
    H := Representative(c);
    if Size(H) > 1 and (2^6*3^3*5*11) mod Size(H) = 0 and Size(H) < 2000 then
      if ForAll(reps, K -> Size(K) <> Size(H) or not IsConjugate(G, K, H)) then Add(reps, H); fi;
    fi;
  od;
od;
Print(Length(reps), " classes; orders ", Collected(List(reps, Size)), "\n");
r := rec(name := "M12", order := Size(G), degree := 12, gens := List(GeneratorsOfGroup(G), toL),
  maxorders := List(mx, Size),
  subgroups := List(reps, H -> rec(order := Size(H), gens := List(SmallGeneratingSet(H), toL),
      desc := StructureDescription(H), classes := Set(Filtered(List(ConjugacyClasses(H), c -> PositionProperty(ccG, C -> Representative(c) in C)), x -> x > 1)))));
SetPrintFormattingStatus("*stdout*", false);
PrintTo("groups/M12_full.json", GapToJsonString(r));
QUIT;
