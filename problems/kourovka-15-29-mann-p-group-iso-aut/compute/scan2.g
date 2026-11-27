# scan2.g: same as scan.g but the bound B is computed in two stages (early exit).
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
  local Z, Z2, F, ZF, L, h;
  # stage 1 (cheap): |Aut(G)| >= |Aut_c(G)| >= |Hom(G/G', Z cap Phi)|
  Z := Centre(G); F := FrattiniSubgroup(G); ZF := Intersection(Z, F);
  h := HomSize(AbelianInvariants(G), AbelianInvariants(ZF));
  if h > N then return h; fi;
  # stage 2: |Aut(G)| >= |Inn(G) Aut_c(G)| >= |G:Z| * h / |Z2:Z| = |G:Z2| * h
  Z2 := UpperCentralSeries(G);   # [G, ..., Z_2, Z_1, 1]
  L := Length(Z2);
  if L >= 3 then Z2 := Z2[L-2]; else Z2 := Z; fi;
  return Index(G, Z2) * h;
end;
out := OutputTextFile(Concatenation(OUT, ".part"), false);
SetPrintFormattingStatus(out, false);
for i in [LO..HI] do
  G := SmallGroup(N, i);
  ab := IsAbelian(G);
  if MODE = "filter" and ab then B := 0; else B := LowerBound(G); fi;
  if MODE = "filter" and ab then
    s := -2;   # abelian: G ~= Aut(G) would force Aut(G) abelian, hence G cyclic; |Aut(C_{p^n})| = p^(n-1)(p-1) <> p^n
  elif MODE = "filter" and B <= N and Size(Centre(G)) = p and DerivedSubgroup(G) = Centre(G)
        and FrattiniSubgroup(G) = Centre(G) and N >= p^5 then
    s := -3;   # extraspecial of order p^(1+2n), n>=2: Out(G) contains Sp(2n,p) (p odd) / O^{+-}(2n,2) (p=2) (Winter 1972), so Aut(G) is not a p-group
  elif MODE = "full" or B <= N then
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
