import BrLaw.Texto
import BrLaw.Model
import BrLaw.Historico
import BrLaw.Regras

/-!
# BrLaw.Evidencia: vínculo entre achados formais e texto-fonte exato

Cada achado pode carregar trechos exatos da fonte (`FonteTrecho`) com localização
(offsets em codepoints, linhas ou ponteiro JSON) e hash SHA-256 do snapshot analisado.

Fronteira explícita de verificação:
* O hash SHA-256 amarra a evidência a uma versão específica da fonte, mas a seleção de
  snapshot, autenticidade externa e re-resolução de offsets em disco ficam fora do kernel.
* `DataExtraidaConfere` verifica no kernel do Lean (`decide +kernel`) a decodificação
  da frase de data por extenso na gramática estrita (`<dia> de <mês> de <ano>`) para
  `(dia, mes, ano)` junto com `BrLaw.Texto.dataValida dia mes ano = false`.
* `ArtigoFormatacaoLC95Confere` verifica no kernel do Lean (`decide +kernel`) a
  decodificação do cabeçalho de artigo (`decodificarCabecalhoArtigoLC95`) e do campo
  canônico de sanção `/data` (`decodificarDataSancao`) do mesmo registro de origem,
  junto com `dataSancao ≥ BrLaw.Regras.inicioVigenciaLC95` e
  `BrLaw.Regras.formatacaoArtigoLC95Valida numero usaPrefixoArt usaOrdinal = false`.
* `RemissaoNormaRevogadaConfere`, `RemissaoFuturaConfere`, `RevogacaoDuplicadaConfere`,
  `RemissaoArtigoRevogadoConfere` e `RemissaoArtigoInexistenteConfere` decodificam
  os trechos-fonte e campos de catálogo diretamente no kernel antes de avaliar a regra.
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

def ehEspaco (c : Char) : Bool :=
  c == ' ' || c == '\t' || c == '\n' || c == '\r'

def dividirTokens (s : String) : List String :=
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

def charAsciiMinuscula (c : Char) : Char :=
  match c with
  | 'A' | 'Á' | 'À' | 'Â' | 'Ã' | 'Ä' | 'á' | 'à' | 'â' | 'ã' | 'ä' => 'a'
  | 'B' => 'b'
  | 'C' | 'Ç' | 'ç' => 'c'
  | 'D' => 'd'
  | 'E' | 'É' | 'È' | 'Ê' | 'Ë' | 'é' | 'è' | 'ê' | 'ë' => 'e'
  | 'F' => 'f' | 'G' => 'g' | 'H' => 'h'
  | 'I' | 'Í' | 'Ì' | 'Î' | 'Ï' | 'í' | 'ì' | 'î' | 'ï' => 'i'
  | 'J' => 'j' | 'K' => 'k' | 'L' => 'l' | 'M' => 'm' | 'N' => 'n'
  | 'O' | 'Ó' | 'Ò' | 'Ô' | 'Õ' | 'Ö' | 'ó' | 'ò' | 'ô' | 'õ' | 'ö' => 'o'
  | 'P' => 'p' | 'Q' => 'q' | 'R' => 'r' | 'S' => 's' | 'T' => 't'
  | 'U' | 'Ú' | 'Ù' | 'Û' | 'Ü' | 'ú' | 'ù' | 'û' | 'ü' => 'u'
  | 'V' => 'v' | 'W' => 'w' | 'X' => 'x' | 'Y' => 'y' | 'Z' => 'z'
  | _ => c

def normalizarAscii (s : String) : String :=
  String.ofList (s.toList.map charAsciiMinuscula)

private def normalizarPalavra (s : String) : String :=
  String.ofList (s.toList.map minusculaPt)

def digitoNat (c : Char) : Option Nat :=
  if '0' ≤ c && c ≤ '9' then some (c.toNat - '0'.toNat) else none

def decodificarNatDigitos (s : String) (minLen maxLen : Nat) : Option Nat :=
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

def decodificarMesPt (s : String) : Option Nat :=
  match normalizarAscii s with
  | "janeiro" => some 1
  | "fevereiro" => some 2
  | "marco" => some 3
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

/-! ## Decodificadores de datas ISO, números e identidade normativa -/

/-- Decodifica estritamente uma data ISO `YYYY-MM-DD` com validação de calendário gregoriano. -/
def decodificarIsoData (s : String) : Option Dia :=
  match s.toList with
  | [y1, y2, y3, y4, '-', m1, m2, '-', d1, d2] =>
    match decodificarNatDigitos (String.ofList [y1, y2, y3, y4]) 4 4,
          decodificarNatDigitos (String.ofList [m1, m2]) 2 2,
          decodificarNatDigitos (String.ofList [d1, d2]) 2 2 with
    | some ano, some mes, some dia =>
      if ano ≥ 1000 && BrLaw.Texto.dataValida dia mes ano then
        some (ano * 10000 + mes * 100 + dia)
      else none
    | _, _, _ => none
  | _ => none

/-- Decodifica número de norma com separador de milhar opcional (`12`, `012`, `4.351`). -/
def decodificarNumeroNorma (s : String) : Option Nat :=
  let cs := s.toList
  if cs.isEmpty then none
  else
    let rec splitDots (xs cur : List Char) (acc : List (List Char)) : List (List Char) :=
      match xs with
      | [] => (cur.reverse :: acc).reverse
      | '.' :: rest => splitDots rest [] (cur.reverse :: acc)
      | c :: rest => splitDots rest (c :: cur) acc
    let parts := splitDots cs [] []
    match parts with
    | [only] => decodificarNatDigitos (String.ofList only) 1 6
    | first :: rest =>
      if first.length < 1 || first.length > 3 then none
      else if rest.any (fun p => p.length != 3) then none
      else
        let flat := first ++ rest.flatten
        decodificarNatDigitos (String.ofList flat) 1 6
    | [] => none

/-- Normaliza ano de 2 ou 4 dígitos (pivô 50: `>= 50` -> 1900+, `< 50` -> 2000+). -/
def normalizarAnoCurto (s : String) : Option Nat :=
  let n := s.toList.length
  if n == 4 then decodificarNatDigitos s 4 4
  else if n == 2 then
    match decodificarNatDigitos s 2 2 with
    | some y => some (if y ≥ 50 then 1900 + y else 2000 + y)
    | none => none
  else none

/-- Espécie normativa municipal canônica. -/
inductive TipoNormaSigla where
  | lo
  | lc
  | lom
  | elo
deriving Repr, DecidableEq

def TipoNormaSigla.deString (s : String) : Option TipoNormaSigla :=
  match normalizarAscii s with
  | "lo" | "lei" | "lei ordinaria" | "lei municipal" => some .lo
  | "lc" | "lei complementar" => some .lc
  | "lom" | "lei organica" => some .lom
  | "elo" | "emenda a lei organica" => some .elo
  | _ => none

