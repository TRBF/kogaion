# O8-(3) = Omega^-_8(3) (trivial centre) with ALL maximal subgroups from ClassicalMaximals 1.2.
# Faithful perm rep on singular points + both types of nonsingular points (3 orbits), keys use per-orbit cycle types.
Read("lib.g"); Read("libB.g");
SetPrintFormattingStatus("*stdout*", false);
LoadPackage("classicalmaximals");
Print("CM version ", InstalledPackageVersion("classicalmaximals"), "\n");
L := Omega(-1, 8, 3); F := GF(3); Q := InvariantQuadraticForm(L).matrix;
pts := [];
for val in [Zero(F), One(F), -One(F)] do
  v := First(NormedRowVectors(F^8), w -> w*Q*w = val);
  Add(pts, Orbit(L, v, OnLines));
od;
Print("orbit lengths ", List(pts, Length), "\n");
dom := Concatenation(pts);
hom := ActionHomomorphism(L, dom, OnLines); G := Image(hom);
Assert(0, Size(G) = Size(L));
o1 := [1..Length(pts[1])]; o2 := Length(pts[1]) + [1..Length(pts[2])]; o3 := Length(pts[1]) + Length(pts[2]) + [1..Length(pts[3])];
Key := function(x) return [Order(x), List([o1,o2,o3], o -> Collected(CycleLengths(x, o)))]; end;
ML := ClassicalMaximalsGeneric("O-", 8, 3);
mx := List(ML, M -> Group(List(GeneratorsOfGroup(M), x -> ImageElm(hom, x))));
for i in [1..Length(mx)] do SetSize(mx[i], Size(ML[i])); Assert(0, ForAll(GeneratorsOfGroup(ML[i]), g -> g in L)); od;
# pairwise non-conjugacy check among equal orders (orbit-length invariant, then IsConjugate)
inv := List(mx, H -> [Size(H), List([o1,o2,o3], o -> Collected(List(Orbits(H, o), Length)))]);
for i in [1..Length(mx)] do for j in [i+1..Length(mx)] do
  if Size(mx[i]) = Size(mx[j]) then
    Print("same order ", i, " ", j, " ", Size(mx[i]), " inv_equal=", inv[i]=inv[j], "\n");
    if inv[i] = inv[j] then Print("   conjugate=", IsConjugate(G, mx[i], mx[j]), "\n"); fi;
  fi;
od; od;
S := SetupG(G);
Print("GROUP O8-(3) |G|=", Size(G), " ncl=", Length(S.ccl), " nmax=", Length(mx), " keys_unique=", Length(Set(S.keys)), "\n");
for H in mx do
  m := Meets(S, H); d := DeltaB(S, m);
  bad := WitnessB(S, m, 3000);
  Print("  MAX |H|=", Size(H), " index=", Size(G)/Size(H), " delta=", d, " (", Float(d), ") unwitnessed=", Length(bad), "\n");
od;
QUIT;
