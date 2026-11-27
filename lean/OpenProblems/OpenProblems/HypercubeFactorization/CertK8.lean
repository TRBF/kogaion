import OpenProblems.HypercubeFactorization.Data8
import OpenProblems.HypercubeFactorization.Construction

/-! Kernel-checked (`decide +kernel`, no `native_decide`) certificate for `d = 8`. -/

namespace HypercubeFactorization

set_option maxRecDepth 1000000
set_option maxHeartbeats 0

theorem global8 : checkGlobal data8 = true := by decide +kernel

theorem chunk8_0 : checkRange data8 0 8 = true := by decide +kernel

theorem all8 : checkRange data8 0 8 = true := (checkRange_append (checkRange_zero data8) chunk8_0)

/-- `Q_8` has a 1-factorization in which every union of 3 distinct factors is connected (kernel-checked). -/
theorem goodR8 : GoodR 8 3 := goodR_of_checkRange global8 all8

end HypercubeFactorization
