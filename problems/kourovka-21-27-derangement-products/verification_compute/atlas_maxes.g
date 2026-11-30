LoadPackage("atlasrep");
Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/verification_compute/vlib.g");
# all maximal subgroups via AtlasRep straight-line programs (independent of ctbllib fusions / ClassicalMaximals)
DoGroup := function(nm, maxidx)
  local G, k, H, P, r, info, nmax;
  G := AtlasGroup(nm); if G = fail then Print("NOATLAS ", nm, "\n"); return; fi;

  nmax := 0;
  for k in [1..40] do
    H := AtlasSubgroup(G, k);
    if H = fail then break; fi;
    nmax := k;
    if Index(G, H) > maxidx then Print("SKIP ", nm, " max", k, " index=", Index(G,H), "\n"); continue; fi;
    P := Image(FactorCosetAction(G, H));
    r := CheckDeltaSquared(P, "random", 20000);
    Report(Concatenation(nm, " max", String(k), " |H|=", String(Size(H))), P, r);
  od;
  Print("GROUPDONE ", nm, " maxes available via AtlasRep: ", nmax, "\n");
end;

DoGroup("U4(3)", 30000);
DoGroup("L4(4)", 30000);
DoGroup("U5(2)", 30000);
DoGroup("G2(3)", 30000);
QUIT;
