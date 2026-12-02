LoadPackage("json");
Read("V3_lib.g");
Reset(GlobalMersenneTwister, 20261202);
SetAssertionLevel(0);
G := Image(IsomorphismPermGroup(PSL(2,31)));; G := Group(SmallGeneratingSet(G));;
RunGroup("L2(31)", G, [40,48,62,80,120], "V3_L2_31.json");
G := Image(IsomorphismPermGroup(PSL(2,37)));; G := Group(SmallGeneratingSet(G));;
RunGroup("L2(37)", G, [57,148], "V3_L2_37.json");
QUIT;
