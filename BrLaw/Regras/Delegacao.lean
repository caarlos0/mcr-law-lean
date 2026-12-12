import BrLaw.Historico

namespace BrLaw.Regras

/-- Espécie normativa empregada para veicular a norma delegada. -/
inductive EspecieNormativa where
  | decreto
  | leiOrdinaria
  | leiComplementar
  | leiOrganica
deriving Repr, DecidableEq

/-- Matérias submetidas à reserva legal estrita (CF/88 art. 5º, II; art. 150, I e § 6º;
    CTN art. 97, II, V e VI; Súmula 160/STJ). -/
inductive MateriaReservaLegal where
  | fixacaoMultaSemFaixa
  | reducaoTributaria
  | atualizacaoTabelaIptuSemIndice
deriving Repr, DecidableEq

/-- Cláusula legal de delegação normativa avaliada sob a reserva legal estrita. -/
structure ClausulaDelegacao where
  materia : MateriaReservaLegal
  instrumento : EspecieNormativa
  possuiLimiteInflacaoOuFaixaLegal : Bool
deriving Repr, DecidableEq

/-- Viola a reserva legal estrita a delegação de matéria reservada a Decreto sem faixa legal
    (piso/teto) ou teto vinculado a índice oficial de correção monetária. -/
def violaReservaLegal (c : ClausulaDelegacao) : Prop :=
  c.instrumento = .decreto ∧ c.possuiLimiteInflacaoOuFaixaLegal = false

instance (c : ClausulaDelegacao) : Decidable (violaReservaLegal c) := by
  unfold violaReservaLegal
  infer_instance

end BrLaw.Regras
