for N in [128, 256] do
  ids := IdsOfAllSmallGroups(N, PClassPGroup, 2);
  out := OutputTextFile(Concatenation("pclass2_", String(N), ".txt"), false);
  SetPrintFormattingStatus(out, false);
  for x in ids do AppendTo(out, x[2], "\n"); od;
  CloseStream(out);
  Print(N, " ", Length(ids), "\n");
od;
QUIT;
