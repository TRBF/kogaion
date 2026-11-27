import OpenProblems.HypercubeFactorization.Data10
import OpenProblems.HypercubeFactorization.Construction

/-! Kernel-checked (`decide +kernel`, no `native_decide`) certificate for `d = 10`. -/

namespace HypercubeFactorization

set_option maxRecDepth 1000000
set_option maxHeartbeats 0

theorem global10 : checkGlobal data10 = true := by decide +kernel

theorem chunk10_0 : checkRange data10 0 10 = true := by decide +kernel

theorem all10 : checkRange data10 0 10 = true := (checkRange_append (checkRange_zero data10) chunk10_0)

/-- `Q_10` has a 1-factorization in which every union of 3 distinct factors is connected (kernel-checked). -/
theorem goodR10 : GoodR 10 3 := goodR_of_checkRange global10 all10

end HypercubeFactorization
