Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/permrep.g");
OUT := "/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/out/p2d.txt";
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
Atl("O8-(3)", 2000); Atl("U7(2)", 3000); Atl("S6(5)", 4000);
out := OutputTextFile(OUT, true); AppendTo(out, "DONE\n"); CloseStream(out);
QUIT;
