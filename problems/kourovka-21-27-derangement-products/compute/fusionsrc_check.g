# Independent cross-check of phase-3 permutation characters: for groups without ctbllib Maxes,
# use whatever subgroup tables have stored fusions into G (NamesOfFusionSources) and print
# (index, delta) of 1_H^G, to be compared with the phase-3 (ClassicalMaximals) results.
out := OutputTextFile("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute/out/fusionsrc_check.txt", false);
SetPrintFormattingStatus(out, false);
for n in ["S4(7)","U4(4)","L4(5)","U4(5)","U5(3)","O8-(3)","O10+(2)","O10-(2)","U5(4)","O7(5)","S6(5)","L8(2)"] do
  t := CharacterTable(n);
  for s in NamesOfFusionSources(t) do
    h := CharacterTable(s);
    if h = fail or Size(h) >= Size(t) or GetFusionMap(h, t) = fail then continue; fi;
    pi := ValuesOfClassFunction(Induced(h, t, [TrivialCharacter(h)])[1]);
    D := Filtered([1..Length(pi)], i -> pi[i] = 0);
    AppendTo(out, n, " | ", s, " | index=", Size(t)/Size(h), " delta=", Sum(SizesConjugacyClasses(t){D})/Size(t), "\n");
  od;
od;
CloseStream(out);
QUIT;
