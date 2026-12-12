import BrLaw.Historico

namespace BrLaw.Regras

/-! ## Anterioridade e irretroatividade tributária (CF/88 art. 150, III, a/b/c, § 1º; CTN art. 104) -/

/-- Espécie tributária municipal relevante para as exceções constitucionais do art. 150, § 1º. -/
inductive EspecieTributo where
  | iptuBaseCalculo
  | iptuAliquota
  | issqn
  | itbi
  | taxa
  | contribuicao
deriving Repr, DecidableEq

/-- Data gregoriana estruturada para regras tributárias temporais. -/
structure Data where
  ano : Nat
  mes : Nat
  dia : Nat
deriving Repr, DecidableEq

/-- `true` se `d` é uma data válida no calendário gregoriano (com `ano > 0`). -/
def Data.valida (d : Data) : Bool :=
  d.ano > 0 && BrLaw.Texto.dataValida d.dia d.mes d.ano

/-- Converte `Data` para `Dia` (`aaaammdd`). -/
def Data.paraDia (d : Data) : Dia :=
  d.ano * 10000 + d.mes * 100 + d.dia

/-- Converte `Dia` (`aaaammdd`) para `Data` quando válida. -/
def Data.deDia? (d : Dia) : Option Data :=
  if BrLaw.dataValidaDia d then
    some { ano := d / 10000, mes := (d / 100) % 100, dia := d % 100 }
  else
    none

instance : LT Data where
  lt a b := a.paraDia < b.paraDia

instance : LE Data where
  le a b := a.paraDia ≤ b.paraDia

instance (a b : Data) : Decidable (a < b) :=
  inferInstanceAs (Decidable (a.paraDia < b.paraDia))

instance (a b : Data) : Decidable (a ≤ b) :=
  inferInstanceAs (Decidable (a.paraDia ≤ b.paraDia))

private def diasAntesDoMes (mes ano : Nat) : Nat :=
  let bi := if BrLaw.Texto.bissexto ano then 1 else 0
  match mes with
  | 1 => 0
  | 2 => 31
  | 3 => 59 + bi
  | 4 => 90 + bi
  | 5 => 120 + bi
  | 6 => 151 + bi
  | 7 => 181 + bi
  | 8 => 212 + bi
  | 9 => 243 + bi
  | 10 => 273 + bi
  | 11 => 304 + bi
  | 12 => 334 + bi
  | _ => 0

/-- Número de dias desde a época gregoriana proleptica (`0001-01-01`). -/
def diasDesdeEpoca (d : Data) : Nat :=
  let y := d.ano - 1
  let diasAnos := y * 365 + y / 4 - y / 100 + y / 400
  diasAnos + diasAntesDoMes d.mes d.ano + d.dia

/-- Dias corridos entre `inicio` e `fim` (`0` quando `fim ≤ inicio`). -/
def diasEntre (inicio fim : Data) : Nat :=
  diasDesdeEpoca fim - diasDesdeEpoca inicio

/-- Data de promulgação da Constituição Federal de 1988 (05/10/1988). -/
def inicioConstituicao1988 : Data := Data.mk 1988 10 5

/-- Data de entrada em vigor da EC 42/2003 (19/12/2003), que introduziu a noventena
    no art. 150, III, `c` da CF/88. -/
def inicioNoventenaEC42 : Data := Data.mk 2003 12 19

/-- Norma tributária municipal analisada sob o art. 150, III, da CF/88. -/
structure NormaTributaria where
  publicacao : Data
  efeitos : Data
  especie : EspecieTributo
  oneraContribuinte : Bool
deriving Repr, DecidableEq

/-- CF/88 art. 150, III, `a`: vedação à cobrança com efeitos anteriores à publicação. -/
def violaIrretroatividade (n : NormaTributaria) : Prop :=
  n.oneraContribuinte = true ∧
  n.publicacao.valida = true ∧
  n.efeitos.valida = true ∧
  n.efeitos < n.publicacao

instance (n : NormaTributaria) : Decidable (violaIrretroatividade n) := by
  unfold violaIrretroatividade
  infer_instance

/-- CF/88 art. 150, III, `b`: anterioridade de exercício financeiro (efeitos no mesmo ano ou anterior). -/
def violaAnterioridadeAnual (n : NormaTributaria) : Prop :=
  n.oneraContribuinte = true ∧
  n.publicacao.valida = true ∧
  n.efeitos.valida = true ∧
  n.efeitos.ano ≤ n.publicacao.ano

instance (n : NormaTributaria) : Decidable (violaAnterioridadeAnual n) := by
  unfold violaAnterioridadeAnual
  infer_instance

/-- CF/88 art. 150, III, `c` e § 1º (EC 42/2003): anterioridade nonagesimal de 90 dias,
    excetuada a fixação da base de cálculo do IPTU (Planta Genérica de Valores). -/
def violaNoventena (n : NormaTributaria) : Prop :=
  n.oneraContribuinte = true ∧
  n.publicacao.valida = true ∧
  n.efeitos.valida = true ∧
  n.especie ≠ .iptuBaseCalculo ∧
  inicioNoventenaEC42 ≤ n.publicacao ∧
  diasEntre n.publicacao n.efeitos < 90

instance (n : NormaTributaria) : Decidable (violaNoventena n) := by
  unfold violaNoventena
  infer_instance

/-- Violação a qualquer das garantias do art. 150, III, `a`, `b` ou `c` da CF/88. -/
def violaAnterioridadeOuIrretroatividade (n : NormaTributaria) : Prop :=
  violaIrretroatividade n ∨ violaAnterioridadeAnual n ∨ violaNoventena n

instance (n : NormaTributaria) : Decidable (violaAnterioridadeOuIrretroatividade n) := by
  unfold violaAnterioridadeOuIrretroatividade
  infer_instance

end BrLaw.Regras
