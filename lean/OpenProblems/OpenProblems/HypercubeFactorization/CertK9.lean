import OpenProblems.HypercubeFactorization.Data9
import OpenProblems.HypercubeFactorization.Construction

/-! Kernel-checked (`decide +kernel`, no `native_decide`) certificate for `d = 9`. -/

namespace HypercubeFactorization

set_option maxRecDepth 1000000
set_option maxHeartbeats 0

theorem global9 : checkGlobal data9 = true := by decide +kernel

theorem chunk9_0 : checkRange data9 0 9 = true := by decide +kernel

theorem all9 : checkRange data9 0 9 = true := (checkRange_append (checkRange_zero data9) chunk9_0)

/-- `Q_9` has a 1-factorization in which every union of 3 distinct factors is connected (kernel-checked). -/
theorem goodR9 : GoodR 9 3 := goodR_of_checkRange global9 all9

end HypercubeFactorization