def TipoNormaSigla.paraSigla : TipoNormaSigla → String
  | .lo => "LO"
  | .lc => "LC"
  | .lom => "LOM"
  | .elo => "ELO"

/-- Chave normalizada de uma norma (`tipo_sigla`, `numero` como `Nat`, `ano`). -/
structure ChaveNorma where
  tipo : TipoNormaSigla
  numero : Nat
  ano : Nat
deriving Repr, DecidableEq

/-- Citação normativa decodificada de um trecho textual exato. -/
structure CitacaoNorma where
  alvo : ChaveNorma
  artigo : Desig
  paragrafo : Desig
  dataEscrita : Option Dia
deriving Repr, DecidableEq

/-- Origem textual de uma declaração de revogação. -/
inductive OrigemRevogacao where
  | clausulaOperativa
  | cabecalhoConsolidado
deriving Repr, DecidableEq

/-- Cláusula de revogação ou cabeçalho consolidado decodificado de um trecho exato. -/
structure EventoRevogacaoDecodificado where
  alvo : ChaveNorma
  artigo : Desig
  dataEscrita : Option Dia
  origem : OrigemRevogacao
deriving Repr, DecidableEq

/-! ## Tokenizador e parsers estritos de citações, revogações, cabeçalhos e artigos -/

private def ehLetraPt (c : Char) : Bool :=
  let a := charAsciiMinuscula c
  'a' ≤ a && a ≤ 'z'

private def ehDigito (c : Char) : Bool :=
  '0' ≤ c && c ≤ '9'

private def sufixoLetra (c : Char) : Option Nat :=
  let a := charAsciiMinuscula c
  if 'a' ≤ a && a ≤ 'z' then some (a.toNat - 'a'.toNat + 1) else none

private inductive Tok where
  | word (s : String)
  | num (s : String)
  | sym (c : Char)
deriving Repr, DecidableEq

private inductive TokMode where
  | idle
  | inWord (cur : List Char)
  | inNum (cur : List Char)
  | inNumDot (cur : List Char)

private def flushTokMode (mode : TokMode) (acc : List Tok) : List Tok :=
  match mode with
  | .idle => acc
  | .inWord cur => .word (String.ofList cur.reverse) :: acc
  | .inNum cur => .num (String.ofList cur.reverse) :: acc
  | .inNumDot cur => .sym '.' :: .num (String.ofList cur.reverse) :: acc

private def tokenizarTexto (s : String) : List Tok :=
  let rec go (cs : List Char) (mode : TokMode) (acc : List Tok) : List Tok :=
    match cs with
    | [] => (flushTokMode mode acc).reverse
    | c :: rest =>
      match mode with
      | .inNumDot cur =>
        if ehDigito c then
          go rest (.inNum (c :: '.' :: cur)) acc
        else
          let acc1 := .sym '.' :: .num (String.ofList cur.reverse) :: acc
          if ehEspaco c then go rest .idle acc1
          else if ehLetraPt c then go rest (.inWord [charAsciiMinuscula c]) acc1
          else go rest .idle (.sym c :: acc1)
      | .inNum cur =>
        if ehDigito c then
          go rest (.inNum (c :: cur)) acc
        else if c == '.' then
          go rest (.inNumDot cur) acc
        else
          let acc1 := .num (String.ofList cur.reverse) :: acc
          if ehEspaco c then go rest .idle acc1
          else if ehLetraPt c then go rest (.inWord [charAsciiMinuscula c]) acc1
          else go rest .idle (.sym c :: acc1)
      | .inWord cur =>
        if ehLetraPt c then
          go rest (.inWord (charAsciiMinuscula c :: cur)) acc
        else
          let acc1 := .word (String.ofList cur.reverse) :: acc
          if ehEspaco c then go rest .idle acc1
          else if ehDigito c then go rest (.inNum [c]) acc1
          else go rest .idle (.sym c :: acc1)
      | .idle =>
        if ehEspaco c then go rest .idle acc
        else if ehDigito c then go rest (.inNum [c]) acc
        else if ehLetraPt c then go rest (.inWord [charAsciiMinuscula c]) acc
        else go rest .idle (.sym c :: acc)
  go s.toList .idle []

private def pularVirgula : List Tok → List Tok
  | .sym ',' :: rest => rest
  | ts => ts

private def pularPonto : List Tok → List Tok
  | .sym '.' :: rest => rest
  | ts => ts

private def pularOrdinal : List Tok → List Tok
  | .sym 'º' :: rest => rest
  | .sym '°' :: rest => rest
  | .word "o" :: rest => rest
  | ts => ts

private def consumirSufixoLetra : List Tok → Nat × List Tok
  | .sym '-' :: .word w :: rest =>
    match w.toList with
    | [c] =>
      match sufixoLetra c with
      | some suf => (suf, rest)
      | none => (0, .sym '-' :: .word w :: rest)
    | _ => (0, .sym '-' :: .word w :: rest)
  | ts => (0, ts)

private def consumirParagrafo : List Tok → Option (Desig × List Tok)
  | .word "paragrafo" :: .word "unico" :: rest => some (1, rest)
  | .sym '§' :: .num nStr :: rest =>
    match decodificarNatDigitos nStr 1 3 with
    | none => none
    | some n =>
      let rest1 := pularOrdinal rest
      let (suf, rest2) := consumirSufixoLetra rest1
      some (n * 100 + suf, rest2)
  | _ => none

private def consumirArtigo : List Tok → Option (Desig × List Tok)
  | .word w :: rest =>
    if w == "art" || w == "artigo" then
      let rest0 := pularPonto rest
      match rest0 with
      | .num nStr :: rest1 =>
        match decodificarNatDigitos nStr 1 4 with
        | none => none
        | some n =>
          let rest2 := pularOrdinal rest1
          let (suf, rest3) := consumirSufixoLetra rest2
          some (n * 100 + suf, rest3)
      | _ => none
    else none
  | _ => none

private def consumirPreposicaoDoDa : List Tok → Option (List Tok)
  | .word "da" :: rest => some rest
  | .word "do" :: rest => some rest
  | _ => none

private def consumirTipoLei : List Tok → Option (TipoNormaSigla × List Tok)
  | .word "lei" :: .word "complementar" :: rest => some (.lc, rest)
  | .word "lei" :: .word "municipal" :: rest => some (.lo, rest)
  | .word "lei" :: .word "ordinaria" :: rest => some (.lo, rest)
  | .word "lei" :: rest => some (.lo, rest)
  | _ => none

