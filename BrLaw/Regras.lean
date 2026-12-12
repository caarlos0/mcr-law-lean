import BrLaw.Model
import BrLaw.Historico

/-!
# BrLaw.Regras: verificações formais de hierarquia, técnica legislativa, grafo e orçamento

Regras adicionais verificáveis pelo kernel do Lean (`decide +kernel`):
* hierarquia normativa (CF/88 art. 59; Lei Orgânica): Lei Ordinária não pode alterar ou revogar
  Lei Complementar nem a Lei Orgânica;
* conflito estrutural da LC 95/1998 (art. 10, II): o mesmo artigo não pode ter `Parágrafo único`
  e parágrafos numerados (`§ 1º`, `§ 2º`, ...);
* revogação duplicada: norma já revogada integralmente em data anterior revogada de novo;
* remissão futura: norma não consolidada cita norma promulgada em ano posterior;
* aritmética orçamentária (Lei Federal 4.320/1964, art. 43): soma exata em centavos das parcelas
  de crédito adicional deve igualar o valor total declarado;
* linha do tempo de publicação: data de publicação anterior à data de sanção;
* cláusula genérica de revogação ("Revogam-se as disposições em contrário") vedada após a
  LC 107/2001 (27/04/2001), que alterou o art. 9º da LC 95/1998.
-/
namespace BrLaw.Regras

/-- Grau hierárquico de espécies normativas municipais. -/
inductive Hierarquia where
  | leiOrdinaria
  | leiComplementar
  | leiOrganica
deriving Repr, DecidableEq

def Hierarquia.nivel : Hierarquia → Nat
  | .leiOrdinaria => 1
  | .leiComplementar => 2
  | .leiOrganica => 3

/-- Uma norma só pode alterar ou revogar outra de hierarquia igual ou inferior. -/
def podeAlterar (origem alvo : Hierarquia) : Bool :=
  origem.nivel ≥ alvo.nivel

/-- Conflito da LC 95/1998, art. 10, II: `Parágrafo único` (1) coexistindo com `§ nº` (≥ 100). -/
def conflitoParagrafoUnico (ps : List Desig) : Bool :=
  ps.contains 1 && ps.any (fun p => p ≥ 100)

/-- Data de entrada em vigor da LC 95/1998 (28/05/1998; vacatio legis de 90 dias após publicação em 27/02/1998). -/
def inicioVigenciaLC95 : Dia := 19980528

/-- LC 95/1998, art. 10, I: artigos usam abreviatura `Art.`, ordinal até o 9º e cardinal a partir do 10. -/
def formatacaoArtigoLC95Valida (numero : Nat) (usaPrefixoArt : Bool) (usaOrdinal : Bool) : Bool :=
  if !usaPrefixoArt then false
  else if numero == 0 then false
  else if numero ≤ 9 then usaOrdinal
  else !usaOrdinal

/-- LC 95/1998, art. 10, II: artigo com um único parágrafo ativo e sem outros parágrafos numerados
(inclusive revogados/vetados) deve usar `Parágrafo único` em vez de `§ 1º`. -/
def paragrafoNumeradoIsolado (ativos : List Desig) (revogados : List Desig) : Bool :=
  revogados.isEmpty && !ativos.contains 1 && ativos == [100]

/-- Revogação duplicada: a mesma norma sofre segunda revogação integral em data posterior. -/
def revogacaoDuplicada (primeira segunda : Dia) : Bool :=
  primeira != 0 && segunda != 0 && primeira < segunda

/-- Remissão futura: norma promulgada em `dataOrigem` cita norma promulgada depois (`dataAlvo`). -/
def remissaoFutura (dataOrigem dataAlvo : Dia) : Bool :=
  dataOrigem != 0 && dataAlvo != 0 && dataOrigem < dataAlvo

/-- Aritmética em centavos (Lei 4.320/1964, art. 43): soma das parcelas igual ao total declarado. -/
def somaConfere (declarado : Nat) (parcelas : List Nat) : Bool :=
  parcelas.foldl (· + ·) 0 == declarado

