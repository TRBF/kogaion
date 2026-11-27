Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/classical.g");
out := OutputTextFile("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/out/c3.txt", false);
SetPrintFormattingStatus(out, false);
ClassicalRun("L",5,3,"L5(3)",out,fail); ClassicalRun("U",5,3,"U5(3)",out,fail); ClassicalRun("L",4,9,"L4(9)",out,fail);
AppendTo(out, "DONE\n");
CloseStream(out);
QUIT;