private def pularPrefixoNumero : List Tok → List Tok
  | .word "n" :: rest =>
    let rest1 := pularPonto rest
    let rest2 := pularOrdinal rest1
    pularPonto rest2
  | .word "no" :: rest => pularPonto rest
  | ts => ts

private def consumirAnoOuData : List Tok → Option (Nat × Option Dia × List Tok)
  | .sym '/' :: .num yStr :: rest =>
    match normalizarAnoCurto yStr with
    | some ano => some (ano, none, rest)
    | none => none
  | ts =>
    let ts1 := pularVirgula ts
    match ts1 with
    | .word "de" :: .num diaStr :: rest1 =>
      let rest2 := pularOrdinal rest1
      match rest2 with
      | .word "de" :: .word mesStr :: .word "de" :: .num anoStr :: rest3 =>
        match decodificarNatDigitos diaStr 1 2, decodificarMesPt mesStr, decodificarNatDigitos anoStr 4 4 with
        | some dia, some mes, some ano =>
          if BrLaw.Texto.dataValida dia mes ano then
            some (ano, some (ano * 10000 + mes * 100 + dia), rest3)
          else none
        | _, _, _ => none
      | _ => none
    | _ => none

private def consumirRefLei (ts : List Tok) : Option (ChaveNorma × Option Dia × List Tok) :=
  match consumirTipoLei ts with
  | none => none
  | some (tipo, rest1) =>
    let rest2 := pularPrefixoNumero rest1
    match rest2 with
    | .num numStr :: rest3 =>
      match decodificarNumeroNorma numStr with
      | none => none
      | some numero =>
        match consumirAnoOuData rest3 with
        | none => none
        | some (ano, dataEsc, rest4) =>
          some ({ tipo := tipo, numero := numero, ano := ano }, dataEsc, rest4)
    | _ => none

/-- Decodifica estritamente uma citação normativa completa (sem ignorar texto excedente). -/
def decodificarCitacao (s : String) : Option CitacaoNorma :=
  let ts0 := tokenizarTexto s
  let (parAntes, ts1) :=
    match consumirParagrafo ts0 with
    | some (p, rest) =>
      match consumirPreposicaoDoDa (pularVirgula rest) with
      | some rest2 => (p, rest2)
      | none => (0, ts0)
    | none => (0, ts0)
  let (art, parFinal, ts2) :=
    match consumirArtigo ts1 with
    | some (a, rest) =>
      let rest1 := pularVirgula rest
      let (parDep, rest2) :=
        match consumirParagrafo rest1 with
        | some (p2, r2) => (if parAntes == 0 then p2 else parAntes, pularVirgula r2)
        | none => (parAntes, rest1)
      match consumirPreposicaoDoDa rest2 with
      | some rest3 => (a, parDep, rest3)
      | none => (0, 0, [])
    | none =>
      if parAntes != 0 then (0, 0, []) else (0, 0, ts1)
  match consumirRefLei ts2 with
  | some (chave, dataEsc, []) =>
    some { alvo := chave, artigo := art, paragrafo := parFinal, dataEscrita := dataEsc }
  | _ => none

private def consumirVerboRevogacao : List Tok → Option (List Tok)
  | .word "fica" :: .word w :: rest =>
    if w == "revogada" || w == "revogado" || w == "revogadas" || w == "revogados" then some rest else none
  | .word "ficam" :: .word w :: rest =>
    if w == "revogadas" || w == "revogados" || w == "revogada" || w == "revogado" then some rest else none
  | .word w :: .sym '-' :: .word "se" :: rest =>
    if w == "revoga" || w == "revogam" || w == "revogando" then some rest else none
  | .word "revoga" :: rest => some rest
  | _ => none

private def consumirDisposicoesContrarioEspecialmente : List Tok → Option (List Tok)
  | .word w :: rest =>
    let rest1 :=
      if w == "revogando" then
        match rest with
        | .sym '-' :: .word "se" :: r => r
        | r => r
      else rest
    if w == "revogada" || w == "revogadas" || w == "revogando" then
      match rest1 with
      | .word "as" :: .word "disposicoes" :: .word "em" :: .word "contrario" :: rest2 =>
        match pularVirgula rest2 with
        | .word "especialmente" :: rest3 => some rest3
        | .word "em" :: .word "especial" :: rest3 => some rest3
        | _ => none
      | _ => none
    else none
  | _ => none

private def pularModificadorIntegral (ts : List Tok) : List Tok :=
  let ts1 := pularVirgula ts
  let ts2 :=
    match ts1 with
    | .word "na" :: .word "integra" :: r => r
    | .word "integralmente" :: r => r
    | .word "em" :: .word "seu" :: .word "inteiro" :: .word "teor" :: r => r
    | .word "em" :: .word "sua" :: .word "totalidade" :: r => r
    | .word "totalmente" :: r => r
    | r => r
  pularVirgula ts2

private def pularArtigoDefinido : List Tok → List Tok
  | .word "a" :: rest => rest
  | .word "o" :: rest => rest
  | ts => ts

/-- Decodifica estritamente uma cláusula operativa de revogação (norma integral ou artigo). -/
def decodificarClausulaRevogacao (s : String) : Option EventoRevogacaoDecodificado :=
  let ts0 := tokenizarTexto s
  -- Primeiro tenta revogação de artigo específico
  match consumirVerboRevogacao ts0 with
  | some rest1 =>
    let restArt := pularArtigoDefinido rest1
    match consumirArtigo restArt with
    | some (art, rest2) =>
      match consumirPreposicaoDoDa (pularVirgula rest2) with
      | some rest3 =>
        match consumirRefLei rest3 with
        | some (chave, dataEsc, []) =>
          some { alvo := chave, artigo := art, dataEscrita := dataEsc, origem := .clausulaOperativa }
        | _ => none
      | none => none
    | none =>
      -- Revogação integral de norma
      let restNorm := pularArtigoDefinido (pularModificadorIntegral rest1)
      match consumirRefLei restNorm with
      | some (chave, dataEsc, []) =>
        some { alvo := chave, artigo := 0, dataEscrita := dataEsc, origem := .clausulaOperativa }
      | _ => none
  | none =>
    match consumirDisposicoesContrarioEspecialmente ts0 with
    | some rest1 =>
      let restNorm := pularArtigoDefinido (pularModificadorIntegral rest1)
      match consumirRefLei restNorm with
      | some (chave, dataEsc, []) =>
        some { alvo := chave, artigo := 0, dataEscrita := dataEsc, origem := .clausulaOperativa }
      | _ => none
    | none => none

/-- Decodifica separadamente um cabeçalho consolidado parentetizado:
    `(Revogada pela Lei Complementar nº 12/2001)`. Rejeita cabeçalhos truncados. -/
