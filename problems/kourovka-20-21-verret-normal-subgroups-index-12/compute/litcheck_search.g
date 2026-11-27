# Sanity search (lit-check): every witness G has D=K∩L normal with G/D ≅ A4×C4 or A4×C12,
# so |G| = 48|D|.  LCSearch SmallGroups of order 48*d for a pair of isomorphic normal
# subgroups K, L of index 12 with G/K ≅ C12, G/L ≅ A4.
A4 := AlternatingGroup(4); C12 := CyclicGroup(IsPermGroup, 12);
LCSearch := function(n)
  local nr, i, G, ab, kA, kC, K, L, found, tested;
  nr := NumberSmallGroups(n); found := 0; tested := 0;
  for i in [1..nr] do
    G := SmallGroup(n, i);
    ab := AbelianInvariants(G);
    # need C4 and C3 quotient of abelianisation
    if not (ForAny(ab, x -> x mod 4 = 0) and ForAny(ab, x -> x mod 3 = 0)) then continue; fi;
    if Size(DerivedSubgroup(G)) * 12 > n then continue; fi;   # need |G'| <= |K| ... trivially true
    kA := Set(List(GQuotients(G, A4), Kernel));
    if kA = [] then continue; fi;
    kC := Set(List(GQuotients(G, C12), Kernel));
    if kC = [] then continue; fi;
    tested := tested + 1;
    for K in kC do for L in kA do
      if IdGroup(K) = IdGroup(L) then
        Print("WITNESS FOUND: SmallGroup(", n, ",", i, ")\n"); found := found + 1;
      fi;
    od; od;
  od;
  Print("order ", n, ": groups ", nr, ", passed filters ", tested, ", witnesses ", found, "\n");
end;
for d in [1..15] do LCSearch(48*d); od;
for d in [17..31] do LCSearch(48*d); od;
QUIT;
