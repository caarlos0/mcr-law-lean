import BrLaw.Texto
import BrLaw.Regras

/-!
# BrLaw.Evidencia: vínculo entre achados formais e texto-fonte exato

Cada achado pode carregar trechos exatos da fonte (`FonteTrecho`) com localização
(offsets em codepoints, linhas ou ponteiro JSON) e hash SHA-256 do snapshot analisado.

Fronteira explícita de verificação:
* O hash SHA-256 amarra a evidência a uma versão específica da fonte, mas não prova
  que o parser interpretou o trecho corretamente.
* `DataExtraidaConfere` verifica no kernel do Lean (`decide +kernel`) a decodificação
  da frase de data por extenso na gramática estrita (`<dia> de <mês> de <ano>`) para
  `(dia, mes, ano)` junto com `BrLaw.Texto.dataValida dia mes ano = false`.
* `ArtigoFormatacaoLC95Confere` verifica no kernel do Lean (`decide +kernel`) a
  decodificação do cabeçalho de artigo (`decodificarCabecalhoArtigoLC95`) e do campo
  canônico de sanção `/data` (`decodificarDataSancao`) do mesmo registro de origem,
  junto com `dataSancao ≥ BrLaw.Regras.inicioVigenciaLC95` e
  `BrLaw.Regras.formatacaoArtigoLC95Valida numero usaPrefixoArt usaOrdinal = false`.
* `RegraSobreDadosExtraidos` explicita que o kernel verificou apenas a regra formal
  sobre os dados extraídos, sem prova formal da extração textual.
-/
namespace BrLaw.Evidencia

/-- Origem da evidência citada em um achado. -/
inductive TipoFonte where
  | textoExtraido
  | catalogoSapl
  | votacaoSapl
  | configQuorum
deriving Repr, DecidableEq

/-- Nível de verificação da ligação entre o trecho-fonte e os dados usados na regra. -/
inductive ModoExtracao where
  | verificadaNoKernel
  | naoVerificada
deriving Repr, DecidableEq

/-- Trecho exato da fonte com localização e hash SHA-256 do snapshot analisado. -/
structure FonteTrecho where
  papel : String
  tipoFonte : TipoFonte
  urn : String
  sourceId : Nat
  snapshot : String
  sha256 : String
  trechoExato : String
  inicio : Nat
  fim : Nat
  linhaInicio : Nat
  linhaFim : Nat
  ponteiroJson : String := ""
deriving Repr, DecidableEq

private def ehEspaco (c : Char) : Bool :=
  c == ' ' || c == '\t' || c == '\n' || c == '\r'

private def dividirTokens (s : String) : List String :=
  let rec go (cs : List Char) (cur : List Char) (acc : List String) : List String :=
    match cs with
    | [] =>
      let acc := if cur.isEmpty then acc else String.ofList cur.reverse :: acc
      acc.reverse
    | c :: rest =>
      if ehEspaco c then
        if cur.isEmpty then go rest [] acc
        else go rest [] (String.ofList cur.reverse :: acc)
      else
        go rest (c :: cur) acc
  go s.toList [] []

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
  String.ofList (s.toList.map minusculaPt)

private def digitoNat (c : Char) : Option Nat :=
  if '0' ≤ c && c ≤ '9' then some (c.toNat - '0'.toNat) else none

private def decodificarNatDigitos (s : String) (minLen maxLen : Nat) : Option Nat :=
  let cs := s.toList
  let n := cs.length
  if n < minLen || n > maxLen then none
  else
    let rec go : List Char → Nat → Option Nat
      | [], acc => some acc
      | c :: rest, acc =>
        match digitoNat c with
        | none => none
        | some d => go rest (acc * 10 + d)
    go cs 0

private def decodificarMesPt (s : String) : Option Nat :=
  match normalizarPalavra s with
  | "janeiro" => some 1
  | "fevereiro" => some 2
  | "marco" | "março" => some 3
  | "abril" => some 4
  | "maio" => some 5
  | "junho" => some 6
  | "julho" => some 7
  | "agosto" => some 8
  | "setembro" => some 9
  | "outubro" => some 10
  | "novembro" => some 11
  | "dezembro" => some 12
  | _ => none

