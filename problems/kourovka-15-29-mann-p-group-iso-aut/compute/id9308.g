for i in [9308..9310] do G:=SmallGroup(2187,i); Print(i," ",IsAbelian(G)," ",AbelianInvariants(G)," |Z|=",Size(Centre(G))," |G'|=",Size(DerivedSubgroup(G))," exp=",Exponent(G)," rank=",RankPGroup(G),"\n"); od;
QUIT;
