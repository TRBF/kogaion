Print("GAP ", GAPInfo.Version, "\n");
for p in ["smallgrp","transgrp","primgrp","ctbllib","atlasrep","polycyclic","anupq","io","grape","digraphs","browse","autpgrp","sophus","nq","factint","gapdoc"] do
  Print(p, ": ", LoadPackage(p), " ", InstalledPackageVersion(p), "\n");
od;
Print("NumberSmallGroups(256) = ", NumberSmallGroups(256), "\n");
Print("NrTransitiveGroups(12) = ", NrTransitiveGroups(12), "\n");
Print("NrPrimitiveGroups(100) = ", NrPrimitiveGroups(100), "\n");
t := CharacterTable("M11"); Print(t, " degrees ", CharacterDegrees(t), "\n");
G := Pq(FreeGroup(2): Prime:=2, ClassBound:=3); Print("Pq(F2,p=2,c=3): order ", Size(G), " id? ", "\n");
Print("2-gen class-3 2-quotient size = ", Size(G), " = 2^", Log(Size(G),2), "\n");
QUIT;
