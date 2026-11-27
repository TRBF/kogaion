Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/classical.g"); Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/minusfix.g");
out := OutputTextFile("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/out/c9b.txt", false);
SetPrintFormattingStatus(out, false);
L := ClassicalMaximalsGeneric("O+",8,3); ClassicalRun("O+",8,3,"O8+(3)",out,L{[5..Length(L)]});
AppendTo(out, "DONE\n");
CloseStream(out);
QUIT;
