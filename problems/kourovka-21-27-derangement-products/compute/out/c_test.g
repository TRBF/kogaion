Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/classical.g");
out := OutputTextFile("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/out/c_test.txt", false);
SetPrintFormattingStatus(out, false);
ClassicalRun("U", 4, 2, "U4(2)", out, fail);
ClassicalRun("S", 4, 3, "U4(2)", out, fail);
ClassicalRun("L", 3, 3, "L3(3)", out, fail);
CloseStream(out);
QUIT;
