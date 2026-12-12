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

/-- Cláusula de vigência com data fixa comparada à sanção no catálogo e à assinatura interna no texto. -/
structure ClausulaVigenciaFixa where
  dataVigencia : Dia
  dataSancaoCatalogo : Dia
  dataAssinaturaTexto : Dia
  declaraRetroatividade : Bool
deriving Repr, DecidableEq

/-- Vigência com data fixa estritamente anterior à sanção no catálogo e à assinatura interna,
    sem declaração expressa de efeitos retroativos (LINDB art. 1º; LC 95/1998 art. 8º; CF/88 art. 5º, XXXVI). -/
def vigenciaAnteriorSancao (v : ClausulaVigenciaFixa) : Bool :=
  !v.declaraRetroatividade &&
  dataValidaDia v.dataVigencia &&
  dataValidaDia v.dataSancaoCatalogo &&
  dataValidaDia v.dataAssinaturaTexto &&
  v.dataVigencia < v.dataSancaoCatalogo &&
  v.dataVigencia < v.dataAssinaturaTexto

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

/-- Modalidade de indicação de fonte de recursos para abertura de crédito adicional
    (CF/88, art. 167, V e VII; Lei Federal nº 4.320/1964, art. 43, § 1º). -/
inductive FonteCredito where
  | ausente
  | delegadaDecreto
  | dotacaoGenerica
  | art43Especificada (valorCoberturaCentavos : Nat)
deriving Repr, DecidableEq

/-- Autorização legal de crédito adicional (suplementar ou especial).
    Exclui LOAs (CF/88, art. 165, § 8º) e créditos extraordinários de calamidade/guerra
    (CF/88, art. 167, § 3º). -/
structure CreditoAdicionalLegal where
  ehLoa : Bool
  ehExtraordinario : Bool := false
  tetoCentavos : Option Nat
  fonte : FonteCredito
deriving Repr, DecidableEq

/-- Nulidade orçamentária de crédito adicional (CF/88, art. 167, V e VII; Lei 4.320/1964, art. 43, § 1º):
    não sendo LOA nem crédito extraordinário, é ilegal se (i) sem teto monetário (`tetoCentavos = none`),
    (ii) sem fonte legal do art. 43 (ausente, delegada a decreto ou dotação genérica), ou
    (iii) cobertura declarada inferior ao teto autorizado (`cob < teto`). -/
def creditoIlegal (c : CreditoAdicionalLegal) : Prop :=
  c.ehLoa = false ∧ c.ehExtraordinario = false ∧
  (c.tetoCentavos = none ∨
    match c.fonte with
    | .ausente | .delegadaDecreto | .dotacaoGenerica => True
    | .art43Especificada cob =>
      match c.tetoCentavos with
      | some teto => cob < teto
      | none => True)

instance (c : CreditoAdicionalLegal) : Decidable (creditoIlegal c) := by
  unfold creditoIlegal
  cases h : c.fonte with
  | ausente => dsimp; infer_instance
  | delegadaDecreto => dsimp; infer_instance
  | dotacaoGenerica => dsimp; infer_instance
  | art43Especificada cob =>
    cases ht : c.tetoCentavos with
    | none => dsimp; infer_instance
    | some teto => dsimp; infer_instance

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
example : vigenciaAnteriorSancao ⟨20160201, 20160218, 20160218, false⟩ = true := by decide
example : vigenciaAnteriorSancao ⟨20160201, 20160218, 20160218, true⟩ = false := by decide
example : vigenciaAnteriorSancao ⟨20130501, 20130511, 20130422, false⟩ = false := by decide
example : vigenciaAnteriorSancao ⟨20160218, 20160218, 20160218, false⟩ = false := by decide
example : vigenciaAnteriorSancao ⟨20160230, 20160318, 20160318, false⟩ = false := by decide
example : clausulaRevogacaoGenericaProibida 20050101 = true := by decide
example : clausulaRevogacaoGenericaProibida 19950101 = false := by decide
example : faixaOrdenada 10000 50000 = true := by decide
example : faixaOrdenada 25000 25000 = true := by decide
example : faixaOrdenada 50000 10000 = false := by decide
example : faixasCompativeis 10000 50000 30000 80000 = true := by decide
example : faixasCompativeis 10000 50000 50000 80000 = true := by decide
example : faixasCompativeis 10000 50000 60000 80000 = false := by decide
example : creditoIlegal { ehLoa := false, tetoCentavos := none, fonte := .ausente } := by decide
example : creditoIlegal { ehLoa := false, tetoCentavos := none, fonte := .dotacaoGenerica } := by decide
example : creditoIlegal { ehLoa := false, tetoCentavos := some 6000000, fonte := .delegadaDecreto } := by decide
example : creditoIlegal { ehLoa := false, tetoCentavos := some 10000000, fonte := .art43Especificada 8000000 } := by decide
example : ¬ creditoIlegal { ehLoa := true, tetoCentavos := none, fonte := .ausente } := by decide
example : ¬ creditoIlegal { ehLoa := false, ehExtraordinario := true, tetoCentavos := none, fonte := .ausente } := by decide
example : ¬ creditoIlegal { ehLoa := false, tetoCentavos := some 10000000, fonte := .art43Especificada 10000000 } := by decide
example : ¬ creditoIlegal { ehLoa := false, tetoCentavos := some 10000000, fonte := .art43Especificada 12000000 } := by decide

end BrLaw.Regras
