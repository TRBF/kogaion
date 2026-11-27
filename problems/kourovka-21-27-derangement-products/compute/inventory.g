names := AllCharacterTableNames(IsSimple, true, IsDuplicateTable, false);;
Print(Length(names), "\n");
for n in names do
  t := CharacterTable(n);
  if IsAbelian(t) then continue; fi;
  m := HasMaxes(t);
  Print(n, " | ", Size(t), " | ", NrConjugacyClasses(t), " | maxes=", m, "\n");
od;
QUIT;
