import BrLaw.Evidencia.Base
import BrLaw.Regras.Tecnica

namespace BrLaw.Evidencia

private def minusculaPt (c : Char) : Char :=
  match c with
  | 'A' => 'a' | 'B' => 'b' | 'C' => 'c' | 'D' => 'd' | 'E' => 'e'
  | 'F' => 'f' | 'G' => 'g' | 'H' => 'h' | 'I' => 'i' | 'J' => 'j'
  | 'K' => 'k' | 'L' => 'l' | 'M' => 'm' | 'N' => 'n' | 'O' => 'o'
  | 'P' => 'p' | 'Q' => 'q' | 'R' => 'r' | 'S' => 's' | 'T' => 't'
  | 'U' => 'u' | 'V' => 'v' | 'W' => 'w' | 'X' => 'x' | 'Y' => 'y'
  | 'Z' => 'z' | 'Ç' => 'ç'
  | _ => c

private def normalizarPalavra (s : String) : String :=
  String.ofList ((BrLaw.Texto.stringToChars s).map minusculaPt)

private def ehMaiusculaAscii (c : Char) : Bool :=
  'A' ≤ c && c ≤ 'Z'

private def ehTraco (c : Char) : Bool :=
  c == '-' || c == '–' || c == '—'

private def ehMarcadorOrdinal (c : Char) : Bool :=
  c == 'º' || c == '°'

private def pularEspacos : List Char → List Char
  | c :: rest => if ehEspaco c then pularEspacos rest else c :: rest
  | [] => []

