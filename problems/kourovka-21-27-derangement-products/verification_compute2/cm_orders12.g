# Print stored orders of ClassicalMaximalsGeneric output (whichever ClassicalMaximals version is loaded).
SetPrintFormattingStatus("*stdout*", false);
LoadPackage("classicalmaximals");
Print("CMVERSION ", InstalledPackageVersion("classicalmaximals"), " loaded from ", PackageInfo("classicalmaximals")[1].InstallationPath, "\n");
for a in [ ["S",4,7],["S",4,8],["S",4,9],["U",4,4],["U",4,5],["L",4,4],["L",4,5],["L",4,9],["L",5,3],["U",5,3],["U",5,4],
           ["S",6,4],["S",6,5],["O",7,5],["O-",8,3],["O",9,3],["O+",10,2],["O-",10,2],["O-",12,2],["O+",12,2],["U",7,2],["L",8,2],["S",10,2],["S",8,3],
           ["O-",8,2],["O+",8,3],["O",7,3],["U",4,3],["U",5,2],["U",6,2] ] do
  l := ClassicalMaximalsGeneric(a[1], a[2], a[3]);
  o := List(l, Size); Sort(o);
  Print("ORD ", a[1], a[2], "(", a[3], ") n=", Length(l), " ", o, "\n");
od;
QUIT;
