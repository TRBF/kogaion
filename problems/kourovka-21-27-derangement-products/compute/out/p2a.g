Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/permrep.g");
OUT := "/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/out/p2a.txt";
PrintTo(OUT, "");
Atl := function(nm, maxdeg)
  local r, P, out;
  for r in AllAtlasGeneratingSetInfos(nm, IsPermGroup, true) do
    if r.p > maxdeg then continue; fi;
    P := AtlasGroup(r);
    out := OutputTextFile(OUT, true); SetPrintFormattingStatus(out, false);
    AnalysePerm(nm, P, Concatenation(nm, " atlasrep", String(r.repnr), " (", r.identifier[1], ")"), out);
    CloseStream(out);
  od;
end;
Lin := function(nm, n, q)
  local P, out;
  P := Action(SL(n,q), NormedRowVectors(GF(q)^n), OnLines);
  out := OutputTextFile(OUT, true); SetPrintFormattingStatus(out, false);
  AnalysePerm(nm, P, Concatenation(nm, " on points of PG(", String(n-1), ",", String(q), ") [P1]"), out);
  CloseStream(out);
end;
Lin("L4(4)",4,4); Lin("L4(5)",4,5); Lin("L5(3)",5,3); Lin("L8(2)",8,2); Lin("L4(9)",4,9);
out := OutputTextFile(OUT, true); AppendTo(out, "DONE\n"); CloseStream(out);
QUIT;
