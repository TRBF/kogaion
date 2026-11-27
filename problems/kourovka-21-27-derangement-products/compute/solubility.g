# For each (G, H in Maxes(G)) of phase 1, record whether H is soluble (BF Thm D(ii) covers soluble H).
names := ["U4(2)","S4(4)","S6(2)","U4(3)","G2(3)","S4(5)","L4(3)","L5(2)","U5(2)","2F4(2)'","O8+(2)","O8-(2)","3D4(2)","G2(4)","O7(3)","S6(3)","G2(5)","U6(2)","L6(2)","S8(2)","O8+(3)","L7(2)","F4(2)"];
out := OutputTextFile("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/out/solubility_phase1.txt", false);
SetPrintFormattingStatus(out, false);
for n in names do
  t := CharacterTable(n);
  for h in Maxes(t) do
    AppendTo(out, n, " | ", h, " | soluble=", IsSolvableCharacterTable(CharacterTable(h)), "\n");
  od;
od;
CloseStream(out);
QUIT;
