/-!
# BrLaw.Quorum: regras formais de quórum legislativo

Formaliza os limiares de maioria absoluta e dois terços sobre o número total de membros
da casa legislativa (`membros : Nat`) e avalia registros de votação separadamente da regra:

* **Maioria absoluta**: `membros / 2 + 1` (primeiro inteiro estritamente maior que `membros / 2`).
* **Dois terços**: `(2 * membros + 2) / 3` (menor inteiro `k` tal que `3 * k ≥ 2 * membros`).
* **Composição (`membros : Option Nat`)**: ausência (`none`) resulta em `.desconhecido`;
  composição explicitamente nula (`some 0`) resulta em `.dadosInvalidos`.
* **Votos válidos e abstenções**: `votosValidos = sim + nao`. Abstenções contam no total de
  votos registrados (`totalRegistrado = sim + nao + abstencoes`), que não pode exceder o total
  de membros, mas não contam como votos válidos nem reduzem o denominador do quórum.
* **Registro ausente (`none`)**: sempre resulta em `.desconhecido`, nunca em `.insuficiente`.
* **Estratégia de prova**: teoremas simbólicos gerais sobre `Nat` arbitrário usam `omega` da
  stdlib (exceção intencional à regra de `decide +kernel`, reservada a exemplos e achados concretos).
-/
namespace BrLaw.Quorum

/-- Regra de quórum qualificado aplicável a uma deliberação legislativa. -/
inductive RegraQuorum where
  | maioriaAbsoluta
  | doisTercos
deriving Repr, DecidableEq

/-- Contagem registrada de uma única votação (sem somar turnos distintos). -/
structure RegistroVotacao where
  sim : Nat
  nao : Nat
  abstencoes : Nat := 0
deriving Repr, DecidableEq

/-- Votos válidos considerados na votação (`sim + nao`, excluindo abstenções). -/
def RegistroVotacao.votosValidos (v : RegistroVotacao) : Nat :=
  v.sim + v.nao

/-- Total de manifestações registradas (`sim + nao + abstencoes`). -/
def RegistroVotacao.totalRegistrado (v : RegistroVotacao) : Nat :=
  v.sim + v.nao + v.abstencoes

/-- Resultado da verificação de quórum. -/
inductive ResultadoQuorum where
  | atingiu
  | insuficiente
  | desconhecido
  | dadosInvalidos
deriving Repr, DecidableEq

/-- Limiar mínimo de votos favoráveis exigido pela regra para `membros` integrantes. -/
def limiar (regra : RegraQuorum) (membros : Nat) : Nat :=
  match regra with
  | .maioriaAbsoluta => membros / 2 + 1
  | .doisTercos => (2 * membros + 2) / 3

/-- Avalia uma votação opcional contra regra e composição fornecidas separadamente. -/
def avaliar (regra : RegraQuorum) (membros : Option Nat) (registro : Option RegistroVotacao) :
    ResultadoQuorum :=
  match membros with
  | none => .desconhecido
  | some n =>
    if n = 0 then .dadosInvalidos
    else
      match registro with
      | none => .desconhecido
      | some v =>
        if v.totalRegistrado > n then .dadosInvalidos
        else if limiar regra n ≤ v.sim then .atingiu
        else .insuficiente

/-- Variante com regra também opcional: ausência de regra resulta em `.desconhecido`
    (salvo composição explicitamente nula, que permanece `.dadosInvalidos`). -/
def avaliarOpcional (regra : Option RegraQuorum) (membros : Option Nat)
    (registro : Option RegistroVotacao) : ResultadoQuorum :=
  match regra with
  | none =>
    match membros with
    | some 0 => .dadosInvalidos
    | _ => .desconhecido
  | some r => avaliar r membros registro

/-! ## Teoremas de caracterização dos limiares -/

theorem limiar_maioriaAbsoluta_iff (n sim : Nat) :
    limiar .maioriaAbsoluta n ≤ sim ↔ n < 2 * sim := by
  simp [limiar]
  omega

theorem limiar_doisTercos_iff (n sim : Nat) :
    limiar .doisTercos n ≤ sim ↔ 2 * n ≤ 3 * sim := by
  simp [limiar]
  omega

theorem limiar_pos (regra : RegraQuorum) {n : Nat} (hn : 0 < n) :
    1 ≤ limiar regra n := by
  cases regra <;> simp [limiar] <;> omega

theorem limiar_le_membros (regra : RegraQuorum) {n : Nat} (hn : 0 < n) :
    limiar regra n ≤ n := by
  cases regra <;> simp [limiar] <;> omega

theorem limiar_maioriaAbsoluta_le_doisTercos {n : Nat} (hn : 0 < n) :
    limiar .maioriaAbsoluta n ≤ limiar .doisTercos n := by
  simp [limiar]
  omega

/-! ## Propriedades de votos válidos, avaliação, minimalidade, suficiência e monotonicidade -/

