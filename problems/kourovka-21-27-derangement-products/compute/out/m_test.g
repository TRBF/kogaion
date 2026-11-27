Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/classical.g");
Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/minusfix.g");
out := OutputTextFile("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/out/m_test.txt", false);
SetPrintFormattingStatus(out, false);
for a in [[8,2],[8,3],[10,2],[12,2]] do Print(a, List(MinusTypeMissing(a[1],a[2]), Size), "\n"); od;
ClassicalRun("O-", 8, 2, "O8-(2)", out, MinusTypeMissing(8,2));
AppendTo(out, "DONE\n");
CloseStream(out);
QUIT;