private def consumirPrefixoArtigo (cs : List Char) : Option (Bool × List Char) :=
  match cs with
  | c1 :: c2 :: c3 :: rest =>
    if minusculaPt c1 == 'a' && minusculaPt c2 == 'r' && minusculaPt c3 == 't' then
      match rest with
      | '.' :: rest' => some (true, rest')
      | c4 :: c5 :: c6 :: rest' =>
        if minusculaPt c4 == 'i' && minusculaPt c5 == 'g' && minusculaPt c6 == 'o' then
          match rest' with
          | '.' :: rest'' => some (false, rest'')
          | _ => some (false, rest')
        else
          none
      | _ => none
    else
      none
  | _ => none

private def consumirDigitosArtigo (cs : List Char) : Option (Nat × List Char) :=
  let rec go : List Char → Nat → Nat → Option (Nat × List Char)
    | c :: rest, len, acc =>
      match digitoNat c with
      | some d =>
        if len < 4 then go rest (len + 1) (acc * 10 + d)
        else none
      | none =>
        if len ≥ 1 && acc > 0 then some (acc, c :: rest) else none
    | [], len, acc =>
      if len ≥ 1 && acc > 0 then some (acc, []) else none
  go cs 0 0

private def ehSeparadorCabecalhoFinal : List Char → Bool
  | [] => false
  | c :: rest =>
    if ehEspaco c then true
    else if c == '.' || c == ',' then
      match rest with
      | next :: _ => !ehTraco next
      | [] => true
    else if ehTraco c then
      match rest with
      | next :: _ => ehEspaco next
      | [] => true
    else
      false

private def consumirSufixoESeparador (cs : List Char) : Bool :=
  match cs with
  | d :: suf :: rest =>
    if ehTraco d && ehMaiusculaAscii suf then
      ehSeparadorCabecalhoFinal rest
    else
      ehSeparadorCabecalhoFinal cs
  | _ => ehSeparadorCabecalhoFinal cs

/-- Decodifica estritamente o cabeçalho inicial de um artigo para a regra de
    formatação da LC 95/1998, retornando `(numero, usaPrefixoArt, usaOrdinal)`. -/
def decodificarCabecalhoArtigoLC95 (s : String) : Option (Nat × Bool × Bool) :=
  match consumirPrefixoArtigo (BrLaw.Texto.stringToChars s) with
  | none => none
  | some (usaPrefixoArt, afterPrefix) =>
    match consumirDigitosArtigo (pularEspacos afterPrefix) with
    | none => none
    | some (numero, afterDigits) =>
      let (usaOrdinal, afterOrd) :=
        match pularEspacos afterDigits with
        | c :: rest =>
          if ehMarcadorOrdinal c then (true, rest)
          else (false, afterDigits)
        | [] => (false, afterDigits)
      if consumirSufixoESeparador afterOrd then
        some (numero, usaPrefixoArt, usaOrdinal)
      else
        none

/-- Evidência verificada pelo kernel para `formatacao_artigo_lc95`:
    o trecho textual decodifica estritamente para `(numero, usaPrefixoArt, usaOrdinal)`,
    o metadado canônico `/data` do mesmo registro de origem decodifica para `dataSancao`
    a partir da vigência da LC 95/1998 (`inicioVigenciaLC95`), e a formatação viola
    `formatacaoArtigoLC95Valida`. -/
def ArtigoFormatacaoLC95Confere
    (art data : FonteTrecho)
    (numero : Nat)
    (usaPrefixoArt usaOrdinal : Bool)
    (dataSancao : Dia) : Prop :=
  art.tipoFonte = .textoExtraido ∧
  data.tipoFonte = .catalogoSapl ∧
  data.ponteiroJson = "/data" ∧
  art.sourceId = data.sourceId ∧
  art.urn = data.urn ∧
  decodificarCabecalhoArtigoLC95 art.trechoExato = some (numero, usaPrefixoArt, usaOrdinal) ∧
  decodificarDataSancao data.trechoExato = some dataSancao ∧
  dataSancao ≥ BrLaw.Regras.inicioVigenciaLC95 ∧
  BrLaw.Regras.formatacaoArtigoLC95Valida numero usaPrefixoArt usaOrdinal = false

instance
    (art data : FonteTrecho)
    (numero : Nat)
    (usaPrefixoArt usaOrdinal : Bool)
    (dataSancao : Dia) :
    Decidable (ArtigoFormatacaoLC95Confere art data numero usaPrefixoArt usaOrdinal dataSancao) := by
  unfold ArtigoFormatacaoLC95Confere
  infer_instance

private def dividirPalavrasEstrito (cs : List Char) : Option (List (List Char)) :=
  let rec go (rest : List Char) (cur : List Char) (acc : List (List Char)) :
      Option (List (List Char)) :=
    match rest with
    | [] =>
      if cur.isEmpty then none
      else some (cur.reverse :: acc).reverse
    | c :: more =>
      if ehEspaco c then
        if cur.isEmpty then go more [] acc
        else go more [] (cur.reverse :: acc)
      else
        go more (c :: cur) acc
  match cs with
  | [] => none
  | c0 :: _ =>
    if ehEspaco c0 then none
    else go cs [] []

/-- Reconhece estritamente o texto-fonte da cláusula genérica de revogação
    (`revogam-se`/`revogada`/`revogadas` + `as` + `disposições` + `em` + `contrário`),
    em paridade estrita com `RE_REVOGACAO_GENERICA` (sem espaços nas bordas nem texto extra). -/
def ehClausulaRevogacaoGenerica (s : String) : Bool :=
  match dividirPalavrasEstrito (BrLaw.Texto.stringToChars s) with
  | some [w1, w2, w3, w4, w5] =>
    let l1 := w1.map minusculaPt
    let l2 := w2.map minusculaPt
    let l3 := w3.map minusculaPt
    let l4 := w4.map minusculaPt
    let l5 := w5.map minusculaPt
    let ok1 :=
      l1 == ['r', 'e', 'v', 'o', 'g', 'a', 'm', '-', 's', 'e'] ||
      l1 == ['r', 'e', 'v', 'o', 'g', 'a', 'd', 'a'] ||
      l1 == ['r', 'e', 'v', 'o', 'g', 'a', 'd', 'a', 's']
    let ok2 := l2 == ['a', 's']
    let ok3 :=
      match l3 with
      | ['d', 'i', 's', 'p', 'o', 's', 'i', c1, c2, 'e', 's'] =>
        (c1 == 'c' || c1 == 'ç') &&
        (c2 == 'o' || c2 == 'õ' || c2 == 'Õ')
      | _ => false
    let ok4 := l4 == ['e', 'm']
    let ok5 :=
      match l5 with
      | ['c', 'o', 'n', 't', 'r', c1, 'r', 'i', 'o'] =>
        c1 == 'a' || c1 == 'á' || c1 == 'Á'
      | _ => false
    ok1 && ok2 && ok3 && ok4 && ok5
  | _ => false

/-- Evidência verificada pelo kernel para `clausula_revogacao_generica`:
    o trecho textual é reconhecido estritamente como cláusula genérica de revogação,
    o metadado canônico `/data` da mesma norma decodifica para `dataNorma`,
    e a norma foi promulgada a partir de `inicioVedacaoRevogacaoGenerica` (LC 107/2001). -/
def ClausulaRevogacaoGenericaConfere
    (evClausula evData : FonteTrecho) (dataNorma : Dia) : Prop :=
  evClausula.papel = "clausula_revogacao_generica" ∧
  evClausula.tipoFonte = .textoExtraido ∧
  evClausula.ponteiroJson = "" ∧
  evData.papel = "data_norma" ∧
  evData.tipoFonte = .catalogoSapl ∧
  evData.ponteiroJson = "/data" ∧
  mesmaFonteTextoCatalogo evClausula evData = true ∧
  ehClausulaRevogacaoGenerica evClausula.trechoExato = true ∧
  decodificarDataSancao evData.trechoExato = some dataNorma ∧
  BrLaw.Regras.clausulaRevogacaoGenericaProibida dataNorma = true

instance (evClausula evData : FonteTrecho) (dataNorma : Dia) :
    Decidable (ClausulaRevogacaoGenericaConfere evClausula evData dataNorma) := by
  unfold ClausulaRevogacaoGenericaConfere
  infer_instance

end BrLaw.Evidencia
