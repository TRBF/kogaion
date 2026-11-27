Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/permrep.g");
out := OutputTextFile("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/out/p2_test.txt", false);
SetPrintFormattingStatus(out, false);
for r in AllAtlasGeneratingSetInfos("U4(2)", IsPermGroup, true) do
  P := AtlasGroup(r); AnalysePerm("U4(2)", P, Concatenation("U4(2) atlas rep ", String(r.repnr)), out);
od;
P := Action(SL(3,3), NormedRowVectors(GF(3)^3), OnLines);
AnalysePerm("L3(3)", P, "L3(3) points", out);
CloseStream(out);
QUIT;
