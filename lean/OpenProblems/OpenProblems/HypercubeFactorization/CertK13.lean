import OpenProblems.HypercubeFactorization.Data13
import OpenProblems.HypercubeFactorization.Construction

/-! Kernel-checked (`decide +kernel`, no `native_decide`) certificate for `d = 13`. -/

namespace HypercubeFactorization

set_option maxRecDepth 1000000
set_option maxHeartbeats 0

theorem global13 : checkGlobal data13 = true := by decide +kernel

theorem chunk13_0 : checkRange data13 0 9 = true := by decide +kernel
theorem chunk13_1 : checkRange data13 9 2 = true := by decide +kernel
theorem chunk13_2 : checkRange data13 11 1 = true := by decide +kernel
theorem chunk13_3 : allR (checkPair data13 12) 0 12 = true := by decide +kernel

theorem all13 : checkRange data13 0 13 = true := (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_zero data13) chunk13_0) chunk13_1) chunk13_2) (checkRange_one (D := data13) (s3 := 12) chunk13_3))

/-- `Q_13` has a 1-factorization in which every union of 3 distinct factors is connected (kernel-checked). -/
theorem goodR13 : GoodR 13 3 := goodR_of_checkRange global13 all13

end HypercubeFactorization
