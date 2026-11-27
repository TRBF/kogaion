import OpenProblems.HypercubeFactorization.Data6
import OpenProblems.HypercubeFactorization.Construction

/-! Kernel-checked (`decide +kernel`, no `native_decide`) certificate for `d = 6`. -/

namespace HypercubeFactorization

set_option maxRecDepth 1000000
set_option maxHeartbeats 0

theorem global6 : checkGlobal data6 = true := by decide +kernel

theorem chunk6_0 : checkRange data6 0 6 = true := by decide +kernel

theorem all6 : checkRange data6 0 6 = true := (checkRange_append (checkRange_zero data6) chunk6_0)

/-- `Q_6` has a 1-factorization in which every union of 3 distinct factors is connected (kernel-checked). -/
theorem goodR6 : GoodR 6 3 := goodR_of_checkRange global6 all6

end HypercubeFactorization