def decodificarCabecalhoRevogacao (s : String) : Option EventoRevogacaoDecodificado :=
  match tokenizarTexto s with
  | .sym '(' :: .word rev :: .word prep :: rest =>
    if (rev == "revogada" || rev == "revogado") && (prep == "pela" || prep == "pelo") then
      match consumirRefLei rest with
      | some (chave, dataEsc, [.sym ')']) =>
        some { alvo := chave, artigo := 0, dataEscrita := dataEsc, origem := .cabecalhoConsolidado }
      | _ => none
    else none
  | _ => none

/-- Decodifica cláusula de emenda de artigo (`altera / dá nova redação ao art. X da Lei Y`),
    para distinguir emendas que preservam o artigo de cláusulas de revogação. -/
def decodificarClausulaEmenda (s : String) : Option (ChaveNorma × Desig) :=
  let ts0 := tokenizarTexto s
  let rest? :=
    match ts0 with
    | .word "altera" :: r | .word "alteram" :: r | .word "modifica" :: r | .word "modificam" :: r =>
      some (pularArtigoDefinido r)
    | .word "da" :: .word "nova" :: .word "redacao" :: .word "ao" :: r => some r
    | .word "da" :: .word "nova" :: .word "redacao" :: .word "a" :: r => some (pularArtigoDefinido r)
    | _ => none
  match rest? with
  | some r1 =>
    match consumirArtigo r1 with
    | some (art, r2) =>
      match consumirPreposicaoDoDa (pularVirgula r2) with
      | some r3 =>
        match consumirRefLei r3 with
        | some (chave, _, []) => some (chave, art)
        | _ => none
      | none => none
    | none => none
  | none => none

/-- Decodifica estritamente um cabeçalho de artigo (`Art. 1º`, `Art. 14-A.`, `Artigo 10.`). -/
def decodificarCabecalhoArtigo (s : String) : Option Desig :=
  match consumirArtigo (tokenizarTexto s) with
  | some (desig, []) => some desig
  | some (desig, [.sym '.']) => some desig
  | some (desig, [.sym ',']) => some desig
  | some (desig, [.sym '-']) => some desig
  | some (desig, [.sym '–']) => some desig
  | some (desig, [.sym '—']) => some desig
  | _ => none

/-- Verifica se o trecho corresponde a cláusula de encerramento/vigência de norma. -/
def decodificarClausulaEncerramento (s : String) : Bool :=
  let ws := (tokenizarTexto s).filterMap fun
    | .word w => some w
    | _ => none
  ws.any (fun w => w == "vigor" || w == "vigorar" || w == "publicacao" || w == "revogam" || w == "revogadas")

/-! ## Decodificador JSON redutível limitado (sem `Lean.Json.parse`) -/

/-- Valor JSON do subconjunto canônico usado por catálogo, votações e configuração de quórum. -/
inductive JVal where
  | null
  | bool (b : Bool)
  | nat (n : Nat)
  | negInt (n : Nat)
  | str (s : String)
  | arr (xs : List JVal)
  | obj (kvs : List (String × JVal))
deriving Repr

private def hexDigito (c : Char) : Option Nat :=
  if '0' ≤ c && c ≤ '9' then some (c.toNat - '0'.toNat)
  else if 'a' ≤ c && c ≤ 'f' then some (c.toNat - 'a'.toNat + 10)
  else if 'A' ≤ c && c ≤ 'F' then some (c.toNat - 'A'.toNat + 10)
  else none

private def pularEspacosJson : List Char → List Char
  | c :: rest => if ehEspaco c then pularEspacosJson rest else c :: rest
  | [] => []

private def lerStringJson (cs : List Char) : Option (String × List Char) :=
  match cs with
  | '"' :: rest =>
    let rec go : List Char → List Char → Option (String × List Char)
      | [], _ => none
      | '"' :: tail, acc => some (String.ofList acc.reverse, tail)
      | '\\' :: esc :: tail, acc =>
        match esc with
        | '"' => go tail ('"' :: acc)
        | '\\' => go tail ('\\' :: acc)
        | '/' => go tail ('/' :: acc)
        | 'b' => go tail (Char.ofNat 8 :: acc)
        | 'f' => go tail (Char.ofNat 12 :: acc)
        | 'n' => go tail ('\n' :: acc)
        | 'r' => go tail ('\r' :: acc)
        | 't' => go tail ('\t' :: acc)
        | 'u' =>
          match tail with
          | h1 :: h2 :: h3 :: h4 :: tail2 =>
            match hexDigito h1, hexDigito h2, hexDigito h3, hexDigito h4 with
            | some d1, some d2, some d3, some d4 =>
              let code := d1 * 4096 + d2 * 256 + d3 * 16 + d4
              go tail2 (Char.ofNat code :: acc)
            | _, _, _, _ => none
          | _ => none
        | _ => none
      | c :: tail, acc =>
        if c.toNat < 0x20 then none else go tail (c :: acc)
    go rest []
  | _ => none

private def lerDigitosEstritos (cs : List Char) : Option (Nat × List Char) :=
  match cs with
  | '0' :: d :: _ => if ehDigito d then none else some (0, cs.tail)
  | '0' :: tail => some (0, tail)
  | c :: tail =>
    match digitoNat c with
    | none => none
    | some d0 =>
      let rec go : List Char → Nat → Nat × List Char
        | x :: rest, acc =>
          match digitoNat x with
          | some d => go rest (acc * 10 + d)
          | none => (acc, x :: rest)
        | [], acc => (acc, [])
      some (go tail d0)
  | [] => none

private def lerNumeroJson (cs : List Char) : Option (JVal × List Char) :=
  let (isNeg, rest0) :=
    match cs with
    | '-' :: tail => (true, tail)
    | _ => (false, cs)
  match lerDigitosEstritos rest0 with
  | none => none
  | some (n, rest1) =>
    -- Rejeita ponto decimal ou expoente como natural/inteiro estrito
    match rest1 with
    | '.' :: _ | 'e' :: _ | 'E' :: _ => none
    | _ => some (if isNeg then .negInt n else .nat n, rest1)