theorem votosValidos_le_totalRegistrado (v : RegistroVotacao) :
    v.votosValidos ≤ v.totalRegistrado := by
  unfold RegistroVotacao.votosValidos RegistroVotacao.totalRegistrado
  omega

theorem avaliar_none_membros (regra : RegraQuorum) (registro : Option RegistroVotacao) :
    avaliar regra none registro = .desconhecido := rfl

theorem avaliar_zero_membros (regra : RegraQuorum) (registro : Option RegistroVotacao) :
    avaliar regra (some 0) registro = .dadosInvalidos := by
  simp [avaliar]

theorem avaliar_none_registro (regra : RegraQuorum) {n : Nat} (hn : 0 < n) :
    avaliar regra (some n) none = .desconhecido := by
  have h0 : n ≠ 0 := by omega
  unfold avaliar
  simp [h0]

theorem avaliar_total_excede_membros (regra : RegraQuorum) {n : Nat} {v : RegistroVotacao}
    (h : v.totalRegistrado > n) :
    avaliar regra (some n) (some v) = .dadosInvalidos := by
  unfold avaliar
  by_cases h0 : n = 0
  · simp [h0]
  · simp [h0, h]

theorem avaliar_atingiu_iff (regra : RegraQuorum) {n : Nat} {v : RegistroVotacao}
    (hn : 0 < n) (hv : v.totalRegistrado ≤ n) :
    avaliar regra (some n) (some v) = .atingiu ↔ limiar regra n ≤ v.sim := by
  have h0 : n ≠ 0 := by omega
  have hle : ¬ v.totalRegistrado > n := by omega
  unfold avaliar
  by_cases hs : limiar regra n ≤ v.sim
  · simp [h0, hle, hs]
  · simp [h0, hle, hs]

theorem avaliar_insuficiente_iff (regra : RegraQuorum) {n : Nat} {v : RegistroVotacao}
    (hn : 0 < n) (hv : v.totalRegistrado ≤ n) :
    avaliar regra (some n) (some v) = .insuficiente ↔ v.sim < limiar regra n := by
  have h0 : n ≠ 0 := by omega
  have hle : ¬ v.totalRegistrado > n := by omega
  unfold avaliar
  by_cases hs : limiar regra n ≤ v.sim
  · have hlt : ¬ v.sim < limiar regra n := by omega
    simp [h0, hle, hs, hlt]
  · have hlt : v.sim < limiar regra n := by omega
    simp [h0, hle, hs, hlt]

/-- Suficiência do limiar: atingir exatamente `limiar regra n` votos favoráveis satisfaz o quórum. -/
theorem limiar_suficiente (regra : RegraQuorum) {n : Nat} (hn : 0 < n) :
    avaliar regra (some n) (some ⟨limiar regra n, 0, 0⟩) = .atingiu := by
  have hle : limiar regra n ≤ n := limiar_le_membros regra hn
  have htot : (RegistroVotacao.mk (limiar regra n) 0 0).totalRegistrado ≤ n := by
    unfold RegistroVotacao.totalRegistrado
    omega
  exact (avaliar_atingiu_iff regra hn htot).2 (Nat.le_refl _)

/-- Minimalidade do limiar: um voto abaixo de `limiar regra n` é insuficiente. -/
theorem limiar_minimo (regra : RegraQuorum) {n : Nat} (hn : 0 < n) :
    avaliar regra (some n) (some ⟨limiar regra n - 1, 0, 0⟩) = .insuficiente := by
  have hpos : 1 ≤ limiar regra n := limiar_pos regra hn
  have hle : limiar regra n ≤ n := limiar_le_membros regra hn
  have htot : (RegistroVotacao.mk (limiar regra n - 1) 0 0).totalRegistrado ≤ n := by
    unfold RegistroVotacao.totalRegistrado
    omega
  have hlt : limiar regra n - 1 < limiar regra n := by omega
  exact (avaliar_insuficiente_iff regra hn htot).2 hlt

/-- Monotonicidade nos votos favoráveis: aumentar `sim` dentro da composição preserva `.atingiu`. -/
theorem avaliar_mono_sim {regra : RegraQuorum} {n : Nat} {v₁ v₂ : RegistroVotacao}
    (h_ok : avaliar regra (some n) (some v₁) = .atingiu)
    (h_valid : v₂.totalRegistrado ≤ n)
    (h_sim : v₁.sim ≤ v₂.sim) :
    avaliar regra (some n) (some v₂) = .atingiu := by
  unfold avaliar at h_ok ⊢
  by_cases hn : n = 0
  · simp [hn] at h_ok
  · simp [hn] at h_ok ⊢
    by_cases ht1 : v₁.totalRegistrado > n
    · simp [ht1] at h_ok
    · simp [ht1] at h_ok
      by_cases hs1 : limiar regra n ≤ v₁.sim
      · have h_not_gt : ¬ v₂.totalRegistrado > n := by omega
        have h_ge2 : limiar regra n ≤ v₂.sim := by omega
        simp [h_not_gt, h_ge2]
      · simp [hs1] at h_ok

end BrLaw.Quorum
