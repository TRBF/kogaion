Print(IsPackageMarkedForLoading("autpgrp","0"), "\n");
Print(List(Filtered(RecNames(GAPInfo.PackagesLoaded), x->true)), "\n");
QUIT;
