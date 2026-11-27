Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/classical.g"); Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/minusfix.g");
out := OutputTextFile("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/out/cx.txt", false);
SetPrintFormattingStatus(out, false);
ClassicalRun("O-",8,3,"O8-(3)",out,MinusTypeMissing(8,3)); ClassicalRun("O-",10,2,"O10-(2)",out,MinusTypeMissing(10,2));
AppendTo(out, "DONE\n");
CloseStream(out);
QUIT;
