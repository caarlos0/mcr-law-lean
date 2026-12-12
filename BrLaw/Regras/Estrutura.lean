import BrLaw.Historico

namespace BrLaw.Regras

/-- Conflito da LC 95/1998, art. 10, II: `Parágrafo único` (1) coexistindo com `§ nº` (≥ 100). -/
def conflitoParagrafoUnico (ps : List Desig) : Bool :=
  ps.contains 1 && ps.any (fun p => p ≥ 100)

/-- LC 95/1998, art. 10, II: artigo com um único parágrafo ativo e sem outros parágrafos numerados
(inclusive revogados/vetados) deve usar `Parágrafo único` em vez de `§ 1º`. -/
def paragrafoNumeradoIsolado (ativos : List Desig) (revogados : List Desig) : Bool :=
  revogados.isEmpty && !ativos.contains 1 && ativos == [100]

/-- Comando alterador de artigo singular e o artigo transcrito imediatamente abaixo
    (LC 95/1998, art. 12, III; CF/88, art. 5º, caput e XXXVI). -/
structure ComandoAlterador where
  artComando : Desig
  artTranscrito : Desig
  textoComando : String
  textoTranscrito : String
deriving Repr, DecidableEq

/-- Divergência entre o dispositivo declarado no comando alterador e o dispositivo transcrito. -/
def comandoDivergente (c : ComandoAlterador) : Prop :=
  c.artComando ≠ c.artTranscrito

instance (c : ComandoAlterador) : Decidable (comandoDivergente c) := by
  unfold comandoDivergente
  infer_instance

end BrLaw.Regras
