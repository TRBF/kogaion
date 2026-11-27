import OpenProblems.HypercubeFactorization.Data5
import OpenProblems.HypercubeFactorization.Construction

/-! Kernel-checked (`decide +kernel`, no `native_decide`) certificate for `d = 5`. -/

namespace HypercubeFactorization

set_option maxRecDepth 1000000
set_option maxHeartbeats 0

theorem global5 : checkGlobal data5 = true := by decide +kernel

theorem chunk5_0 : checkRange data5 0 5 = true := by decide +kernel

theorem all5 : checkRange data5 0 5 = true := (checkRange_append (checkRange_zero data5) chunk5_0)

/-- `Q_5` has a 1-factorization in which every union of 3 distinct factors is connected (kernel-checked). -/
theorem goodR5 : GoodR 5 3 := goodR_of_checkRange global5 all5

end HypercubeFactorization
