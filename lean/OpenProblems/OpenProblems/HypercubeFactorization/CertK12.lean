import OpenProblems.HypercubeFactorization.Data12
import OpenProblems.HypercubeFactorization.Construction

/-! Kernel-checked (`decide +kernel`, no `native_decide`) certificate for `d = 12`. -/

namespace HypercubeFactorization

set_option maxRecDepth 1000000
set_option maxHeartbeats 0

theorem global12 : checkGlobal data12 = true := by decide +kernel

theorem chunk12_0 : checkRange data12 0 9 = true := by decide +kernel
theorem chunk12_1 : checkRange data12 9 2 = true := by decide +kernel
theorem chunk12_2 : checkRange data12 11 1 = true := by decide +kernel

theorem all12 : checkRange data12 0 12 = true := (checkRange_append (checkRange_append (checkRange_append (checkRange_zero data12) chunk12_0) chunk12_1) chunk12_2)

/-- `Q_12` has a 1-factorization in which every union of 3 distinct factors is connected (kernel-checked). -/
theorem goodR12 : GoodR 12 3 := goodR_of_checkRange global12 all12

end HypercubeFactorization