/-- Publicação registrada antes da sanção da norma. -/
def publicacaoAnteriorSancao (dataSancao dataPublicacao : Dia) : Bool :=
  dataSancao != 0 && dataPublicacao != 0 && dataPublicacao < dataSancao

/-- Data de entrada em vigor da LC 107/2001 (27/04/2001), que vedou cláusula genérica (LC 95/1998, art. 9º). -/
def inicioVedacaoRevogacaoGenerica : Dia := 20010427

/-- Norma promulgada a partir de 27/04/2001 não pode usar "revogam-se as disposições em contrário". -/
def clausulaRevogacaoGenericaProibida (dataNorma : Dia) : Bool :=
  dataNorma ≥ inicioVedacaoRevogacaoGenerica

/-- Faixa de multa ordenada (valores em inteiros escalados com 2 casas decimais): `minVal ≤ maxVal`. -/
def faixaOrdenada (minVal maxVal : Nat) : Bool :=
  minVal ≤ maxVal

/-- Compatibilidade entre duas faixas ordenadas na mesma unidade: sobreposição inclusiva
    (`max lo1 lo2 ≤ min hi1 hi2`). -/
def faixasCompativeis (lo1 hi1 lo2 hi2 : Nat) : Bool :=
  faixaOrdenada lo1 hi1 && faixaOrdenada lo2 hi2 && max lo1 lo2 ≤ min hi1 hi2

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

example : podeAlterar .leiOrdinaria .leiComplementar = false := by decide
example : podeAlterar .leiComplementar .leiOrdinaria = true := by decide
example : conflitoParagrafoUnico [1, 100, 200] = true := by decide
example : conflitoParagrafoUnico [100, 200] = false := by decide
example : formatacaoArtigoLC95Valida 9 true true = true := by decide
example : formatacaoArtigoLC95Valida 10 true false = true := by decide
example : formatacaoArtigoLC95Valida 9 true false = false := by decide
example : formatacaoArtigoLC95Valida 10 true true = false := by decide
example : formatacaoArtigoLC95Valida 1 false true = false := by decide
example : paragrafoNumeradoIsolado [100] [] = true := by decide
example : paragrafoNumeradoIsolado [1] [] = false := by decide
example : paragrafoNumeradoIsolado [200] [100] = false := by decide
example : paragrafoNumeradoIsolado [100, 200] [] = false := by decide
example : revogacaoDuplicada 20100510 20150801 = true := by decide
example : remissaoFutura 20100510 20150801 = true := by decide
example : somaConfere 100000 [40000, 50000] = false := by decide
example : somaConfere 100000 [40000, 60000] = true := by decide
example : publicacaoAnteriorSancao 20200510 20200501 = true := by decide
example : clausulaRevogacaoGenericaProibida 20050101 = true := by decide
example : clausulaRevogacaoGenericaProibida 19950101 = false := by decide
example : faixaOrdenada 10000 50000 = true := by decide
example : faixaOrdenada 25000 25000 = true := by decide
example : faixaOrdenada 50000 10000 = false := by decide
example : faixasCompativeis 10000 50000 30000 80000 = true := by decide
example : faixasCompativeis 10000 50000 50000 80000 = true := by decide
example : faixasCompativeis 10000 50000 60000 80000 = false := by decide
example : violaReservaLegal { materia := .fixacaoMultaSemFaixa, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := false } := by decide
example : violaReservaLegal { materia := .reducaoTributaria, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := false } := by decide
example : violaReservaLegal { materia := .atualizacaoTabelaIptuSemIndice, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := false } := by decide
example : ¬ violaReservaLegal { materia := .atualizacaoTabelaIptuSemIndice, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := true } := by decide
example : ¬ violaReservaLegal { materia := .fixacaoMultaSemFaixa, instrumento := .leiOrdinaria, possuiLimiteInflacaoOuFaixaLegal := false } := by decide

end BrLaw.Regras
