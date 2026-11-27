Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/classical.g");
out := OutputTextFile("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/out/c2.txt", false);
SetPrintFormattingStatus(out, false);
ClassicalRun("U",4,4,"U4(4)",out,fail); ClassicalRun("L",4,4,"L4(4)",out,fail); ClassicalRun("S",4,9,"S4(9)",out,fail); ClassicalRun("L",4,5,"L4(5)",out,fail);
AppendTo(out, "DONE\n");
CloseStream(out);
QUIT;