/-- Decodifica estritamente uma data por extenso em português (`<dia> de <mês> de <ano>`). -/
def decodificarDataExtenso (s : String) : Option (Nat × Nat × Nat) :=
  match dividirTokens s with
  | [diaTok, de1, mesTok, de2, anoTok] =>
    if normalizarPalavra de1 != "de" || normalizarPalavra de2 != "de" then
      none
    else
      match decodificarNatDigitos diaTok 1 2, decodificarMesPt mesTok, decodificarNatDigitos anoTok 4 4 with
      | some dia, some mes, some ano => some (dia, mes, ano)
      | _, _, _ => none
  | _ => none

/-- Evidência verificada pelo kernel: o trecho citado decodifica exatamente para
    `(dia, mes, ano)` na gramática estrita e a data não existe no calendário. -/
def DataExtraidaConfere (ev : FonteTrecho) (dia mes ano : Nat) : Prop :=
  decodificarDataExtenso ev.trechoExato = some (dia, mes, ano) ∧
  BrLaw.Texto.dataValida dia mes ano = false

instance (ev : FonteTrecho) (dia mes ano : Nat) :
    Decidable (DataExtraidaConfere ev dia mes ano) :=
  inferInstanceAs
    (Decidable (decodificarDataExtenso ev.trechoExato = some (dia, mes, ano) ∧
      BrLaw.Texto.dataValida dia mes ano = false))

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
  match consumirPrefixoArtigo s.toList with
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

/-- Decodifica estritamente o campo canônico `"data":"YYYY-MM-DD"` do catálogo SAPL
    em `Dia` (`YYYYMMDD`), exigindo dígitos ASCII de largura fixa e data gregoriana válida. -/
def decodificarDataSancao (s : String) : Option Dia :=
  match s.toList with
  | ['"', 'd', 'a', 't', 'a', '"', ':', '"',
     y1, y2, y3, y4, '-', m1, m2, '-', d1, d2, '"'] =>
    match digitoNat y1, digitoNat y2, digitoNat y3, digitoNat y4,
          digitoNat m1, digitoNat m2, digitoNat d1, digitoNat d2 with
    | some y1, some y2, some y3, some y4, some m1, some m2, some d1, some d2 =>
      let ano := ((y1 * 10 + y2) * 10 + y3) * 10 + y4
      let mes := m1 * 10 + m2
      let dia := d1 * 10 + d2
      if ano ≥ 1 && BrLaw.Texto.dataValida dia mes ano then
        some (ano * 10000 + mes * 100 + dia)
      else
        none
    | _, _, _, _, _, _, _, _ => none
  | _ => none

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

/-- Regra verificada pelo kernel sobre dados extraídos sem prova formal da extração textual. -/
def RegraSobreDadosExtraidos (_evidencias : List FonteTrecho) (regra : Prop) : Prop :=
  regra

instance (evidencias : List FonteTrecho) (regra : Prop) [Decidable regra] :
    Decidable (RegraSobreDadosExtraidos evidencias regra) :=
  inferInstanceAs (Decidable regra)

example : decodificarDataExtenso "31 de abril de 2024" = some (31, 4, 2024) := by decide
example : decodificarDataExtenso "31 de Março de 2024" = some (31, 3, 2024) := by decide
example : decodificarDataExtenso "31º de abril de 2024" = none := by decide
example : decodificarDataExtenso "31/04/2024" = none := by decide
example : decodificarCabecalhoArtigoLC95 "Art. 10º Dez." = some (10, true, true) := by decide
example : decodificarCabecalhoArtigoLC95 "Art. 1 ° Um." = some (1, true, true) := by decide
example : decodificarCabecalhoArtigoLC95 "Artigo\n7º Quebra." = some (7, false, true) := by decide
example : decodificarCabecalhoArtigoLC95 "Artigo 41- Os recursos" = some (41, false, false) := by decide
example : decodificarCabecalhoArtigoLC95 "Art. 9º-A Nove A." = some (9, true, true) := by decide
example : decodificarCabecalhoArtigoLC95 "Art. 1o OCR." = none := by decide
example : decodificarCabecalhoArtigoLC95 "Art 9. Bare." = none := by decide
example : decodificarDataSancao "\"data\":\"1998-05-28\"" = some 19980528 := by decide
example : decodificarDataSancao "\"data\":\"2024-02-30\"" = none := by decide

end BrLaw.Evidencia