private def chaveJaExiste (k : String) : List (String × JVal) → Bool
  | [] => false
  | (k', _) :: rest => if k == k' then true else chaveJaExiste k rest

private def lerValorJsonFuel : Nat → List Char → Option (JVal × List Char)
  | 0, _ => none
  | fuel + 1, cs0 =>
    let cs := pularEspacosJson cs0
    match cs with
    | 'n' :: 'u' :: 'l' :: 'l' :: rest => some (.null, rest)
    | 't' :: 'r' :: 'u' :: 'e' :: rest => some (.bool true, rest)
    | 'f' :: 'a' :: 'l' :: 's' :: 'e' :: rest => some (.bool false, rest)
    | '"' :: _ =>
      match lerStringJson cs with
      | some (s, rest) => some (.str s, rest)
      | none => none
    | '[' :: rest =>
      let rest1 := pularEspacosJson rest
      match rest1 with
      | ']' :: tail => some (.arr [], tail)
      | _ => lerElementosArray fuel rest1 []
    | '{' :: rest =>
      let rest1 := pularEspacosJson rest
      match rest1 with
      | '}' :: tail => some (.obj [], tail)
      | _ => lerCamposObjeto fuel rest1 []
    | _ => lerNumeroJson cs
where
  lerElementosArray : Nat → List Char → List JVal → Option (JVal × List Char)
    | 0, _, _ => none
    | fuel + 1, cs, acc =>
      match lerValorJsonFuel fuel cs with
      | none => none
      | some (v, rest) =>
        match pularEspacosJson rest with
        | ',' :: tail => lerElementosArray fuel tail (v :: acc)
        | ']' :: tail => some (.arr (v :: acc).reverse, tail)
        | _ => none
  lerCamposObjeto : Nat → List Char → List (String × JVal) → Option (JVal × List Char)
    | 0, _, _ => none
    | fuel + 1, cs, acc =>
      match lerStringJson (pularEspacosJson cs) with
      | none => none
      | some (k, rest1) =>
        if chaveJaExiste k acc then none
        else
          match pularEspacosJson rest1 with
          | ':' :: rest2 =>
            match lerValorJsonFuel fuel rest2 with
            | none => none
            | some (v, rest3) =>
              match pularEspacosJson rest3 with
              | ',' :: tail => lerCamposObjeto fuel tail ((k, v) :: acc)
              | '}' :: tail => some (.obj ((k, v) :: acc).reverse, tail)
              | _ => none
          | _ => none

/-- Decodifica um documento JSON completo no subconjunto canônico (rejeita chaves duplicadas e sobra). -/
def decodificarJson (s : String) : Option JVal :=
  let cs := s.toList
  match lerValorJsonFuel (cs.length + 2) cs with
  | some (v, rest) =>
    if (pularEspacosJson rest).isEmpty then some v else none
  | none => none

/-- Consulta um campo em uma lista de pares chave/valor JSON. -/
def JVal.campoObj (kvs : List (String × JVal)) (chave : String) : Option JVal :=
  match kvs with
  | [] => none
  | (k, v) :: rest => if k == chave then some v else JVal.campoObj rest chave

def JVal.comoObj : JVal → Option (List (String × JVal))
  | .obj kvs => some kvs
  | _ => none

def JVal.comoStr : JVal → Option String
  | .str s => some s
  | _ => none

def JVal.comoNat : JVal → Option Nat
  | .nat n => some n
  | _ => none

/-- Decodifica um campo de catálogo `"<campo>":<valor>`, exigindo que `ev.ponteiroJson == "/<campo>"`. -/
def decodificarCampoCatalogo (ev : FonteTrecho) (campoEsperado : String) : Option JVal :=
  if ev.tipoFonte != .catalogoSapl then none
  else if ev.ponteiroJson != "/" ++ campoEsperado then none
  else if ev.sha256.isEmpty then none
  else
    let cs := ev.trechoExato.toList
    match lerStringJson (pularEspacosJson cs) with
    | none => none
    | some (k, rest1) =>
      if k != campoEsperado then none
      else
        match pularEspacosJson rest1 with
        | ':' :: rest2 =>
          match lerValorJsonFuel (rest2.length + 2) rest2 with
          | some (v, rest3) =>
            if (pularEspacosJson rest3).isEmpty then some v else none
          | none => none
        | _ => none

/-! ## Vínculo de identidade de registro do catálogo SAPL -/

/-- Conjunto de trechos de campos do mesmo registro de catálogo SAPL. -/
structure EvidenciaCatalogo where
  evSourceId : FonteTrecho
  evUrn : FonteTrecho
  evTipoSigla : FonteTrecho
  evNumero : FonteTrecho
  evAno : FonteTrecho
  evData : FonteTrecho
  evDataPublicacao : Option FonteTrecho := none
  evMateriaId : Option FonteTrecho := none
deriving Repr, DecidableEq

/-- Metadados decodificados e vinculados de um registro do catálogo SAPL. -/
structure RegistroCatalogo where
  sourceId : Nat
  urn : String
  tipoSiglaRaw : String
  numeroRaw : String
  chave : ChaveNorma
  dataSancao : Option Dia
  dataPublicacao : Option Dia
  materiaId : Option Nat
deriving Repr, DecidableEq

private def mesmoRegistroCatalogo (base ev : FonteTrecho) : Bool :=
  ev.tipoFonte == .catalogoSapl &&
  ev.sourceId == base.sourceId &&
  ev.urn == base.urn &&
  ev.snapshot == base.snapshot &&
  ev.sha256 == base.sha256 &&
  !ev.sha256.isEmpty

private def decodificarDataCampoOpcional (v : JVal) : Option (Option Dia) :=
  match v with
  | .null => some none
  | .str "" => some none
  | .str s =>
    match decodificarIsoData s with
    | some d => some (some d)
    | none => none
  | _ => none

private def decodificarNatPosOpcional (v : JVal) : Option (Option Nat) :=
  match v with
  | .null => some none
  | .nat n => if n > 0 then some (some n) else none
  | _ => none

/-- Decodifica e amarra todos os campos de um mesmo registro do catálogo SAPL. -/
def decodificarRegistroCatalogo (ec : EvidenciaCatalogo) : Option RegistroCatalogo :=
  let base := ec.evSourceId
  let expectedSnap := "catalog.json?source_id=" ++ toString base.sourceId
  if base.sourceId == 0 || base.urn.isEmpty || base.snapshot != expectedSnap || base.sha256.isEmpty then
    none
  else if !mesmoRegistroCatalogo base ec.evUrn ||
          !mesmoRegistroCatalogo base ec.evTipoSigla ||
          !mesmoRegistroCatalogo base ec.evNumero ||
          !mesmoRegistroCatalogo base ec.evAno ||
          !mesmoRegistroCatalogo base ec.evData then
    none
  else
    let pubOk := match ec.evDataPublicacao with
      | none => true
      | some ev => mesmoRegistroCatalogo base ev
    let matOk := match ec.evMateriaId with
      | none => true
      | some ev => mesmoRegistroCatalogo base ev
    if !pubOk || !matOk then none
    else
      match decodificarCampoCatalogo ec.evSourceId "source_id",
            decodificarCampoCatalogo ec.evUrn "urn",
            decodificarCampoCatalogo ec.evTipoSigla "tipo_sigla",
            decodificarCampoCatalogo ec.evNumero "numero",
            decodificarCampoCatalogo ec.evAno "ano",
            decodificarCampoCatalogo ec.evData "data" with
      | some (.nat sid), some (.str urnStr), some (.str tipoStr), some (.str numStr), some (.nat ano), some jData =>
        if sid != base.sourceId || urnStr != base.urn then none
        else
          match TipoNormaSigla.deString tipoStr, decodificarNumeroNorma numStr, decodificarDataCampoOpcional jData with
          | some tipo, some numero, some dataSanc =>
            let dataPub? : Option (Option Dia) :=
              match ec.evDataPublicacao with
              | none => some none
              | some evPub =>
                match decodificarCampoCatalogo evPub "data_publicacao" with
                | some jPub => decodificarDataCampoOpcional jPub
                | none => none
            let matId? : Option (Option Nat) :=
              match ec.evMateriaId with
              | none => some none
              | some evMat =>
                match decodificarCampoCatalogo evMat "materia_id" with
                | some jMat => decodificarNatPosOpcional jMat
                | none => none
            match dataPub?, matId? with
            | some dataPub, some matId =>
              some {
                sourceId := sid
                urn := urnStr
                tipoSiglaRaw := tipoStr
                numeroRaw := numStr
                chave := { tipo := tipo, numero := numero, ano := ano }
                dataSancao := dataSanc
                dataPublicacao := dataPub
                materiaId := matId
              }
            | _, _ => none
          | _, _, _ => none
      | _, _, _, _, _, _ => none

/-! ## Predicados verificados no kernel para remissões e histórico de revogação -/

private def trechoPertenceAoRegistro (ev : FonteTrecho) (reg : RegistroCatalogo) : Bool :=
  ev.tipoFonte == .textoExtraido &&
  ev.sourceId == reg.sourceId &&
  ev.urn == reg.urn &&
  !ev.sha256.isEmpty

private def dataEscritaConfereComCatalogo (dataEsc : Option Dia) (alvo : RegistroCatalogo) : Bool :=
  match dataEsc with
  | none => true
  | some d => alvo.dataSancao == some d

private def extrairDataPorBase (reg : RegistroCatalogo) (base : BaseData) : Option Dia :=
  match base with
  | .sancaoCatalogo => reg.dataSancao
  | .publicacaoEvidenciada => reg.dataPublicacao
  | .vigenciaExpressa => none
  | .desconhecida => none

/-- Verifica `remissao_norma_revogada` diretamente a partir dos trechos-fonte e registros de catálogo. -/
def checkRemissaoNormaRevogada
    (evRemissao : FonteTrecho)
    (catOrigem catAlvo : EvidenciaCatalogo)
    (evRevogacao : FonteTrecho)
    (catRevogadora : EvidenciaCatalogo)
    (baseData : BaseData)
    (dataCorte : Dia)
    (artigoEsperado paragrafoEsperado : Desig)
    (resultadoEsperado : ResultadoTemporal) : Bool :=
  if resultadoEsperado != .jaQuebradaNaOrigem && resultadoEsperado != .quebrouEmVida then false
  else
    match decodificarRegistroCatalogo catOrigem,
          decodificarRegistroCatalogo catAlvo,
          decodificarRegistroCatalogo catRevogadora,
          decodificarCitacao evRemissao.trechoExato,
          decodificarClausulaRevogacao evRevogacao.trechoExato with
    | some orig, some alvo, some revog, some cit, some evRev =>
      if !trechoPertenceAoRegistro evRemissao orig || !trechoPertenceAoRegistro evRevogacao revog then false
      else if orig.urn == alvo.urn || orig.urn == revog.urn || alvo.urn == revog.urn then false
      else if cit.alvo != alvo.chave || cit.artigo != artigoEsperado || cit.paragrafo != paragrafoEsperado then false
      else if !dataEscritaConfereComCatalogo cit.dataEscrita alvo then false
      else if evRev.origem != .clausulaOperativa || evRev.artigo != 0 || evRev.alvo != alvo.chave then false
      else if !dataEscritaConfereComCatalogo evRev.dataEscrita alvo then false
      else
        match extrairDataPorBase orig baseData, extrairDataPorBase revog baseData with
        | some dOrig, some dRev =>
          let evento : EventoDatado := {
            emissorUrn := revog.urn
            alvoUrn := alvo.urn
            artigo := 0
            tipo := .revogacaoIntegral
            data := dRev
            baseData := baseData
          }
          avaliarNormaIntegralEm orig.urn alvo.urn dOrig dataCorte [evento] == resultadoEsperado
        | _, _ => false
    | _, _, _, _, _ => false

def RemissaoNormaRevogadaConfere
    (evRemissao : FonteTrecho)
    (catOrigem catAlvo : EvidenciaCatalogo)
    (evRevogacao : FonteTrecho)
    (catRevogadora : EvidenciaCatalogo)
    (baseData : BaseData)
    (dataCorte : Dia)
    (artigoEsperado paragrafoEsperado : Desig)
    (resultadoEsperado : ResultadoTemporal) : Prop :=
  checkRemissaoNormaRevogada evRemissao catOrigem catAlvo evRevogacao catRevogadora
    baseData dataCorte artigoEsperado paragrafoEsperado resultadoEsperado = true

instance (evRemissao : FonteTrecho) (catOrigem catAlvo : EvidenciaCatalogo)
    (evRevogacao : FonteTrecho) (catRevogadora : EvidenciaCatalogo)
    (baseData : BaseData) (dataCorte : Dia)
    (artigoEsperado paragrafoEsperado : Desig) (resultadoEsperado : ResultadoTemporal) :
    Decidable (RemissaoNormaRevogadaConfere evRemissao catOrigem catAlvo evRevogacao catRevogadora
      baseData dataCorte artigoEsperado paragrafoEsperado resultadoEsperado) :=
  inferInstanceAs (Decidable (_ = true))

/-- Verifica `remissao_futura` a partir da citação exata e dos registros de catálogo de origem e alvo. -/
def checkRemissaoFutura
    (evRemissao : FonteTrecho)
    (catOrigem catAlvo : EvidenciaCatalogo)
    (artigoEsperado paragrafoEsperado : Desig)
    (dataOrigemEsperada dataAlvoEsperada : Dia) : Bool :=
  if !BrLaw.Regras.remissaoFutura dataOrigemEsperada dataAlvoEsperada then false
  else
  match decodificarRegistroCatalogo catOrigem,
        decodificarRegistroCatalogo catAlvo,
        decodificarCitacao evRemissao.trechoExato with
  | some orig, some alvo, some cit =>
    if !trechoPertenceAoRegistro evRemissao orig then false
    else if orig.urn == alvo.urn then false
    else if cit.alvo != alvo.chave || cit.artigo != artigoEsperado || cit.paragrafo != paragrafoEsperado then false
    else if !dataEscritaConfereComCatalogo cit.dataEscrita alvo then false
    else if orig.chave.ano ≥ alvo.chave.ano then false
    else
      match orig.dataSancao, alvo.dataSancao with
      | some dOrig, some dAlvo =>
        dOrig == dataOrigemEsperada &&
        dAlvo == dataAlvoEsperada &&
        BrLaw.Regras.remissaoFutura dOrig dAlvo
      | _, _ => false
  | _, _, _ => false

def RemissaoFuturaConfere
    (evRemissao : FonteTrecho)
    (catOrigem catAlvo : EvidenciaCatalogo)
    (artigoEsperado paragrafoEsperado : Desig)
    (dataOrigemEsperada dataAlvoEsperada : Dia) : Prop :=
  checkRemissaoFutura evRemissao catOrigem catAlvo artigoEsperado paragrafoEsperado
    dataOrigemEsperada dataAlvoEsperada = true

instance (evRemissao : FonteTrecho) (catOrigem catAlvo : EvidenciaCatalogo)
    (artigoEsperado paragrafoEsperado : Desig) (dataOrigemEsperada dataAlvoEsperada : Dia) :
    Decidable (RemissaoFuturaConfere evRemissao catOrigem catAlvo artigoEsperado paragrafoEsperado
      dataOrigemEsperada dataAlvoEsperada) :=
  inferInstanceAs (Decidable (_ = true))

/-- Verifica `revogacao_duplicada` a partir de duas cláusulas operativas de emissores distintos
    e dos registros de catálogo do alvo e de ambas as revogadoras. -/
def checkRevogacaoDuplicada
    (catAlvo : EvidenciaCatalogo)
    (evPrimeira : FonteTrecho) (catPrimeira : EvidenciaCatalogo)
    (evSegunda : FonteTrecho) (catSegunda : EvidenciaCatalogo)
    (baseData : BaseData)
    (primeiraEsperada segundaEsperada : Dia) : Bool :=
  if !BrLaw.Regras.revogacaoDuplicada primeiraEsperada segundaEsperada then false
  else
  match decodificarRegistroCatalogo catAlvo,
        decodificarRegistroCatalogo catPrimeira,
        decodificarRegistroCatalogo catSegunda,
        decodificarClausulaRevogacao evPrimeira.trechoExato,
        decodificarClausulaRevogacao evSegunda.trechoExato with
  | some alvo, some r1Cat, some r2Cat, some r1, some r2 =>
    if !trechoPertenceAoRegistro evPrimeira r1Cat || !trechoPertenceAoRegistro evSegunda r2Cat then false
    else if r1.origem != .clausulaOperativa || r2.origem != .clausulaOperativa then false
    else if r1.artigo != 0 || r2.artigo != 0 then false
    else if r1.alvo != alvo.chave || r2.alvo != alvo.chave then false
    else if !dataEscritaConfereComCatalogo r1.dataEscrita alvo || !dataEscritaConfereComCatalogo r2.dataEscrita alvo then false
    else
      match extrairDataPorBase r1Cat baseData, extrairDataPorBase r2Cat baseData with
      | some d1, some d2 =>
        let e1 : EventoDatado := {
          emissorUrn := r1Cat.urn, alvoUrn := alvo.urn, artigo := 0,
          tipo := .revogacaoIntegral, data := d1, baseData := baseData
        }
        let e2 : EventoDatado := {
          emissorUrn := r2Cat.urn, alvoUrn := alvo.urn, artigo := 0,
          tipo := .revogacaoIntegral, data := d2, baseData := baseData
        }
        d1 == primeiraEsperada && d2 == segundaEsperada && revogacaoDuplicadaEventos e1 e2
      | _, _ => false
  | _, _, _, _, _ => false

def RevogacaoDuplicadaConfere
    (catAlvo : EvidenciaCatalogo)
    (evPrimeira : FonteTrecho) (catPrimeira : EvidenciaCatalogo)
    (evSegunda : FonteTrecho) (catSegunda : EvidenciaCatalogo)
    (baseData : BaseData)
    (primeiraEsperada segundaEsperada : Dia) : Prop :=
  checkRevogacaoDuplicada catAlvo evPrimeira catPrimeira evSegunda catSegunda
    baseData primeiraEsperada segundaEsperada = true

instance (catAlvo : EvidenciaCatalogo)
    (evPrimeira : FonteTrecho) (catPrimeira : EvidenciaCatalogo)
    (evSegunda : FonteTrecho) (catSegunda : EvidenciaCatalogo)
    (baseData : BaseData) (primeiraEsperada segundaEsperada : Dia) :
    Decidable (RevogacaoDuplicadaConfere catAlvo evPrimeira catPrimeira evSegunda catSegunda
      baseData primeiraEsperada segundaEsperada) :=
  inferInstanceAs (Decidable (_ = true))

/-- Verifica `remissao_artigo_revogado` a partir da citação, do cabeçalho do artigo no alvo
    e de cláusula operativa datada de revogação do artigo. -/
def checkRemissaoArtigoRevogado
    (evRemissao : FonteTrecho) (catOrigem : EvidenciaCatalogo)
    (evArtigoAlvo : FonteTrecho) (catAlvo : EvidenciaCatalogo)
    (evRevogacaoArtigo : FonteTrecho) (catRevogadora : EvidenciaCatalogo)
    (baseData : BaseData) (dataCorte : Dia)
    (artigoEsperado paragrafoEsperado : Desig)
    (resultadoEsperado : ResultadoTemporal) : Bool :=
  if artigoEsperado == 0 then false
  else if resultadoEsperado != .jaQuebradaNaOrigem && resultadoEsperado != .quebrouEmVida then false
  else
    match decodificarRegistroCatalogo catOrigem,
          decodificarRegistroCatalogo catAlvo,
          decodificarRegistroCatalogo catRevogadora,
          decodificarCitacao evRemissao.trechoExato,
          decodificarCabecalhoArtigo evArtigoAlvo.trechoExato,
          decodificarClausulaRevogacao evRevogacaoArtigo.trechoExato with
    | some orig, some alvo, some revog, some cit, some artBase, some evRev =>
      if !trechoPertenceAoRegistro evRemissao orig ||
         !trechoPertenceAoRegistro evArtigoAlvo alvo ||
         !trechoPertenceAoRegistro evRevogacaoArtigo revog then false
      else if orig.urn == alvo.urn || orig.urn == revog.urn || alvo.urn == revog.urn then false
      else if cit.alvo != alvo.chave || cit.artigo != artigoEsperado || cit.paragrafo != paragrafoEsperado then false
      else if !dataEscritaConfereComCatalogo cit.dataEscrita alvo then false
      else if artBase != artigoEsperado then false
      else if evRev.origem != .clausulaOperativa || evRev.alvo != alvo.chave || evRev.artigo != artigoEsperado then false
      else if !dataEscritaConfereComCatalogo evRev.dataEscrita alvo then false
      else
        match extrairDataPorBase orig baseData, extrairDataPorBase revog baseData with
        | some dOrig, some dRev =>
          let evento : EventoDatado := {
            emissorUrn := revog.urn
            alvoUrn := alvo.urn
            artigo := artigoEsperado
            tipo := .revogacaoArtigo
            data := dRev
            baseData := baseData
          }
          avaliarArtigoEm orig.urn alvo.urn artigoEsperado true dOrig dataCorte [evento] == resultadoEsperado
        | _, _ => false
    | _, _, _, _, _, _ => false

def RemissaoArtigoRevogadoConfere
    (evRemissao : FonteTrecho) (catOrigem : EvidenciaCatalogo)
    (evArtigoAlvo : FonteTrecho) (catAlvo : EvidenciaCatalogo)
    (evRevogacaoArtigo : FonteTrecho) (catRevogadora : EvidenciaCatalogo)
    (baseData : BaseData) (dataCorte : Dia)
    (artigoEsperado paragrafoEsperado : Desig)
    (resultadoEsperado : ResultadoTemporal) : Prop :=
  checkRemissaoArtigoRevogado evRemissao catOrigem evArtigoAlvo catAlvo evRevogacaoArtigo catRevogadora
    baseData dataCorte artigoEsperado paragrafoEsperado resultadoEsperado = true

instance (evRemissao : FonteTrecho) (catOrigem : EvidenciaCatalogo)
    (evArtigoAlvo : FonteTrecho) (catAlvo : EvidenciaCatalogo)
    (evRevogacaoArtigo : FonteTrecho) (catRevogadora : EvidenciaCatalogo)
    (baseData : BaseData) (dataCorte : Dia)
    (artigoEsperado paragrafoEsperado : Desig) (resultadoEsperado : ResultadoTemporal) :
    Decidable (RemissaoArtigoRevogadoConfere evRemissao catOrigem evArtigoAlvo catAlvo
      evRevogacaoArtigo catRevogadora baseData dataCorte artigoEsperado paragrafoEsperado
      resultadoEsperado) :=
  inferInstanceAs (Decidable (_ = true))

private def inserirArtigoATree : ATree → Desig → ATree
  | .leaf, d =>
    .node .leaf {
      num := d, revogado := false, paragrafosEnumerados := false,
      paragrafos := .leaf, paragrafosRevogados := .leaf,
      incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf
    } .leaf
  | .node l a r, d =>
    if d < a.num then .node (inserirArtigoATree l d) a r
    else if a.num < d then .node l a (inserirArtigoATree r d)
    else .node l a r

private def decodificarCabecalhosOrdenados
    (alvo : RegistroCatalogo) (shaAlvo : String)
    (evs : List FonteTrecho) (prevFim : Nat) : Option (List Desig × Nat) :=
  match evs with
  | [] => some ([], prevFim)
  | ev :: rest =>
    if !trechoPertenceAoRegistro ev alvo || ev.sha256 != shaAlvo then none
    else if ev.inicio < prevFim || ev.fim < ev.inicio then none
    else
      match decodificarCabecalhoArtigo ev.trechoExato with
      | none => none
      | some d =>
        match decodificarCabecalhosOrdenados alvo shaAlvo rest ev.fim with
        | none => none
        | some (ds, lastFim) => some (d :: ds, lastFim)

/-- Verifica `remissao_artigo_inexistente` sobre o conjunto evidenciado de cabeçalhos de artigos
    e cláusula de encerramento do snapshot articulado do alvo. -/
def checkRemissaoArtigoInexistente
    (evRemissao : FonteTrecho) (catOrigem catAlvo : EvidenciaCatalogo)
    (evCabecalhosAlvo : List FonteTrecho)
    (evEncerramentoAlvo : FonteTrecho)
    (artigoEsperado paragrafoEsperado : Desig) : Bool :=
  if artigoEsperado == 0 || evCabecalhosAlvo.length < 3 then false
  else
    match decodificarRegistroCatalogo catOrigem,
          decodificarRegistroCatalogo catAlvo,
          decodificarCitacao evRemissao.trechoExato with
    | some orig, some alvo, some cit =>
      if !trechoPertenceAoRegistro evRemissao orig then false
      else if !trechoPertenceAoRegistro evEncerramentoAlvo alvo then false
      else if orig.urn == alvo.urn then false
      else if cit.alvo != alvo.chave || cit.artigo != artigoEsperado || cit.paragrafo != paragrafoEsperado then false
      else if !dataEscritaConfereComCatalogo cit.dataEscrita alvo then false
      else if !decodificarClausulaEncerramento evEncerramentoAlvo.trechoExato then false
      else
        match decodificarCabecalhosOrdenados alvo evEncerramentoAlvo.sha256 evCabecalhosAlvo 0 with
        | none => false
        | some (desigs, lastFim) =>
          if evEncerramentoAlvo.fim < lastFim then false
          else
            let atree := desigs.foldl inserirArtigoATree .leaf
            let norma : Norma := {
              revogada := false
              artigos := atree
              somenteOriginal := .leaf
              anexos := .leaf
              verificavel := true
              anexosOpacos := false
            }
            avaliar norma ⟨1, artigoEsperado, paragrafoEsperado, 0⟩ == .artigoInexistente
    | _, _, _ => false

def RemissaoArtigoInexistenteConfere
    (evRemissao : FonteTrecho) (catOrigem catAlvo : EvidenciaCatalogo)
    (evCabecalhosAlvo : List FonteTrecho)
    (evEncerramentoAlvo : FonteTrecho)
    (artigoEsperado paragrafoEsperado : Desig) : Prop :=
  checkRemissaoArtigoInexistente evRemissao catOrigem catAlvo evCabecalhosAlvo
    evEncerramentoAlvo artigoEsperado paragrafoEsperado = true

instance (evRemissao : FonteTrecho) (catOrigem catAlvo : EvidenciaCatalogo)
    (evCabecalhosAlvo : List FonteTrecho) (evEncerramentoAlvo : FonteTrecho)
    (artigoEsperado paragrafoEsperado : Desig) :
    Decidable (RemissaoArtigoInexistenteConfere evRemissao catOrigem catAlvo evCabecalhosAlvo
      evEncerramentoAlvo artigoEsperado paragrafoEsperado) :=
  inferInstanceAs (Decidable (_ = true))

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
