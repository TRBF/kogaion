Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/classical.g"); Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/minusfix.g");
out := OutputTextFile("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/out/c7b.txt", false);
SetPrintFormattingStatus(out, false);
L := ClassicalMaximalsGeneric("S",10,2); ClassicalRun("S",10,2,"S10(2)",out,L{[9,10]}); ClassicalRun("O-",12,2,"O12-(2)",out,Concatenation(ClassicalMaximalsGeneric("O-",12,2), MinusTypeMissing(12,2))); ClassicalRun("O+",12,2,"O12+(2)",out,fail);
AppendTo(out, "DONE\n");
CloseStream(out);
QUIT;
