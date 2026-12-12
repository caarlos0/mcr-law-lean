import BrLaw.Historico

namespace BrLaw.Regras

/-- Data de promulgação da Constituição Federal de 1988 (05/10/1988), que vedou a vinculação
    do salário mínimo para qualquer fim (CF/88, art. 7º, IV, parte final; Súmula Vinculante nº 4/STF). -/
def inicioVedacaoSalarioMinimo : Dia := 19881005

/-- Finalidade do emprego do salário mínimo em dispositivo normativo. -/
inductive UsoSalarioMinimo where
  | pisoRemuneratorioConstitucional
  | criterioRendaAssistencial
  | multaAdministrativa
  | indexadorAuxilioBolsaTaxa
deriving Repr, DecidableEq

/-- Fatos estruturados de uma norma que referencia o salário mínimo. -/
structure NormaIndexacaoSM where
  dataNorma : Dia
  uso : UsoSalarioMinimo
  multiplicadorBps : Nat
deriving Repr, DecidableEq

/-- CF/88, art. 7º, IV (parte final) e Súmula Vinculante nº 4/STF (excluída a multa administrativa
    em múltiplos do salário mínimo, admitida pelo STF no Tema 1.244 / ARE 1409059):
    norma editada a partir de 05/10/1988 não pode usar o salário mínimo como indexador de
    remuneração, bolsa, auxílio, subsídio ou taxa (`multiplicadorBps > 0`). -/
def violaVedacaoSalarioMinimo (n : NormaIndexacaoSM) : Bool :=
  n.dataNorma ≥ inicioVedacaoSalarioMinimo &&
  n.uso == .indexadorAuxilioBolsaTaxa &&
  n.multiplicadorBps > 0

end BrLaw.Regras
