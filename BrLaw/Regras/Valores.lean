import BrLaw.Historico

namespace BrLaw.Regras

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

end BrLaw.Regras
