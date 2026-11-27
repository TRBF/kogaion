import OpenProblems.HypercubeFactorization.Data11
import OpenProblems.HypercubeFactorization.Construction

/-! Kernel-checked (`decide +kernel`, no `native_decide`) certificate for `d = 11`. -/

namespace HypercubeFactorization

set_option maxRecDepth 1000000
set_option maxHeartbeats 0

theorem global11 : checkGlobal data11 = true := by decide +kernel

theorem chunk11_0 : checkRange data11 0 9 = true := by decide +kernel
theorem chunk11_1 : checkRange data11 9 2 = true := by decide +kernel

theorem all11 : checkRange data11 0 11 = true := (checkRange_append (checkRange_append (checkRange_zero data11) chunk11_0) chunk11_1)

/-- `Q_11` has a 1-factorization in which every union of 3 distinct factors is connected (kernel-checked). -/
theorem goodR11 : GoodR 11 3 := goodR_of_checkRange global11 all11

end HypercubeFactorization
