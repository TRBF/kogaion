Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/classical.g");
out := OutputTextFile("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/out/c4.txt", false);
SetPrintFormattingStatus(out, false);
ClassicalRun("S",6,4,"S6(4)",out,fail); ClassicalRun("O-",8,3,"O8-(3)",out,fail); ClassicalRun("O",7,5,"O7(5)",out,fail);
AppendTo(out, "DONE\n");
CloseStream(out);
QUIT;
