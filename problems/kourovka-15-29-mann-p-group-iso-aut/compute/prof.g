t:=Runtime(); for i in [6300000..6300299] do G:=SmallGroup(512,i); od; Print("load ", Runtime()-t, "\n");
t:=Runtime(); for i in [6300000..6300299] do G:=SmallGroup(512,i); cz:=Centre(G); od; Print("load+Z ", Runtime()-t, "\n");
t:=Runtime(); for i in [6300000..6300299] do G:=SmallGroup(512,i); cz:=Centre(G); fr:=FrattiniSubgroup(G); ii:=Intersection(cz,fr); od; Print("load+Z+F ", Runtime()-t, "\n");
t:=Runtime(); for i in [6300000..6300299] do G:=SmallGroup(512,i); u:=UpperCentralSeries(G); od; Print("load+UCS ", Runtime()-t, "\n");
t:=Runtime(); for i in [6300000..6300299] do G:=SmallGroup(512,i); u:=AbelianInvariants(G); od; Print("load+AbInv ", Runtime()-t, "\n");
QUIT;
