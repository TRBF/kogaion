out := OutputTextFile("groups_tables.txt", false);
SetPrintFormattingStatus(out, false);
for n in [8..32] do
  for i in [1..NrSmallGroups(n)] do
    G := SmallGroup(n,i);
    if IsCyclic(G) then continue; fi;
    els := AsSSortedList(G);
    T := List(els, a -> List(els, b -> Position(els, a*b)));
    PrintTo(out, "");
    AppendTo(out, n, " ", i, " ", T, "\n");
  od;
od;
CloseStream(out);
QUIT;
