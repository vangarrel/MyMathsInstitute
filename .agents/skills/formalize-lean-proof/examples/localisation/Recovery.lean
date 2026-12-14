import Mathlib.Algebra.Module.LocalizedModule.Basic

/- Companion to Recovery.tex. Section 0 has no conjectural inputs.
   The fraction relation is used via Mathlib's localisation kernel lemma. -/
namespace Recovery

variable {R M : Type*} [CommRing R] [AddCommGroup M] [Module R M]
variable (S : Submonoid R)

/-- The definition of T in Section 0. -/
def T (x : M) : Prop := ∃ a ∈ S, a • x = 0

/-- Section 0, eq:fractions. -/
theorem zero_iff (x : M) : LocalizedModule.mkLinearMap S M x = 0 ↔ T S x := by
  rw [← LinearMap.mem_ker]
  exact LocalizedModule.mem_ker_mkLinearMap_iff

/-- thm:kernel. Membership in sM is written with a witness y. -/
theorem joint_kernel (s : S) (x : M) :
    (LocalizedModule.mkLinearMap S M x = 0 ∧ ∃ y : M, (s : R) • y = x) ↔
      ∃ y : M, T S y ∧ (s : R) • y = x := by
  rw [zero_iff]
  constructor
  · rintro ⟨⟨a, ha, h⟩, y, rfl⟩
    exact ⟨y, ⟨a * s, S.mul_mem ha s.property, by rw [mul_smul]; exact h⟩, rfl⟩
  · rintro ⟨y, ⟨a, ha, h⟩, rfl⟩
    exact ⟨⟨a, ha, by rw [smul_comm a, h, smul_zero]⟩, y, rfl⟩

/-- cor:recover. The torsion bound is an explicit hypothesis. -/
theorem recover (s : S) (h : ∀ y : M, T S y → (s : R) • y = 0)
    (x : M) (hloc : LocalizedModule.mkLinearMap S M x = 0)
    (hdiv : ∃ y : M, (s : R) • y = x) : x = 0 := by
  obtain ⟨y, hy, rfl⟩ := (joint_kernel S s x).mp ⟨hloc, hdiv⟩
  exact h y hy

end Recovery

#check @Recovery.T
#print axioms Recovery.T
#check @Recovery.zero_iff
#print axioms Recovery.zero_iff
#check @Recovery.joint_kernel
#print axioms Recovery.joint_kernel
#check @Recovery.recover
#print axioms Recovery.recover
