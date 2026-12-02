Read("lib.g");
# Every transitive action (all conjugacy classes of proper subgroups) of small simple groups, exhaustive.
for nm in ["A5","L3(2)","A6","L2(11)","L2(8)","L2(13)","M11"] do
  G := Image(IsomorphismPermGroup(AtlasGroup(nm)));
  ccs := ConjugacyClassesSubgroups(G);
  nbad := 0; nact := 0; mind := 1;
  # also check Delta_K subset Delta_H for H<=K at class level
  gcl := ConjugacyClasses(G);
  meet := List(ccs, cc -> Set(List(ConjugacyClasses(Representative(cc)), hc -> PositionProperty(gcl, c -> Representative(hc) in c))));
  mono := true;
  for i in [1..Length(ccs)] do for j in [1..Length(ccs)] do
    H := Representative(ccs[i]); K := Representative(ccs[j]);
    if Size(K) mod Size(H) = 0 and ForAny(ccs[j], KK -> IsSubgroup(KK, H)) then
      if not IsSubset(meet[j], meet[i]) then mono := false; fi;
    fi;
  od; od;
  for cc in ccs do
    H := Representative(cc);
    if Size(H) = Size(G) then continue; fi;
    P := Image(FactorCosetAction(G, H));
    r := Exhaustive(P); nact := nact + 1;
    if Length(r.bad) > 0 then nbad := nbad + 1; Print("  FAIL ", nm, " |H|=", Size(H), "\n"); fi;
    if r.delta < mind then mind := r.delta; fi;
  od;
  Print("SMALL ", nm, " |G|=", Size(G), " actions=", nact, " failures=", nbad, " min_delta=", mind, " monotone=", mono, "\n");
od;
QUIT;
