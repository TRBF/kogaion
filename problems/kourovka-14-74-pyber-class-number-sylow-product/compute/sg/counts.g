out := OutputTextFile("counts.txt", false);; SetPrintFormattingStatus(out,false);
for n in [2..2000] do if n<>1024 then AppendTo(out, n, " ", NrSmallGroups(n), " ", IsPrimePowerInt(n), "\n"); fi; od;
CloseStream(out); QUIT;
