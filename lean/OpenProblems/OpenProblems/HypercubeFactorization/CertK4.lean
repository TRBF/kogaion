import OpenProblems.HypercubeFactorization.Data4
import OpenProblems.HypercubeFactorization.Construction

/-! Kernel-checked (`decide +kernel`, no `native_decide`) certificate for `d = 4`. -/

namespace HypercubeFactorization

set_option maxRecDepth 1000000
set_option maxHeartbeats 0

theorem global4 : checkGlobal data4 = true := by decide +kernel

theorem chunk4_0 : checkRange data4 0 4 = true := by decide +kernel

theorem all4 : checkRange data4 0 4 = true := (checkRange_append (checkRange_zero data4) chunk4_0)

/-- `Q_4` has a 1-factorization in which every union of 3 distinct factors is connected (kernel-checked). -/
theorem goodR4 : GoodR 4 3 := goodR_of_checkRange global4 all4

end HypercubeFactorization
