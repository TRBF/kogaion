Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/classical.g");
out := OutputTextFile("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/out/c7.txt", false);
SetPrintFormattingStatus(out, false);
ClassicalRun("S",10,2,"S10(2)",out,fail); ClassicalRun("O-",12,2,"O12-(2)",out,fail); ClassicalRun("O+",12,2,"O12+(2)",out,fail);
AppendTo(out, "DONE\n");
CloseStream(out);
QUIT;
