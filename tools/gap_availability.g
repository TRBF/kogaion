names := SortedList(RecNames(GAPInfo.PackagesInfo));;
bad := [];;
for n in names do
  if TestPackageAvailability(n) = fail then Add(bad, n); fi;
od;
Print("packages: ", Length(names), "  unavailable: ", bad, "\n");
QUIT;
