# Audit of ClassicalMaximals 1.1 output used in phase 3 (own code):
#  - is the generated group really of the stored order?  (generator bugs fixed in CM 1.2: #182,#183,#184,#189,#198,#199)
#  - are two returned subgroups conjugate in G?  (duplicate classes => some class missing; #181,#187,#197)
LoadPackage("classicalmaximals");
Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/minusfix.g"); # only for MinusTypeMissing
Std := function(t, n, q)
  if t = "L" then return SL(n,q); elif t = "U" then return SU(n,q); elif t = "S" then return Sp(n,q);
  elif t = "O" then return Omega(n,q); elif t = "O+" then return Omega(1,n,q); elif t = "O-" then return Omega(-1,n,q); fi;
end;
Audit := function(t, n, q, extra)
  local L, F, Q, v, orb, hom, P, ms, Hs, sz, i, j, H, inv, Z, out, ok, M;
  L := Std(t, n, q); F := DefaultFieldOfMatrixGroup(L);
  if t in ["O","O+","O-"] then
    Q := InvariantQuadraticForm(L).matrix;
    v := First(NormedRowVectors(F^n), w -> w*Q*w = Zero(F));
  elif t = "L" then v := NormedRowVectors(F^n)[1];
  else v := ZeroMutable(One(L)[1]); v[1] := One(F); fi;
  orb := Orbit(L, NormedRowVector(v), OnLines);
  hom := ActionHomomorphism(L, orb, OnLines); P := Image(hom);
  Z := Size(L)/Size(P);
  ms := ClassicalMaximalsGeneric(t, n, q);
  if extra then ms := Concatenation(ms, MinusTypeMissing(n, q)); fi;
  Hs := []; ok := true;
  for M in ms do
    if not ForAll(GeneratorsOfGroup(M), g -> g in L) then Print("  NOT IN L!\n"); ok := false; fi;
    H := Group(List(GeneratorsOfGroup(M), g -> ImageElm(hom, g)));
    sz := Size(H);
    if sz <> Size(M)/Z then Print("  ORDER MISMATCH stored ", Size(M)/Z, " actual ", sz, "\n"); ok := false; fi;
    Add(Hs, H);
  od;
  inv := List(Hs, H -> [Size(H), Collected(List(Orbits(H, [1..NrMovedPoints(P)]), Length))]);
  for i in [1..Length(Hs)] do for j in [i+1..Length(Hs)] do
    if inv[i] = inv[j] then
      if IsConjugate(P, Hs[i], Hs[j]) then Print("  DUPLICATE: ", i, " ~ ", j, " order ", Size(Hs[i]), "\n"); ok := false; fi;
    fi;
  od; od;
  Print("AUDIT ", t, n, "(", q, ") nreturned=", Length(ms), " orders=", List(Hs, Size), " clean=", ok, "\n");
end;
for a in [ ["O-",8,3,true], ["O",7,5,false], ["O",9,3,false], ["U",4,4,false], ["U",4,5,false], ["U",5,3,false],
           ["U",5,4,false], ["U",7,2,false], ["S",4,7,false], ["S",4,8,false], ["S",4,9,false], ["L",4,5,false],
           ["L",4,9,false], ["L",5,3,false], ["S",6,4,false], ["S",6,5,false], ["O+",10,2,false], ["O-",10,2,true],
           ["S",8,3,false], ["O-",12,2,true], ["L",8,2,false], ["L",4,4,false] ] do
  Audit(a[1], a[2], a[3], a[4]);
od;
QUIT;
