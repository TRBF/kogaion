Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/classical.g");
out := OutputTextFile("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/out/c8.txt", false);
SetPrintFormattingStatus(out, false);
ClassicalRun("S",8,3,"S8(3)",out,fail); ClassicalRun("O",9,3,"O9(3)",out,fail);
AppendTo(out, "DONE\n");
CloseStream(out);
QUIT;
