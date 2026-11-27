import OpenProblems.HypercubeFactorization.Data3
import OpenProblems.HypercubeFactorization.Construction

/-! Kernel-checked (`decide +kernel`, no `native_decide`) certificate for `d = 3`. -/

namespace HypercubeFactorization

set_option maxRecDepth 1000000
set_option maxHeartbeats 0

theorem global3 : checkGlobal data3 = true := by decide +kernel

theorem chunk3_0 : checkRange data3 0 3 = true := by decide +kernel

theorem all3 : checkRange data3 0 3 = true := (checkRange_append (checkRange_zero data3) chunk3_0)

/-- `Q_3` has a 1-factorization in which every union of 3 distinct factors is connected (kernel-checked). -/
theorem goodR3 : GoodR 3 3 := goodR_of_checkRange global3 all3

end HypercubeFactorization
