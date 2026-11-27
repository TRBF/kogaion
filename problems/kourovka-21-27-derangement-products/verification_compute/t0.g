LoadPackage("atlasrep");; LoadPackage("ctbllib");; LoadPackage("classicalmaximals");;
Print(UserPreference("AtlasRep","AtlasRepAccessRemoteFiles"),"\n");
G := AtlasGroup("2F4(2)'");; Print(G=fail, "\n");
if G<>fail then Print(NrMovedPoints(G),"\n"); fi;
H := AtlasSubgroup("2F4(2)'", 5);; Print(H=fail,"\n"); if H<>fail then Print(Size(H),"\n"); fi;
Print(InstalledPackageVersion("classicalmaximals"),"\n");
Print(Filtered([1..NrPrimitiveGroups(2925)], i->Size(PrimitiveGroup(2925,i))=17971200),"\n");
QUIT;
