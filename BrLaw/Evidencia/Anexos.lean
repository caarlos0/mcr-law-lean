import BrLaw.Evidencia.Base
import BrLaw.Regras.Anexos

namespace BrLaw.Evidencia

/-- Mesma fonte de texto extraído entre dois trechos (tipo, ponteiro vazio, URN, `sourceId`,
    snapshot e SHA-256). -/
def mesmoTextoExtraido (ev1 ev2 : FonteTrecho) : Bool :=
  ev1.tipoFonte == .textoExtraido &&
  ev2.tipoFonte == .textoExtraido &&
  ev1.ponteiroJson == "" &&
  ev2.ponteiroJson == "" &&
  ev1.urn == ev2.urn &&
  ev1.sourceId == ev2.sourceId &&
  ev1.snapshot == ev2.snapshot &&
  ev1.sha256 == ev2.sha256

private def ehAlfanumAsciiMinuscula (c : Char) : Bool :=
  ('a' ≤ c && c ≤ 'z') || ('0' ≤ c && c ≤ '9')

private def tokensAlfanumAsciiPartes (partes : List String) : List String :=
  let rec go (cs : List Char) (cur : List Char) (acc : List String) : List String :=
    match cs with
    | [] =>
      let acc := if cur.isEmpty then acc else String.ofList cur.reverse :: acc
      acc.reverse
    | c :: rest =>
      let lc := if c.toNat < 128 then c.toLower else charAsciiMinuscula c
      if ehAlfanumAsciiMinuscula lc then
        go rest (lc :: cur) acc
      else if cur.isEmpty then
        go rest [] acc
      else
        go rest [] (String.ofList cur.reverse :: acc)
  -- Uma palavra pode atravessar o limite entre duas partes.
  go (partes.flatMap BrLaw.Texto.stringToChars) [] []

/-- Tokeniza uma string em palavras alfanuméricas ASCII minúsculas sem acentos. -/
def tokensAlfanumAscii (s : String) : List String :=
  tokensAlfanumAsciiPartes [s]

private def contemSeqTokens (alvo texto : List String) : Bool :=
  let rec prefixo : List String → List String → Bool
    | [], _ => true
    | a :: as, b :: bs => a == b && prefixo as bs
    | _, [] => false
  let rec go : List String → Bool
    | [] => alvo.isEmpty
    | x :: xs => prefixo alvo (x :: xs) || go xs
  !alvo.isEmpty && go texto

/-- Sufixos contíguos que vinculam diretamente o anexo/tabela referenciado à própria norma. -/
private def sufixosAutoRefAnexo : List (List String) :=
  [ ["desta", "lei"]
  , ["da", "presente", "lei"]
  , ["deste", "decreto"]
  , ["do", "presente", "decreto"]
  , ["desta", "resolucao"]
  , ["da", "presente", "resolucao"]
  , ["deste", "ato"]
  , ["parte", "integrante", "desta", "lei"]
  , ["parte", "integrante", "da", "presente", "lei"]
  , ["e", "parte", "integrante", "desta", "lei"]
  , ["e", "e", "parte", "integrante", "desta", "lei"]
  , ["que", "faz", "parte", "integrante", "desta", "lei"]
  , ["que", "faz", "parte", "integrante", "da", "presente", "lei"]
  , ["integrante", "desta", "lei"]
  , ["integrante", "da", "presente", "lei"]
  , ["que", "integra", "esta", "lei"]
  , ["que", "integra", "a", "presente", "lei"]
  ]

/-- Verifica se `s` referencia expressamente `anexoId` (ex.: `"ANEXO I"`, `"TABELA I"`)
    com vínculo direto e contíguo de auto-referência à própria norma. -/
def ehReferenciaAnexoProprio (s : String) (anexoId : String) : Bool :=
  match tokensAlfanumAscii anexoId with
  | [kw, ident] =>
    if !(kw == "anexo" || kw == "tabela") || ident.isEmpty then false
    else
      let toks := tokensAlfanumAscii s
      let idVariantes := [[kw, ident], [kw, "n", ident]]
      idVariantes.any fun idSeq =>
        sufixosAutoRefAnexo.any fun suf => contemSeqTokens (idSeq ++ suf) toks
  | _ => false

/-- Verifica se o trecho de fecho comprova texto completo da norma: cláusula de vigência,
    assinatura/autoridade de fechamento e ausência de marcadores de truncamento `(Segue / Fls.)`
    ou link de download separado de anexo. -/
def ehFechoNormaCompletoPartes (partes : List String) : Bool :=
  let toks := tokensAlfanumAsciiPartes partes
  let temVigencia :=
    contemSeqTokens ["entra", "em", "vigor"] toks ||
    contemSeqTokens ["entrara", "em", "vigor"] toks ||
    contemSeqTokens ["vigora", "a", "partir"] toks
  let temAssinatura :=
    contemSeqTokens ["gabinete", "do", "prefeito"] toks ||
    contemSeqTokens ["paco", "municipal"] toks ||
    contemSeqTokens ["sala", "das", "sessoes"] toks ||
    toks.contains "prefeito" ||
    toks.contains "prefeita" ||
    toks.contains "presidente"
  let semTruncamento :=
    !contemSeqTokens ["segue", "fls"] toks &&
    !contemSeqTokens ["segue", "fis"] toks &&
    !contemSeqTokens ["segue", "fl"] toks &&
    !contemSeqTokens ["download", "anexo"] toks
  temVigencia && temAssinatura && semTruncamento

def ehFechoNormaCompleto (s : String) : Bool :=
  ehFechoNormaCompletoPartes [s]

/-- Evidência verificada pelo kernel para `anexo_normativo_ausente`:
    `evRef` prova a referência expressa ao anexo da própria norma, `evFecho` prova o
    fecho completo (cláusula de vigência + assinatura sem truncamento), ambos pertencem
    ao mesmo texto extraído com `evRef.fim ≤ evFecho.fim`, e `BrLaw.Regras.anexoAusente`
    prova que o anexo referenciado não consta em `anexosPresentes`. -/
def AnexoNormativoAusenteConfere
    (evRef evFecho : FonteTrecho)
    (anexosReferenciados anexosPresentes : List String)
    (anexo : String) : Prop :=
  evRef.papel = "referencia_anexo" ∧
  evFecho.papel = "fecho_norma" ∧
  mesmoTextoExtraido evRef evFecho = true ∧
  evRef.fim ≤ evFecho.fim ∧
  ehReferenciaAnexoProprio evRef.trechoExato anexo = true ∧
  evFecho.partesTexto.any ehFechoNormaCompletoPartes = true ∧
  BrLaw.Regras.anexoAusente
    { textoCompleto := true
      anexosReferenciados := anexosReferenciados
      anexosPresentes := anexosPresentes }
    anexo

instance (evRef evFecho : FonteTrecho)
    (anexosReferenciados anexosPresentes : List String)
    (anexo : String) :
    Decidable (AnexoNormativoAusenteConfere evRef evFecho anexosReferenciados anexosPresentes anexo) := by
  unfold AnexoNormativoAusenteConfere
  infer_instance

end BrLaw.Evidencia
