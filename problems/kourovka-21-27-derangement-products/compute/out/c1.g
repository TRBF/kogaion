Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/classical.g");
out := OutputTextFile("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/out/c1.txt", false);
SetPrintFormattingStatus(out, false);
ClassicalRun("S",4,7,"S4(7)",out,fail); ClassicalRun("S",4,8,"S4(8)",out,fail); ClassicalRun("U",4,5,"U4(5)",out,fail);
AppendTo(out, "DONE\n");
CloseStream(out);
QUIT;
