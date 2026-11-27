# Usage: gap.sh -o 700m -c 'N:=256;LO:=1;HI:=1000;MODE:="full";OUT:="out/x";' scan.g < /dev/null
# MODE "full": run AutPGrp on every group; "filter": only if cheap lower bound B <= |G|.
# Output line per group: id isAbelian class rank logZ B_log autsize_log_or_-1 flag
LoadPackage("autpgrp");
p := SmallestRootInt(N);
HomSize := function(a, b)  # |Hom(A,B)| for abelian invariants lists a,b
  local s, x, y; s := 1;
  for x in a do for y in b do s := s * Gcd(x, y); od; od;
  return s;
end;
# lower bound for |Aut(G)|:  |G:Z| * |Hom(G/G', Z cap Phi)| / |Z2:Z|
LowerBound := function(G)
  local Z, Z2, F, ZF, L;
  Z2 := UpperCentralSeries(G);   # [G, ..., Z_2, Z_1, 1]
  L := Length(Z2);
  Z := Z2[L-1];
  if L >= 3 then Z2 := Z2[L-2]; else Z2 := Z; fi;
  F := FrattiniSubgroup(G);
  ZF := Intersection(Z, F);
  return Index(G, Z) * HomSize(AbelianInvariants(G), AbelianInvariants(ZF)) / Index(Z2, Z);
end;
out := OutputTextFile(Concatenation(OUT, ".part"), false);
SetPrintFormattingStatus(out, false);
for i in [LO..HI] do
  G := SmallGroup(N, i);
  ab := IsAbelian(G);
  B := LowerBound(G);
  if MODE = "full" or B <= N then
    A := AutomorphismGroupPGroup(G);
    s := A.size;
  else
    s := -1;
  fi;
  flag := "";
  if s = N then
    # candidate: build Aut(G) as a group and test isomorphism
    AA := ConvertHybridAutGroup(A);
    iso := IsomorphismPcGroup(AA);
    P := Image(iso);
    if IdGroupsAvailable(N) then
      if IdGroup(P) = IdGroup(G) then flag := "ISO"; else flag := Concatenation("NONISO:", String(IdGroup(P)[2])); fi;
    else
      if IsomorphismGroups(P, G) <> fail then flag := "ISO"; else flag := "NONISO"; fi;
    fi;
  fi;
  AppendTo(out, i, " ", ab, " ", NilpotencyClassOfGroup(G), " ", RankPGroup(G), " ",
     Log(Size(Centre(G)), p), " ", B, " ", s, " ", flag, "\n");
od;
CloseStream(out);
Exec(Concatenation("mv ", OUT, ".part ", OUT, ".done"));
QUIT;
