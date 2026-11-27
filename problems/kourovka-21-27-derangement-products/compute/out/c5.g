Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/classical.g");
out := OutputTextFile("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/out/c5.txt", false);
SetPrintFormattingStatus(out, false);
ClassicalRun("O+",10,2,"O10+(2)",out,fail); ClassicalRun("O-",10,2,"O10-(2)",out,fail); ClassicalRun("S",6,5,"S6(5)",out,fail);
AppendTo(out, "DONE\n");
CloseStream(out);
QUIT;
