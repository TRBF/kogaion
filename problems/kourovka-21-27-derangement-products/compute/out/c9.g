Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/classical.g");
out := OutputTextFile("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/out/c9.txt", false);
SetPrintFormattingStatus(out, false);
for a in [["U",4,3,"U4(3)"],["S",4,4,"S4(4)"],["S",4,5,"S4(5)"],["S",6,2,"S6(2)"],["L",4,3,"L4(3)"],["L",5,2,"L5(2)"],["U",5,2,"U5(2)"],["L",3,4,"L3(4)"],["U",3,5,"U3(5)"],["O+",8,2,"O8+(2)"],["O-",8,2,"O8-(2)"],["O",7,3,"O7(3)"],["S",6,3,"S6(3)"],["U",6,2,"U6(2)"],["L",6,2,"L6(2)"],["S",8,2,"S8(2)"],["O+",8,3,"O8+(3)"]] do ClassicalRun(a[1],a[2],a[3],a[4],out,fail); od;
AppendTo(out, "DONE\n");
CloseStream(out);
QUIT;
