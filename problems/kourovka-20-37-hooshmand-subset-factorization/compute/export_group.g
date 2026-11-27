# expects IDX (index into list of simple groups of order 10001..200000) and OUT (file)
LoadPackage("json");
L := AllSmallNonabelianSimpleGroups([10001..200000]);;
G := L[IDX];;
n := Size(G);;
if IsPermGroup(G) then
  hom := SmallerDegreePermutationRepresentation(G);; P := Image(hom);;
else
  hom := IsomorphismPermGroup(G);; P := Image(SmallerDegreePermutationRepresentation(Image(hom)));;
fi;
P := Group(SmallGeneratingSet(P));;
d := LargestMovedPoint(P);;
toL := g -> List([1..d], i -> i^g - 1);;
mx := MaximalSubgroupClassReps(P);;
subs := [];; seen := [];;
for M in mx do
  cc := ConjugacyClassesSubgroups(M);
  for c in cc do
    H := Representative(c);
    key := [Size(H), Collected(List(ConjugacyClasses(H), x->[Order(Representative(x)), Size(x)])), IsAbelian(H)];
    if Size(H) > 1 and not key in seen then
      Add(seen, key);
      Add(subs, rec(order := Size(H), gens := List(SmallGeneratingSet(H), toL)));
    fi;
  od;
od;
r := rec(name := Name(G), order := n, degree := d, gens := List(GeneratorsOfGroup(P), toL),
         maxorders := List(mx, Size), subgroups := subs);
PrintTo(OUT, GapToJsonString(r));
Print(Name(G), " n=", n, " deg=", d, " nsub=", Length(subs), "\n");
QUIT;
