# all p-groups of order p^n with p^n <= 3125 (excluding 128,256,512 etc. handled elsewhere): list groups with |Aut(G)| = |G|
LoadPackage("autpgrp");
out := OutputTextFile("small_orders.txt", false); SetPrintFormattingStatus(out, false);
for N in [4,8,16,32,64, 9,27,81,243,729, 25,125,625,3125, 49,343,2401, 121,1331] do
  cnt := [0,0,0];
  for i in [1..NumberSmallGroups(N)] do
    G := SmallGroup(N,i); s := AutomorphismGroupPGroup(G).size;
    if s < N then cnt[1] := cnt[1]+1; elif s = N then cnt[2] := cnt[2]+1;
      A := ConvertHybridAutGroup(AutomorphismGroupPGroup(G)); P := Image(IsomorphismPcGroup(A));
      AppendTo(out, "EQ ", [N,i], " ", StructureDescription(G), " class ", NilpotencyClassOfGroup(G), " Aut~=G: ", IsomorphismGroups(G,P) <> fail, " Aut=", StructureDescription(P), "\n");
    else cnt[3] := cnt[3]+1; fi;
  od;
  AppendTo(out, "ORDER ", N, " ngroups ", NumberSmallGroups(N), " lt/eq/gt ", cnt, "\n");
od;
CloseStream(out); QUIT;
