Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/classical.g");
out := OutputTextFile("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/out/c6.txt", false);
SetPrintFormattingStatus(out, false);
ClassicalRun("U",7,2,"U7(2)",out,fail); ClassicalRun("L",8,2,"L8(2)",out,fail); ClassicalRun("U",5,4,"U5(4)",out,fail);
AppendTo(out, "DONE\n");
CloseStream(out);
QUIT;
