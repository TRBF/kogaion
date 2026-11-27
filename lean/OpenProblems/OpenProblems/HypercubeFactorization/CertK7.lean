import OpenProblems.HypercubeFactorization.Data7
import OpenProblems.HypercubeFactorization.Construction

/-! Kernel-checked (`decide +kernel`, no `native_decide`) certificate for `d = 7`. -/

namespace HypercubeFactorization

set_option maxRecDepth 1000000
set_option maxHeartbeats 0

theorem global7 : checkGlobal data7 = true := by decide +kernel

theorem chunk7_0 : checkRange data7 0 7 = true := by decide +kernel

theorem all7 : checkRange data7 0 7 = true := (checkRange_append (checkRange_zero data7) chunk7_0)

/-- `Q_7` has a 1-factorization in which every union of 3 distinct factors is connected (kernel-checked). -/
theorem goodR7 : GoodR 7 3 := goodR_of_checkRange global7 all7

end HypercubeFactorization
