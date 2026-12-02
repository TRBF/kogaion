Read("lib.g"); Read("libB.g");
SetPrintFormattingStatus("*stdout*", false);
RunGroup("U4(2)", Image(IsomorphismPermGroup(AtlasGroup("U4(2)"))), 3000, true);
RunGroup("2F4(2)'", AtlasGroup("2F4(2)'"), 3000, true);
RunGroup("L4(3)", Action(SL(4,3), NormedRowVectors(GF(3)^4), OnLines), 3000, true);
RunGroup("L5(2)", Action(SL(5,2), NormedRowVectors(GF(2)^5), OnLines), 3000, true);
QUIT;
