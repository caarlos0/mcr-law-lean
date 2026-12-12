import BrLaw.Evidencia.Base
import BrLaw.Regras.Estrutura

namespace BrLaw.Evidencia

/-- Tipo de cabeçalho estrutural legislativo reconhecido pelo scanner estrito. -/
inductive TipoCabecalho where
  | artigo
  | paragrafo
  | inciso
  | alinea
deriving Repr, DecidableEq

def TipoCabecalho.nivel : TipoCabecalho → Nat
  | .artigo => 0
  | .paragrafo => 1
  | .inciso => 2
  | .alinea => 3

/-- Limite máximo de codepoints aceito por recorte estrutural verificado no kernel. -/
def maxCodepointsRecorte : Nat := 8192

/-- Limite máximo de linhas físicas aceito por recorte estrutural verificado no kernel. -/
def maxLinhasRecorte : Nat := 256

private def ehEspacoHorizontal (c : Char) : Bool :=
  c == ' ' || c == '\t' || c == Char.ofNat 0xA0

/-! ## Decodificadores estritos de cabeçalhos estruturais (LC 95/1998) -/

private def pularEspacosH : List Char → List Char
  | c :: rest => if ehEspacoHorizontal c then pularEspacosH rest else c :: rest
  | [] => []

private def apararDireitaLinha (cs : List Char) : List Char :=
  let rec dropTrail : List Char → List Char
    | c :: rest => if ehEspacoHorizontal c || c == '\r' then dropTrail rest else c :: rest
    | [] => []
  (dropTrail cs.reverse).reverse

private def ehLetraMaiusculaAscii (c : Char) : Bool :=
  'A' ≤ c && c ≤ 'Z'

private def ehLetraMinusculaAscii (c : Char) : Bool :=
  'a' ≤ c && c ≤ 'z'

def ehDigitoAscii (c : Char) : Bool :=
  '0' ≤ c && c ≤ '9'

private def ehAlfanumLatina (c : Char) : Bool :=
  BrLaw.Texto.ehLetraLatina c || ehDigitoAscii c

private def minusculaSemAcento (c : Char) : Char :=
  match BrLaw.Texto.minusculaLatina c with
  | 'á' | 'à' | 'â' | 'ã' | 'ä' | 'å' => 'a'
  | 'é' | 'è' | 'ê' | 'ë' => 'e'
  | 'í' | 'ì' | 'î' | 'ï' => 'i'
  | 'ó' | 'ò' | 'ô' | 'õ' | 'ö' => 'o'
  | 'ú' | 'ù' | 'û' | 'ü' => 'u'
  | 'ç' => 'c'
  | 'ñ' => 'n'
  | 'ý' | 'ÿ' => 'y'
  | other => other

private def lerDigitos (cs : List Char) (maxLen : Nat) : Option (Nat × List Char) :=
  let rec go (rest : List Char) (count acc : Nat) : Option (Nat × List Char) :=
    match rest with
    | c :: tail =>
      match digitoNat c with
      | some d =>
        if count + 1 > maxLen then none
        else go tail (count + 1) (acc * 10 + d)
      | none =>
        if count == 0 then none else some (acc, c :: tail)
    | [] =>
      if count == 0 then none else some (acc, [])
  go cs 0 0

private def consumirPrefixoExato : List Char → List Char → Option (List Char)
  | [], rest => some rest
  | p :: ps, c :: cs => if p == c then consumirPrefixoExato ps cs else none
  | _, [] => none

private def consumirPrefixoSemAcento : List Char → List Char → Option (List Char)
  | [], rest => some rest
  | p :: ps, c :: cs =>
    if minusculaSemAcento c == p then consumirPrefixoSemAcento ps cs else none
  | _, [] => none

private def contemSublistaSemAcento (alvo : List Char) (texto : List Char) : Bool :=
  let rec go : List Char → Bool
    | [] => alvo.isEmpty
    | c :: rest =>
      match consumirPrefixoSemAcento alvo (c :: rest) with
      | some _ => true
      | none => go rest
  go texto

private def lerSufixoAcoplado (cs : List Char) : Option (Nat × List Char) :=
  match cs with
  | d :: c :: rest =>
    if d == '-' || d == '–' || d == '—' then
      if ehLetraMaiusculaAscii c then
        match rest with
        | nxt :: _ =>
          if ehAlfanumLatina nxt then none
          else some (c.toNat - 'A'.toNat + 1, rest)
        | [] => some (c.toNat - 'A'.toNat + 1, [])
      else if ehAlfanumLatina c || c == '-' || c == '–' || c == '—' then
        none
      else
        some (0, cs)
    else
      some (0, cs)
  | _ => some (0, cs)

private def ehDelimitadorPosCabecalho : List Char → Bool
  | [] => true
  | c :: _ =>
    c == '.' || c == ',' || c == ':' || c == ';' || c == '\r' ||
    ehEspacoHorizontal c || c == '–' || c == '—' || c == '-'

private def palavraInicialSemAcento (cs : List Char) : List Char :=
  let rec go : List Char → List Char → List Char
    | c :: rest, acc =>
      if BrLaw.Texto.ehLetraLatina c then go rest (minusculaSemAcento c :: acc)
      else acc.reverse
    | [], acc => acc.reverse
  go cs []

private def ehCitacaoArtigoAposVirgula (rest : List Char) : Bool :=
  let afterSpace := pularEspacosH rest
  match afterSpace with
  | ',' :: tail =>
    let afterComma := pularEspacosH tail
    match afterComma with
    | '§' :: _ => true
    | _ =>
      let w := palavraInicialSemAcento afterComma
      w == ['p', 'a', 'r'] || w == ['i', 'n', 'c', 'i', 's', 'o'] ||
      w == ['a', 'l', 'i', 'n', 'e', 'a']
  | _ => false

/-- Verifica se a linha tem a forma de citação/cabeçalho de tabela `Art. 2º, Par. 1º / § / inciso / alínea`. -/
private def ehCitacaoArtigoLinha (cs : List Char) : Bool :=
  let trimmed := pularEspacosH cs
  let afterPrefix :=
    match consumirPrefixoExato ['A', 'r', 't', 'i', 'g', 'o'] trimmed with
    | some r => some r
    | none => consumirPrefixoExato ['A', 'r', 't'] trimmed
  match afterPrefix with
  | none => false
  | some r0 =>
    let r1 := match r0 with | '.' :: t => pularEspacosH t | _ => pularEspacosH r0
    match lerDigitos r1 4 with
    | none => false
    | some (_, r2) =>
      let r3 := match pularEspacosH r2 with
        | 'º' :: t => t
        | '°' :: t => t
        | 'o' :: t => t
        | _ => r2
      ehCitacaoArtigoAposVirgula r3

private def temOcrOComPonto (cs : List Char) : Bool :=
  match cs with
  | c :: rest =>
    if ehEspacoHorizontal c then
      match pularEspacosH rest with
      | 'O' :: '.' :: _ => true
      | _ => false
    else false
  | [] => false

private def decodificarCabecalhoArtigoChars (cs : List Char) : Option Desig :=
  let trimmed := pularEspacosH cs
  let afterPrefix : Option (List Char) :=
    match consumirPrefixoExato ['A', 'r', 't', 'i', 'g', 'o'] trimmed with
    | some ('.' :: r) => some (pularEspacosH r)
    | some (c :: r) => if ehEspacoHorizontal c then some (pularEspacosH r) else none
    | _ =>
      match consumirPrefixoExato ['A', 'r', 't'] trimmed with
      | some ('.' :: r) => some (pularEspacosH r)
      | some (c :: r) => if ehEspacoHorizontal c then some (pularEspacosH r) else none
      | _ => none
  match afterPrefix with
  | none => none
  | some rDigits =>
    match lerDigitos rDigits 4 with
    | none => none
    | some (num, rAfterNum) =>
      if num == 0 then none
      else if temOcrOComPonto rAfterNum then none
      else
        let rAfterOrd :=
          match pularEspacosH rAfterNum with
          | 'º' :: t => t
          | '°' :: t => t
          | _ => rAfterNum
        match lerSufixoAcoplado rAfterOrd with
        | none => none
        | some (suf, rAfterSuf) =>
          if !ehDelimitadorPosCabecalho rAfterSuf then none
          else if ehCitacaoArtigoAposVirgula rAfterSuf then none
          else some (num * 100 + suf)

/-- Decodifica estritamente um cabeçalho de artigo em linha física (`Art.` / `Artigo` + dígitos +
    ordinal `º`/`°` opcional + sufixo acoplado `-A`..`-Z` opcional), rejeitando sufixos malformados
    (`Art. 12-l.`), ruído de OCR (`Art. 11 O.`, `Art. 1o`) e citações inline/tabela. -/
def decodificarCabecalhoArtigo (linha : String) : Option Desig :=
  decodificarCabecalhoArtigoChars (BrLaw.Texto.stringToChars linha)

private def ehPalavraReferenciaParagrafoUnico (w : List Char) : Bool :=
  w == ['d', 'o'] || w == ['d', 'a'] || w == ['d', 'o', 's'] || w == ['d', 'a', 's'] ||
  w == ['d', 'e', 's', 't', 'e'] || w == ['d', 'e', 's', 't', 'a'] ||
  w == ['d', 'e', 's', 't', 'e', 's'] || w == ['d', 'e', 's', 't', 'a', 's']

private def decodificarCabecalhoParagrafoChars (cs : List Char) : Option Desig :=
  let trimmed := pularEspacosH cs
  match trimmed with
  | '§' :: rest =>
    let rDigits := pularEspacosH rest
    match lerDigitos rDigits 3 with
    | none => none
    | some (num, rAfterNum) =>
      if num == 0 then none
      else
        let rAfterOrd :=
          match pularEspacosH rAfterNum with
          | 'º' :: t => t
          | '°' :: t => t
          | _ => rAfterNum
        match lerSufixoAcoplado rAfterOrd with
        | none => none
        | some (suf, rAfterSuf) =>
          if !ehDelimitadorPosCabecalho rAfterSuf then none
          else some (num * 100 + suf)
  | _ =>
    match consumirPrefixoSemAcento ['p', 'a', 'r', 'a', 'g', 'r', 'a', 'f', 'o'] trimmed with
    | some (c :: rest) =>
      if !ehEspacoHorizontal c then none
      else
        match consumirPrefixoSemAcento ['u', 'n', 'i', 'c', 'o'] (pularEspacosH rest) with
        | some rAfterUnico =>
          if !ehDelimitadorPosCabecalho rAfterUnico then none
          else
            let nextWord := palavraInicialSemAcento (pularEspacosH rAfterUnico)
            if ehPalavraReferenciaParagrafoUnico nextWord then none
            else some 1
        | none => none
    | _ => none

/-- Decodifica estritamente um cabeçalho de parágrafo em linha física (`Parágrafo único` /
    `Paragrafo unico` ou `§` + dígitos + `º`/`°` opcional + sufixo acoplado `-A`..`-Z` opcional). -/
def decodificarCabecalhoParagrafo (linha : String) : Option Desig :=
  decodificarCabecalhoParagrafoChars (BrLaw.Texto.stringToChars linha)

private def valorRomano : Char → Option Nat
  | 'I' => some 1
  | 'V' => some 5
  | 'X' => some 10
  | 'L' => some 50
  | 'C' => some 100
  | 'D' => some 500
  | 'M' => some 1000
  | _ => none

private def tabelaRomanaChars : List (Nat × List Char) :=
  [ (1000, ['M']), (900, ['C', 'M']), (500, ['D']), (400, ['C', 'D']),
    (100, ['C']), (90, ['X', 'C']), (50, ['L']), (40, ['X', 'L']),
    (10, ['X']), (9, ['I', 'X']), (5, ['V']), (4, ['I', 'V']), (1, ['I']) ]

private def repetirChars (cs : List Char) : Nat → List Char
  | 0 => []
  | n + 1 => cs ++ repetirChars cs n

private def natParaRomanoChars (n : Nat) : List Char :=
  let rec emitir (rem : Nat) : List (Nat × List Char) → List Char
    | [] => []
    | (v, sym) :: rest =>
      let q := rem / v
      repetirChars sym q ++ emitir (rem % v) rest
  emitir n tabelaRomanaChars

private def decodificarRomanoCanonicoChars (cs : List Char) : Option Nat :=
  if cs.isEmpty || cs.length > 15 then none
  else
    let rec mapVals : List Char → Option (List Nat)
      | [] => some []
      | c :: rest =>
        match valorRomano c, mapVals rest with
        | some v, some vs => some (v :: vs)
        | _, _ => none
    match mapVals cs with
    | none => none
    | some vals =>
      let rec foldSub (revVals : List Nat) (prev total : Nat) : Option Nat :=
        match revVals with
        | [] => some total
        | v :: rest =>
          if v < prev then
            if total < v then none
            else foldSub rest v (total - v)
          else
            foldSub rest v (total + v)
      match foldSub vals.reverse 0 0 with
      | none => none
      | some total =>
        if 1 ≤ total && total ≤ 3999 && natParaRomanoChars total == cs then some total
        else none

/-- Decodifica estritamente um algarismo romano canônico em maiúsculas no intervalo `1..3999`
    usando fold subtrativo e validação de ida-e-volta canônica. -/
def decodificarRomanoCanonico (s : String) : Option Nat :=
  decodificarRomanoCanonicoChars (BrLaw.Texto.stringToChars s)

private def lerRomanosMaiusculos (cs : List Char) : List Char × List Char :=
  let rec go : List Char → List Char → List Char × List Char
    | c :: rest, acc =>
      match valorRomano c with
      | some _ => go rest (c :: acc)
      | none => (acc.reverse, c :: rest)
    | [], acc => (acc.reverse, [])
  go cs []

private def ehFimOuEspacoH : List Char → Bool
  | [] => true
  | c :: _ => ehEspacoHorizontal c || c == '\r'

private def decodificarCabecalhoIncisoChars (cs : List Char) : Option Desig :=
  let trimmed := pularEspacosH cs
  let (romCs, rAfterRom) := lerRomanosMaiusculos trimmed
  if romCs.isEmpty || romCs.length > 15 then none
  else
    match rAfterRom with
    | nxt :: _ =>
      if ehAlfanumLatina nxt then none
      else
        match lerSufixoAcoplado rAfterRom with
        | none => none
        | some (suf, rAfterSuf) =>
          match pularEspacosH rAfterSuf with
          | delim :: rAfterDelim =>
            let ehDelimInciso :=
              delim == '-' || delim == '–' || delim == '—' || delim == '.' || delim == ')'
            if !ehDelimInciso || !ehFimOuEspacoH rAfterDelim then none
            else if delim == ')' && romCs.length == 1 && suf == 0 then none
            else
              match decodificarRomanoCanonicoChars romCs with
              | none => none
              | some val => some (val * 100 + suf)
          | [] => none
    | [] => none

/-- Decodifica estritamente um cabeçalho de inciso em linha física (`I -`, `II-A -`, `IV.`),
    rejeitando romanos não canônicos (`IIV`) e formas ambíguas de letra única com parêntese (`D)`). -/
def decodificarCabecalhoInciso (linha : String) : Option Desig :=
  decodificarCabecalhoIncisoChars (BrLaw.Texto.stringToChars linha)

private def decodificarCabecalhoAlineaChars (cs : List Char) : Option Desig :=
  let trimmed := pularEspacosH cs
  match trimmed with
  | ch :: rest =>
    if !ehLetraMinusculaAscii ch then none
    else
      match lerSufixoAcoplado rest with
      | none => none
      | some (suf, rAfterSuf) =>
        match rAfterSuf with
        | ')' :: rAfterParen =>
          if ehFimOuEspacoH rAfterParen then
            some ((ch.toNat - 'a'.toNat + 1) * 100 + suf)
          else none
        | _ => none
  | [] => none

/-- Decodifica estritamente um cabeçalho de alínea em linha física (`a) `, `b-A) `). -/
def decodificarCabecalhoAlinea (linha : String) : Option Desig :=
  decodificarCabecalhoAlineaChars (BrLaw.Texto.stringToChars linha)

/-! ## Scanner contíguo limitado de `FonteTrecho` e testemunhos estruturais -/

private def contemTresPontos : List Char → Bool
  | '.' :: '.' :: '.' :: _ => true
  | '…' :: _ => true
  | _ :: rest => contemTresPontos rest
  | [] => false

private def contemPalavraIsoladaSemAcento (alvo : List Char) (cs : List Char) : Bool :=
  let rec go (rest : List Char) (prevLetra : Bool) : Bool :=
    match rest with
    | [] => false
    | c :: tail =>
      let curLetra := BrLaw.Texto.ehLetraLatina c
      if !prevLetra && curLetra then
        match consumirPrefixoSemAcento alvo (c :: tail) with
        | some after =>
          match after with
          | nxt :: _ => if !BrLaw.Texto.ehLetraLatina nxt then true else go tail true
          | [] => true
        | none => go tail true
      else
        go tail curLetra
  go cs false

private def contemTruncamentoOuEmenda (cs : List Char) : Bool :=
  contemTresPontos cs ||
  contemPalavraIsoladaSemAcento ['o', 'm', 'i', 's', 's', 'i', 's'] cs ||
  contemPalavraIsoladaSemAcento ['i', 'l', 'e', 'g', 'i', 'v', 'e', 'l'] cs ||
  contemSublistaSemAcento ['s', 'e', 'g', 'u', 'i', 'n', 't', 'e', ' ', 'r', 'e', 'd', 'a', 'c', 'a', 'o', ':'] cs

private def contemMarcadorRevogado (cs : List Char) : Bool :=
  let rec go : List Char → Bool
    | [] => false
    | '(' :: rest =>
      let w := palavraInicialSemAcento (pularEspacosH rest)
      if w == ['r', 'e', 'v', 'o', 'g', 'a', 'd', 'o'] ||
         w == ['r', 'e', 'v', 'o', 'g', 'a', 'd', 'a'] ||
         w == ['v', 'e', 't', 'a', 'd', 'o'] ||
         w == ['v', 'e', 't', 'a', 'd', 'a'] ||
         w == ['s', 'u', 'p', 'r', 'i', 'm', 'i', 'd', 'o'] ||
         w == ['s', 'u', 'p', 'r', 'i', 'm', 'i', 'd', 'a'] then
        true
      else
        go rest
    | _ :: rest => go rest
  go cs

private def ehPontuacaoInicialAssinatura (c : Char) : Bool :=
  ehEspacoHorizontal c || c == '\'' || c == '"' || c == '.' || c == ',' ||
  c == ';' || c == ':' || c == '|' || c == '-' || c == '`'

private def pularPontuacaoAssinatura : List Char → List Char
  | c :: rest => if ehPontuacaoInicialAssinatura c then pularPontuacaoAssinatura rest else c :: rest
  | [] => []

private def iniciaFraseAssinatura (alvo : List Char) (cs : List Char) : Bool :=
  match consumirPrefixoSemAcento alvo cs with
  | some (nxt :: _) => !BrLaw.Texto.ehLetraLatina nxt
  | some [] => true
  | none => false

private def ehLinhaFimNorma (cs : List Char) : Bool :=
  let trimmed := pularEspacosH cs
  let ehAnexo :=
    match consumirPrefixoExato ['A', 'N', 'E', 'X', 'O'] trimmed with
    | some [] => true
    | some (c :: rest) =>
      c == ':' || c == '-' || c == '–' || c == '—' || c == '\r' ||
      (ehEspacoHorizontal c &&
        match pularEspacosH rest with
        | [] => true
        | nxt :: _ =>
          nxt == ':' || nxt == '-' || nxt == '–' || nxt == '—' ||
          ehDigitoAscii nxt || (valorRomano nxt).isSome)
    | none => false
  if ehAnexo then true
  else
    let sig := pularPontuacaoAssinatura trimmed
    iniciaFraseAssinatura ['g', 'a', 'b', 'i', 'n', 'e', 't', 'e', ' ', 'd', 'o', ' ', 'p', 'r', 'e', 'f', 'e', 'i', 't', 'o'] sig ||
    iniciaFraseAssinatura ['p', 'a', 'c', 'o', ' ', 'm', 'u', 'n', 'i', 'c', 'i', 'p', 'a', 'l'] sig ||
    iniciaFraseAssinatura ['s', 'a', 'l', 'a', ' ', 'd', 'a', 's', ' ', 's', 'e', 's', 's', 'o', 'e', 's'] sig

private def ultimaPalavraSemAcento (cs : List Char) : List Char :=
  let rev := (apararDireitaLinha cs).reverse
  let rec go : List Char → List Char → List Char
    | c :: rest, acc =>
      if BrLaw.Texto.ehLetraLatina c then go rest (minusculaSemAcento c :: acc)
      else acc
    | [], acc => acc
  go rev []

private def linhaAnteriorIndicaReferenciaQuebrada (prev : List Char) (ehArtOuPar : Bool) : Bool :=
  let trimmed := apararDireitaLinha prev
  match trimmed.reverse with
  | [] => false
  | ',' :: _ => ehArtOuPar
  | _ =>
    let w := ultimaPalavraSemAcento trimmed
    if w == ['d', 'o'] || w == ['d', 'a'] || w == ['n', 'o'] || w == ['n', 'a'] ||
       w == ['a', 'o'] || w == ['p', 'e', 'l', 'o'] || w == ['p', 'e', 'l', 'a'] then
      true
    else if ehArtOuPar then
      w == ['o'] || w == ['a'] || w == ['e']
    else
      w == ['i', 'n', 'c', 'i', 's', 'o'] || w == ['a', 'l', 'i', 'n', 'e', 'a']

private def ehLetraRomanaQualquer (c : Char) : Bool :=
  (valorRomano c).isSome ||
  c == 'i' || c == 'v' || c == 'x' || c == 'l' || c == 'c' || c == 'd' || c == 'm'

private def lerRomanosQualquer (cs : List Char) : List Char × List Char :=
  let rec go : List Char → List Char → List Char × List Char
    | c :: rest, acc =>
      if ehLetraRomanaQualquer c then go rest (c :: acc)
      else (acc.reverse, c :: rest)
    | [], acc => (acc.reverse, [])
  go cs []

private def ehProsaRomanaAmbigua : List Char → Bool
  | ['V', 'i'] | ['L', 'i'] | ['C', 'i'] | ['D', 'i'] | ['M', 'i']
  | ['v', 'i'] | ['l', 'i'] | ['c', 'i'] | ['d', 'i'] | ['m', 'i'] => true
  | _ => false

/-- Detecta linhas que aparentam iniciar um cabeçalho estrutural mas falharam na decodificação
    estrita (ex.: `Art. 12-l.`, `§ a`, `IIV -`, `D) `, `a-1)`), para falhar fechado. -/
private def ehCabecalhoSuspeito (cs : List Char) : Bool :=
  let trimmed := pularEspacosH cs
  if ehCitacaoArtigoLinha trimmed then false
  else
    let suspeitoArt :=
      match consumirPrefixoExato ['A', 'r', 't', 'i', 'g', 'o'] trimmed with
      | some ('.' :: _) => true
      | some (c :: rest) =>
        ehEspacoHorizontal c &&
        match pularEspacosH rest with
        | d :: _ => ehDigitoAscii d
        | [] => false
      | _ =>
        match consumirPrefixoExato ['A', 'r', 't'] trimmed with
        | some ('.' :: _) => true
        | some (c :: rest) =>
          ehEspacoHorizontal c &&
          match pularEspacosH rest with
          | d :: _ => ehDigitoAscii d
          | [] => false
        | _ => false
    if suspeitoArt then true
    else
      match trimmed with
      | '§' :: _ => true
      | ch :: ')' :: _ => ehLetraMinusculaAscii ch
      | ch :: '-' :: _ :: ')' :: rest =>
        ehLetraMinusculaAscii ch && ehFimOuEspacoH rest
      | _ =>
        let (romCs, rAfter) := lerRomanosQualquer trimmed
        if romCs.isEmpty || romCs.length > 15 || ehProsaRomanaAmbigua romCs then false
        else
          let rSkipSuf :=
            match rAfter with
            | '-' :: c :: rest => if ehAlfanumLatina c then rest else rAfter
            | _ => rAfter
          match pularEspacosH rSkipSuf with
          | delim :: rest =>
            let ehDelim :=
              delim == '-' || delim == '–' || delim == '—' || delim == '.' || delim == ')'
            let todoMaiusculo := romCs.all (fun c => (valorRomano c).isSome)
            ehDelim && ehFimOuEspacoH rest &&
            (todoMaiusculo || (romCs.length ≥ 2 && delim != ')'))
          | [] => false

/-- Resultado de classificação de uma linha física no scanner estrutural. -/
inductive LinhaEscaneada where
  | cabecalho (tipo : TipoCabecalho) (desig : Desig) (revogado : Bool)
  | fimNorma
  | texto
  | invalida
deriving Repr, DecidableEq

private def classificarLinha (prevRefArt prevRefSub : Bool) (cs : List Char) : LinhaEscaneada :=
  if contemTruncamentoOuEmenda cs then .invalida
  else if ehLinhaFimNorma cs then .fimNorma
  else
    let rev := contemMarcadorRevogado cs
    match decodificarCabecalhoArtigoChars cs with
    | some d =>
      if prevRefArt then .invalida
      else .cabecalho .artigo d rev
    | none =>
      match decodificarCabecalhoParagrafoChars cs with
      | some d =>
        if prevRefArt then .invalida
        else .cabecalho .paragrafo d rev
      | none =>
        match decodificarCabecalhoIncisoChars cs with
        | some d =>
          if prevRefSub then .invalida
          else .cabecalho .inciso d rev
        | none =>
          match decodificarCabecalhoAlineaChars cs with
          | some d =>
            if prevRefSub then .invalida
            else .cabecalho .alinea d rev
          | none =>
            if ehCabecalhoSuspeito cs then .invalida
            else .texto

/-- Estado compacto propagado entre partes contíguas de `FonteTrecho` durante o scanner estrutural.
    `curFragsRev` armazena fragmentos da linha em curso em ordem reversa de fragmentos, cada um com
    caracteres em ordem reversa, evitando re-serialização quadrática em linhas físicas longas. -/
structure CursorScan where
  curFragsRev : List (List Char)
  charCount : Nat
  lineCount : Nat
  prevRefArt : Bool
  prevRefSub : Bool
deriving Repr, DecidableEq

/-- Estado inicial do scanner contíguo de `FonteTrecho`. -/
def cursorScanInicial : CursorScan :=
  { curFragsRev := [], charCount := 0, lineCount := 0, prevRefArt := false, prevRefSub := false }

def propagarRevogacaoClausula (linhas : List (LinhaEscaneada × Bool)) : List LinhaEscaneada :=
  let rec go (rest : List (LinhaEscaneada × Bool)) (acc : List LinhaEscaneada) : List LinhaEscaneada :=
    match rest with
    | [] => acc.reverse
    | (.cabecalho t d rev, _) :: tail =>
      let rec corpoRevogado : List (LinhaEscaneada × Bool) → Bool
        | (.texto, r) :: more => r || corpoRevogado more
        | _ => false
      go tail (.cabecalho t d (rev || corpoRevogado tail) :: acc)
    | (item, _) :: tail => go tail (item :: acc)
  go linhas []

private def removerCRFinalFrags : List (List Char) → List (List Char)
  | [] => []
  | [] :: rest => removerCRFinalFrags rest
  | ('\r' :: cs) :: rest => cs :: rest
  | frags => frags

private def achatarLinhaFrags (fragsRev : List (List Char)) : List Char :=
  fragsRev.foldl (fun acc frag => frag.reverseAux acc) []

private def finalizarLinhaScan
    (curFragsRev : List (List Char))
    (prevRefArt prevRefSub : Bool)
    (lineCount : Nat)
    (acc : List (LinhaEscaneada × Bool)) :
    Option (Bool × Bool × Nat × List (LinhaEscaneada × Bool)) :=
  let nextLineCount := lineCount + 1
  if nextLineCount > maxLinhasRecorte then none
  else
    let ln := achatarLinhaFrags (removerCRFinalFrags curFragsRev)
    match classificarLinha prevRefArt prevRefSub ln with
    | .invalida => none
    | item =>
      let (nextRefArt, nextRefSub) :=
        if (pularEspacosH ln).isEmpty then (prevRefArt, prevRefSub)
        else (linhaAnteriorIndicaReferenciaQuebrada ln true,
              linhaAnteriorIndicaReferenciaQuebrada ln false)
      some (nextRefArt, nextRefSub, nextLineCount, (item, contemMarcadorRevogado ln) :: acc)

/-- Decodifica uma parte sem `\n` em `(charsRev, length)`; retorna `none` se houver `\n`. -/
def parteSemQuebra (p : String) : Option (List Char × Nat) :=
  let rec go (rest : List Char) (rev : List Char) (n : Nat) : Option (List Char × Nat) :=
    match rest with
    | [] => some (rev, n)
    | c :: tail =>
      if c == '\n' then none
      else go tail (c :: rev) (n + 1)
  go (BrLaw.Texto.stringToChars p) [] 0

private def avancarCharScan
    (acc : Option (CursorScan × List Char × List (LinhaEscaneada × Bool)))
    (c : Char) :
    Option (CursorScan × List Char × List (LinhaEscaneada × Bool)) :=
  match acc with
  | none => none
  | some (st, curRev, emitRev) =>
    let nextCharCount := st.charCount + 1
    if nextCharCount > maxCodepointsRecorte then none
    else if c == '\n' then
      let frags := if curRev.isEmpty then st.curFragsRev else curRev :: st.curFragsRev
      match finalizarLinhaScan frags st.prevRefArt st.prevRefSub st.lineCount emitRev with
      | none => none
      | some (nRefArt, nRefSub, nLines, nEmitRev) =>
        some ({ curFragsRev := [], charCount := nextCharCount, lineCount := nLines,
                prevRefArt := nRefArt, prevRefSub := nRefSub }, [], nEmitRev)
    else
      some ({ st with charCount := nextCharCount }, c :: curRev, emitRev)

/-- Processa uma única parte UTF-8 contígua do recorte a partir de `st`, retornando o próximo
    `CursorScan` e as linhas finalizadas dentro dessa parte em ordem direta. -/
def escanearParte
    (st : CursorScan) (p : String) :
    Option (CursorScan × List (LinhaEscaneada × Bool)) :=
  match parteSemQuebra p with
  | some (frag, n) =>
    let nextCharCount := st.charCount + n
    if nextCharCount > maxCodepointsRecorte then none
    else
      let nextFrags := if frag.isEmpty then st.curFragsRev else frag :: st.curFragsRev
      some ({ st with curFragsRev := nextFrags, charCount := nextCharCount }, [])
  | none =>
    match (BrLaw.Texto.stringToChars p).foldl avancarCharScan (some (st, [], [])) with
    | none => none
    | some (st', curRev, emitRev) =>
      let nextFrags := if curRev.isEmpty then st'.curFragsRev else curRev :: st'.curFragsRev
      some ({ st' with curFragsRev := nextFrags }, emitRev.reverse)

/-- Compõe `escanearParte` sobre uma lista ordenada de partes UTF-8 contíguas. -/
def escanearPartes
    (st : CursorScan) :
    List String → Option (CursorScan × List (LinhaEscaneada × Bool))
  | [] => some (st, [])
  | p :: ps =>
    match escanearParte st p with
    | none => none
    | some (st', emitidas) =>
      match escanearPartes st' ps with
      | none => none
      | some (stFinal, resto) => some (stFinal, emitidas ++ resto)

/-- Finaliza a última linha pendente no `CursorScan` ao término de todas as partes. -/
def finalizarScan (st : CursorScan) : Option (LinhaEscaneada × Bool) :=
  if st.charCount == 0 then none
  else
    match finalizarLinhaScan st.curFragsRev st.prevRefArt st.prevRefSub st.lineCount [] with
    | none => none
    | some (_, _, _, [ultima]) => some ultima
    | some _ => none

/-- Escaneia um `FonteTrecho` contíguo (em `trechoExato` ou `trechoPartes`) respeitando
    os limites de codepoints e linhas, processando uma linha por vez sem materializar o
    recorte inteiro em `List Char`.
    Retorna `none` se vazio, acima do limite, ou se houver qualquer linha inválida/ambígua. -/
def escanearRecorte (ev : FonteTrecho) : Option (List LinhaEscaneada) :=
  match ev.partesTexto with
  | none => none
  | some partes =>
    match escanearPartes cursorScanInicial partes with
    | none => none
    | some (stFinal, emitidas) =>
      match finalizarScan stFinal with
      | none => none
      | some ultima => some (propagarRevogacaoClausula (emitidas ++ [ultima]))

theorem FonteTrecho.partesTexto_of_nonempty
    {ev : FonteTrecho}
    (hExato : ev.trechoExato = "")
    (hNonEmpty : ev.trechoPartes.isEmpty = false)
    (hAll : ev.trechoPartes.all (fun p => !p.isEmpty) = true) :
    ev.partesTexto = some ev.trechoPartes := by
  simp [FonteTrecho.partesTexto, hExato, hNonEmpty, hAll]

theorem escanearParte_sem_quebra
    {st : CursorScan} {p : String} {frag : List Char} {n : Nat}
    (hParte : parteSemQuebra p = some (frag, n))
    (hNonEmpty : frag.isEmpty = false)
    (hLim : (st.charCount + n > maxCodepointsRecorte) = false) :
    escanearParte st p =
      some ({ st with curFragsRev := frag :: st.curFragsRev, charCount := st.charCount + n }, []) := by
  simp [escanearParte, hParte, hNonEmpty, hLim]

theorem escanearParte_nonempty
    {st st' : CursorScan} {p : String} {emitidas : List (LinhaEscaneada × Bool)}
    (hScan : escanearParte st p = some (st', emitidas))
    (hChar : st.charCount ≠ st'.charCount) :
    (!p.isEmpty) = true := by
  cases hp : p.isEmpty with
  | false => rfl
  | true =>
    have hEmpty : p = "" := String.isEmpty_iff.mp hp
    subst hEmpty
    simp [escanearParte, parteSemQuebra, parteSemQuebra.go,
          BrLaw.Texto.stringToChars, BrLaw.Texto.stringToChars.go] at hScan
    exact absurd (congrArg CursorScan.charCount hScan.2.1) hChar

theorem escanearPartes_nil_nonempty (st : CursorScan) :
    escanearPartes st [] = some (st, []) ∧ ([] : List String).all (fun p => !p.isEmpty) = true :=
  ⟨rfl, rfl⟩

theorem escanearPartes_cons_nonempty
    {st st' stFinal : CursorScan}
    {p : String} {ps : List String}
    {emitidas resto : List (LinhaEscaneada × Bool)}
    (hHead : escanearParte st p = some (st', emitidas))
    (hChar : st.charCount ≠ st'.charCount)
    (hTail : escanearPartes st' ps = some (stFinal, resto) ∧ ps.all (fun p => !p.isEmpty) = true) :
    escanearPartes st (p :: ps) = some (stFinal, emitidas ++ resto) ∧
      (p :: ps).all (fun p => !p.isEmpty) = true :=
  ⟨by simp [escanearPartes, hHead, hTail.1],
   by simp [escanearParte_nonempty hHead hChar, hTail.2]⟩

/-- Extrai a sequência de designações de `tipo` dentro de uma única ocorrência do pai,
    falhando se houver fronteira de pai (`nivel < tipo.nivel`) após a linha 0 ou `fimNorma`. -/
private def extrairSequenciaMesmoPai
    (linhas : List LinhaEscaneada) (tipo : TipoCabecalho) (somenteParagrafosNumerados : Bool) :
    Option (List Desig) :=
  let rec go (idx : Nat) (rest : List LinhaEscaneada) (acc : List Desig) : Option (List Desig) :=
    match rest with
    | [] => some acc.reverse
    | .fimNorma :: _ => none
    | .invalida :: _ => none
    | .texto :: tail => go (idx + 1) tail acc
    | .cabecalho t d _ :: tail =>
      if t.nivel < tipo.nivel then
        if idx == 0 then go (idx + 1) tail acc
        else none
      else if t == tipo then
        if somenteParagrafosNumerados && tipo == .paragrafo && d < 100 then
          none
        else
          go (idx + 1) tail (d :: acc)
      else
        go (idx + 1) tail acc
  go 0 linhas []

def verificarDuplicadoLinhas (linhas : List LinhaEscaneada) (tipo : TipoCabecalho) (dups : List Desig) : Bool :=
  match extrairSequenciaMesmoPai linhas tipo (tipo == .paragrafo) with
  | none => false
  | some seq => BrLaw.todosDuplicados seq dups

def verificarDuplicadoExtraido (ev : FonteTrecho) (tipo : TipoCabecalho) (dups : List Desig) : Bool :=
  match escanearRecorte ev with
  | none => false
  | some linhas => verificarDuplicadoLinhas linhas tipo dups

/-- Evidência verificada pelo kernel para duplicidade de artigos, parágrafos, incisos ou alíneas:
    toda designação em `dups` aparece em pelo menos duas linhas distintas dentro de uma mesma
    ocorrência do dispositivo pai no recorte contíguo `ev`. -/
def DuplicadoExtraidoConfere (ev : FonteTrecho) (tipo : TipoCabecalho) (dups : List Desig) : Prop :=
  verificarDuplicadoExtraido ev tipo dups = true

instance (ev : FonteTrecho) (tipo : TipoCabecalho) (dups : List Desig) :
    Decidable (DuplicadoExtraidoConfere ev tipo dups) :=
  inferInstanceAs (Decidable (verificarDuplicadoExtraido ev tipo dups = true))

theorem duplicadoExtraidoConfere_of_partes
    {ev : FonteTrecho} {partes : List String}
    {stFinal : CursorScan}
    {emitidas : List (LinhaEscaneada × Bool)}
    {ultima : LinhaEscaneada × Bool}
    {tipo : TipoCabecalho} {dups : List Desig}
    (hPartes : ev.partesTexto = some partes)
    (hScan : escanearPartes cursorScanInicial partes = some (stFinal, emitidas))
    (hFim : finalizarScan stFinal = some ultima)
    (hCheck : verificarDuplicadoLinhas (propagarRevogacaoClausula (emitidas ++ [ultima])) tipo dups = true) :
    DuplicadoExtraidoConfere ev tipo dups := by
  simp [DuplicadoExtraidoConfere, verificarDuplicadoExtraido, escanearRecorte,
        hPartes, hScan, hFim, hCheck]

def verificarSaltoLinhas
    (linhas : List LinhaEscaneada) (tipo : TipoCabecalho) (anterior posterior : Desig) : Bool :=
  match extrairSequenciaMesmoPai linhas tipo (tipo == .paragrafo) with
  | none => false
  | some seq => BrLaw.temSalto seq anterior posterior

def verificarSaltoExtraido
    (ev : FonteTrecho) (tipo : TipoCabecalho) (anterior posterior : Desig) : Bool :=
  match escanearRecorte ev with
  | none => false
  | some linhas => verificarSaltoLinhas linhas tipo anterior posterior

/-- Evidência verificada pelo kernel para salto de numeração de artigos, parágrafos, incisos ou
    alíneas: `(anterior, posterior)` são irmãos consecutivos no recorte contíguo `ev` dentro de uma
    única ocorrência do pai, contando inclusive irmãos revogados/vetados. -/
def SaltoExtraidoConfere (ev : FonteTrecho) (tipo : TipoCabecalho) (anterior posterior : Desig) : Prop :=
  verificarSaltoExtraido ev tipo anterior posterior = true

instance (ev : FonteTrecho) (tipo : TipoCabecalho) (anterior posterior : Desig) :
    Decidable (SaltoExtraidoConfere ev tipo anterior posterior) :=
  inferInstanceAs (Decidable (verificarSaltoExtraido ev tipo anterior posterior = true))

theorem saltoExtraidoConfere_of_partes
    {ev : FonteTrecho} {partes : List String}
    {stFinal : CursorScan}
    {emitidas : List (LinhaEscaneada × Bool)}
    {ultima : LinhaEscaneada × Bool}
    {tipo : TipoCabecalho} {anterior posterior : Desig}
    (hPartes : ev.partesTexto = some partes)
    (hScan : escanearPartes cursorScanInicial partes = some (stFinal, emitidas))
    (hFim : finalizarScan stFinal = some ultima)
    (hCheck : verificarSaltoLinhas (propagarRevogacaoClausula (emitidas ++ [ultima])) tipo anterior posterior = true) :
    SaltoExtraidoConfere ev tipo anterior posterior := by
  simp [SaltoExtraidoConfere, verificarSaltoExtraido, escanearRecorte,
        hPartes, hScan, hFim, hCheck]

private def extrairParagrafosAtivosMesmoArtigo (linhas : List LinhaEscaneada) : Option (List Desig) :=
  let rec go (idx : Nat) (rest : List LinhaEscaneada) (acc : List Desig) : Option (List Desig) :=
    match rest with
    | [] => some acc.reverse
    | .fimNorma :: _ => none
    | .invalida :: _ => none
    | .texto :: tail => go (idx + 1) tail acc
    | .cabecalho .artigo _ _ :: tail =>
      if idx == 0 then go (idx + 1) tail acc else none
    | .cabecalho .paragrafo d rev :: tail =>
      if rev then go (idx + 1) tail acc
      else go (idx + 1) tail (d :: acc)
    | .cabecalho _ _ _ :: tail => go (idx + 1) tail acc
  go 0 linhas []

def verificarCoexistenciaParagrafoUnicoLinhas
    (linhas : List LinhaEscaneada) (paragrafosAtivos : List Desig) : Bool :=
  match extrairParagrafosAtivosMesmoArtigo linhas with
  | none => false
  | some ativos =>
    BrLaw.Regras.conflitoParagrafoUnico ativos &&
    BrLaw.Regras.conflitoParagrafoUnico paragrafosAtivos &&
    paragrafosAtivos.all (fun p => ativos.contains p)

def verificarCoexistenciaParagrafoUnico
    (ev : FonteTrecho) (paragrafosAtivos : List Desig) : Bool :=
  match escanearRecorte ev with
  | none => false
  | some linhas => verificarCoexistenciaParagrafoUnicoLinhas linhas paragrafosAtivos

/-- Evidência verificada pelo kernel para coexistência de `Parágrafo único` e `§ nº` ativos
    na mesma ocorrência de artigo (LC 95/1998, art. 10, II). -/
def CoexistenciaParagrafoUnicoConfere (ev : FonteTrecho) (paragrafosAtivos : List Desig) : Prop :=
  verificarCoexistenciaParagrafoUnico ev paragrafosAtivos = true

instance (ev : FonteTrecho) (paragrafosAtivos : List Desig) :
    Decidable (CoexistenciaParagrafoUnicoConfere ev paragrafosAtivos) :=
  inferInstanceAs (Decidable (verificarCoexistenciaParagrafoUnico ev paragrafosAtivos = true))

theorem coexistenciaParagrafoUnicoConfere_of_partes
    {ev : FonteTrecho} {partes : List String}
    {stFinal : CursorScan}
    {emitidas : List (LinhaEscaneada × Bool)}
    {ultima : LinhaEscaneada × Bool}
    {paragrafosAtivos : List Desig}
    (hPartes : ev.partesTexto = some partes)
    (hScan : escanearPartes cursorScanInicial partes = some (stFinal, emitidas))
    (hFim : finalizarScan stFinal = some ultima)
    (hCheck : verificarCoexistenciaParagrafoUnicoLinhas (propagarRevogacaoClausula (emitidas ++ [ultima])) paragrafosAtivos = true) :
    CoexistenciaParagrafoUnicoConfere ev paragrafosAtivos := by
  simp [CoexistenciaParagrafoUnicoConfere, verificarCoexistenciaParagrafoUnico, escanearRecorte,
        hPartes, hScan, hFim, hCheck]

private def extrairParagrafosArtigoCompleto
    (linhas : List LinhaEscaneada) (artigo : Desig) : Option (List Desig × List Desig) :=
  match linhas with
  | .cabecalho .artigo d false :: rest =>
    if d != artigo then none
    else
      let rec go (tail : List LinhaEscaneada) (ativos revogados : List Desig) :
          Option (List Desig × List Desig) :=
        match tail with
        | [] => none -- falta fronteira terminal de fechamento do artigo
        | [.cabecalho .artigo _ _] => some (ativos.reverse, revogados.reverse)
        | [.fimNorma] => some (ativos.reverse, revogados.reverse)
        | .cabecalho .artigo _ _ :: _ :: _ => none
        | .fimNorma :: _ :: _ => none
        | .invalida :: _ => none
        | .cabecalho .paragrafo pd rev :: more =>
          if rev then go more ativos (pd :: revogados)
          else go more (pd :: ativos) revogados
        | _ :: more => go more ativos revogados
      go rest [] []
  | _ => none

def verificarParagrafoUnicoNumeradoLinhas (linhas : List LinhaEscaneada) (artigo : Desig) : Bool :=
  match extrairParagrafosArtigoCompleto linhas artigo with
  | none => false
  | some (ativos, revogados) =>
    BrLaw.Regras.paragrafoNumeradoIsolado ativos revogados

def verificarParagrafoUnicoNumerado (ev : FonteTrecho) (artigo : Desig) : Bool :=
  match escanearRecorte ev with
  | none => false
  | some linhas => verificarParagrafoUnicoNumeradoLinhas linhas artigo

/-- Evidência verificada pelo kernel para `§ 1º` isolado (LC 95/1998, art. 10, II):
    o recorte cobre integralmente `artigo` desde seu cabeçalho até a fronteira terminal
    (próximo artigo ou fechamento/anexo) e contém exaustivamente apenas `§ 1º` ativo e nenhum
    parágrafo revogado ou `Parágrafo único`. -/
def ParagrafoUnicoNumeradoConfere (ev : FonteTrecho) (artigo : Desig) : Prop :=
  verificarParagrafoUnicoNumerado ev artigo = true

instance (ev : FonteTrecho) (artigo : Desig) :
    Decidable (ParagrafoUnicoNumeradoConfere ev artigo) :=
  inferInstanceAs (Decidable (verificarParagrafoUnicoNumerado ev artigo = true))

theorem paragrafoUnicoNumeradoConfere_of_partes
    {ev : FonteTrecho} {partes : List String}
    {stFinal : CursorScan}
    {emitidas : List (LinhaEscaneada × Bool)}
    {ultima : LinhaEscaneada × Bool}
    {artigo : Desig}
    (hPartes : ev.partesTexto = some partes)
    (hScan : escanearPartes cursorScanInicial partes = some (stFinal, emitidas))
    (hFim : finalizarScan stFinal = some ultima)
    (hCheck : verificarParagrafoUnicoNumeradoLinhas (propagarRevogacaoClausula (emitidas ++ [ultima])) artigo = true) :
    ParagrafoUnicoNumeradoConfere ev artigo := by
  simp [ParagrafoUnicoNumeradoConfere, verificarParagrafoUnicoNumerado, escanearRecorte,
        hPartes, hScan, hFim, hCheck]

/-! ## Tokenização de comandos e remissões -/

private def ehLetraPt (c : Char) : Bool :=
  let a := charAsciiMinuscula c
  'a' ≤ a && a ≤ 'z'

inductive Tok where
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

def tokenizarTexto (s : String) : List Tok :=
  let rec go (cs : List Char) (mode : TokMode) (acc : List Tok) : List Tok :=
    match cs with
    | [] => (flushTokMode mode acc).reverse
    | c :: rest =>
      match mode with
      | .inNumDot cur =>
        if ehDigitoAscii c then
          go rest (.inNum (c :: '.' :: cur)) acc
        else
          let acc1 := .sym '.' :: .num (String.ofList cur.reverse) :: acc
          if ehEspaco c then go rest .idle acc1
          else if ehLetraPt c then go rest (.inWord [charAsciiMinuscula c]) acc1
          else go rest .idle (.sym c :: acc1)
      | .inNum cur =>
        if ehDigitoAscii c then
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
          else if ehDigitoAscii c then go rest (.inNum [c]) acc1
          else go rest .idle (.sym c :: acc1)
      | .idle =>
        if ehEspaco c then go rest .idle acc
        else if ehDigitoAscii c then go rest (.inNum [c]) acc
        else if ehLetraPt c then go rest (.inWord [charAsciiMinuscula c]) acc
        else go rest .idle (.sym c :: acc)
  go (BrLaw.Texto.stringToChars s) .idle []

/-! ## Comando alterador divergente (LC 95/1998, art. 12, III) -/

private def posicaoSublista (agulha palheiro : List Char) : Option Nat :=
  if agulha.isEmpty then none
  else
    let rec go (idx : Nat) : List Char → Option Nat
      | [] => none
      | cs@(_ :: rest) =>
        match consumirPrefixoExato agulha cs with
        | some _ => some idx
        | none => go (idx + 1) rest
    go 0 palheiro

/-- `true` se `subtexto` (não vazio) ocorre literalmente em `texto`. -/
def contemSubtexto (texto subtexto : String) : Bool :=
  (posicaoSublista (BrLaw.Texto.stringToChars subtexto) (BrLaw.Texto.stringToChars texto)).isSome

private def dividirLinhasChars (cs : List Char) : List (List Char) :=
  let rec go (rest : List Char) (cur : List Char) (acc : List (List Char)) : List (List Char) :=
    match rest with
    | [] => (cur.reverse :: acc).reverse
    | '\n' :: more => go more [] (cur.reverse :: acc)
    | c :: more => go more (c :: cur) acc
  go cs [] []

private def contemAspasFechamento (ln : List Char) : Bool :=
  let t := List.dropWhile ehEspaco ln
  let afterLeadingQuote :=
    match t with
    | '"' :: rest => rest
    | _ => t
  t.any (fun c => c == '”' || c == '»') || afterLeadingQuote.any (fun c => c == '"')

private def linhaIntermediariaEncerraComando (ln : List Char) : Bool :=
  let t := (List.dropWhile ehEspaco (List.dropWhile ehEspaco ln).reverse).reverse
  match t with
  | [] => false
  | c :: _ =>
    (decodificarCabecalhoArtigoChars ln).isSome ||
    contemAspasFechamento ln ||
    c == '§' ||
    t.getLast? == some ':'

private def temInterrupcaoNoMeio (meio : List Char) : Bool :=
  (dividirLinhasChars meio).any linhaIntermediariaEncerraComando

private def consumirCabecalhoArtigoComResto (cs : List Char) : Option (Desig × List Char) :=
  let trimmed := pularEspacosH cs
  let afterPrefix : Option (List Char) :=
    match consumirPrefixoExato ['A', 'r', 't', 'i', 'g', 'o'] trimmed with
    | some ('.' :: r) => some (pularEspacosH r)
    | some (c :: r) => if ehEspacoHorizontal c then some (pularEspacosH r) else none
    | _ =>
      match consumirPrefixoExato ['A', 'r', 't'] trimmed with
      | some ('.' :: r) => some (pularEspacosH r)
      | some (c :: r) => if ehEspacoHorizontal c then some (pularEspacosH r) else none
      | _ => none
  match afterPrefix with
  | none => none
  | some rDigits =>
    match lerDigitos rDigits 4 with
    | none => none
    | some (num, rAfterNum) =>
      if num == 0 || temOcrOComPonto rAfterNum then none
      else
        let rAfterDot :=
          match rAfterNum with
          | '.' :: t => t
          | _ => rAfterNum
        let rAfterOrd :=
          match pularEspacosH rAfterDot with
          | 'º' :: t => t
          | '°' :: t => t
          | _ => rAfterNum
        match lerSufixoAcoplado rAfterOrd with
        | none => none
        | some (suf, rAfterSuf) =>
          if !ehDelimitadorPosCabecalho rAfterSuf then none
          else some (num * 100 + suf, rAfterSuf)

private def ehGuardiaoPluralOuEstrutura (w : String) : Bool :=
  w == "arts" || w == "artigos" || w == "passam" || w == "ficam" ||
  w == "alteram" || w == "acrescentam" || w == "dispositivo" || w == "dispositivos" ||
  w == "capitulo" || w == "secao" || w == "subsecao" || w == "titulo" ||
  w == "anexo" || w == "quadro" || w == "tabela" ||
  w == "apos" || w == "antes" || w == "depois" || w == "seguida" ||
  w == "subsequente" || w == "posterior" || w == "anterior"

private def terminaComComandoRedacao (ts : List Tok) : Bool :=
  match ts.reverse with
  | .sym ':' :: .word w1 :: .word "seguinte" :: _ =>
    w1 == "redacao" || w1 == "alteracao" || w1 == "teor"
  | _ => false

private def temContinuacaoMultiArtigo (cs : List Char) : Bool :=
  let r := List.dropWhile ehEspaco cs
  match r with
  | ',' :: t =>
    match List.dropWhile ehEspaco t with
    | d :: _ => ehDigitoAscii d
    | [] => false
  | _ =>
    let w := palavraInicialSemAcento r
    if w == ['e'] || w == ['a'] || w == ['a', 't', 'e'] then
      let afterW := r.drop w.length
      match afterW with
      | c :: t =>
        if ehEspaco c then
          match List.dropWhile ehEspaco t with
          | d :: _ => ehDigitoAscii d
          | [] => false
        else false
      | [] => false
    else false

private def extrairReferenciasArtigoNoCorpo (cs : List Char) : Option (List Desig) :=
  let rec go : Nat → Bool → List Char → List Desig → Option (List Desig)
    | 0, _, _, _ => none
    | _ + 1, _, [], acc => some acc.reverse
    | fuel + 1, prevWordChar, c :: more, acc =>
      if !prevWordChar then
        let matched : Option (List Char) :=
          match consumirPrefixoSemAcento ['a', 'r', 't', 'i', 'g', 'o'] (c :: more) with
          | some ('.' :: r) => some (pularEspacosH r)
          | some (sp :: r) => if ehEspaco sp then some (pularEspacosH r) else none
          | _ =>
            match consumirPrefixoSemAcento ['a', 'r', 't'] (c :: more) with
            | some ('.' :: r) => some (pularEspacosH r)
            | some (sp :: r) => if ehEspaco sp then some (pularEspacosH r) else none
            | _ => none
        match matched with
        | some rDigits =>
          match lerDigitos rDigits 4 with
          | some (num, rAfterNum) =>
            if num == 0 then none
            else
              let rAfterDot :=
                match rAfterNum with
                | '.' :: t => t
                | _ => rAfterNum
              let rAfterOrd :=
                match pularEspacosH rAfterDot with
                | 'º' :: t => t
                | '°' :: t => t
                | _ => rAfterNum
              match lerSufixoAcoplado rAfterOrd with
              | none => none
              | some (suf, rAfterSuf) =>
                if temContinuacaoMultiArtigo rAfterSuf then none
                else go fuel false rAfterSuf ((num * 100 + suf) :: acc)
          | none => go fuel (ehAlfanumLatina c) more acc
        | none => go fuel (ehAlfanumLatina c) more acc
      else
        go fuel (ehAlfanumLatina c) more acc
  go (cs.length + 1) false cs []

/-- Decodifica estritamente um comando alterador de artigo singular, retornando
    `(artigoDaLeiAlteradora, artigoDeclaradoNoComando)`. Rejeita comandos no plural,
    alterações de Capítulo/Seção/Anexo ou comandos com mais de um artigo alvo. -/
def decodificarComandoAlteradorSingular (s : String) : Option (Desig × Desig) :=
  match consumirCabecalhoArtigoComResto (BrLaw.Texto.stringToChars s) with
  | none => none
  | some (artLei, resto) =>
    let restoStr := String.ofList resto
    let ts := tokenizarTexto restoStr
    if !terminaComComandoRedacao ts then none
    else if ts.any (fun t => match t with | .word w => ehGuardiaoPluralOuEstrutura w | _ => false) then none
    else
      match extrairReferenciasArtigoNoCorpo resto with
      | some [artCmd] => some (artLei, artCmd)
      | _ => none

/-- Decodifica estritamente a linha do artigo transcrito, exigindo prefixo explícito `Art.`
    ou `Artigo ` (com aspas de abertura opcionais) e sufixo acoplado válido.
    Retorna `(comAspasAbertura, artigoTranscrito)`. -/
def decodificarArtigoTranscrito (s : String) : Option (Bool × Desig) :=
  let cs0 := pularEspacosH (BrLaw.Texto.stringToChars s)
  let (comAspas, cs1) :=
    match cs0 with
    | '"' :: t => (true, pularEspacosH t)
    | '“' :: t => (true, pularEspacosH t)
    | '«' :: t => (true, pularEspacosH t)
    | _ => (false, cs0)
  let afterPrefix : Option (List Char) :=
    match consumirPrefixoExato ['A', 'r', 't', '.'] cs1 with
    | some r => some (pularEspacosH r)
    | none =>
      match consumirPrefixoExato ['A', 'r', 't', 'i', 'g', 'o'] cs1 with
      | some (sp :: r) => if ehEspacoHorizontal sp then some (pularEspacosH r) else none
      | _ => none
  match afterPrefix with
  | none => none
  | some rDigits =>
    match lerDigitos rDigits 4 with
    | none => none
    | some (num, rAfterNum) =>
      if num == 0 || temOcrOComPonto rAfterNum then none
      else
        let rAfterDot :=
          match rAfterNum with
          | '.' :: t => t
          | _ => rAfterNum
        let rAfterOrd :=
          match pularEspacosH rAfterDot with
          | 'º' :: t => t
          | '°' :: t => t
          | _ => rAfterNum
        match lerSufixoAcoplado rAfterOrd with
        | none => none
        | some (suf, rAfterSuf) =>
          if !ehDelimitadorPosCabecalho rAfterSuf then none
          else if ehCitacaoArtigoAposVirgula rAfterSuf then none
          else some (comAspas, num * 100 + suf)

private def ehMetaArtigoLeiAlteradora (s : String) : Bool :=
  let cs := BrLaw.Texto.stringToChars s
  contemSublistaSemAcento ['e', 's', 't', 'a', ' ', 'l', 'e', 'i'] cs ||
  contemSublistaSemAcento ['r', 'e', 'v', 'o', 'g', 'a', 'm', '-', 's', 'e'] cs ||
  contemSublistaSemAcento ['e', 'n', 't', 'r', 'a', ' ', 'e', 'm', ' ', 'v', 'i', 'g', 'o', 'r'] cs ||
  contemSublistaSemAcento ['f', 'i', 'c', 'a', ' ', 'r', 'e', 'v', 'o', 'g', 'a', 'd'] cs

/-- Verificador booleano para `ComandoAlteradorDivergenteConfere`. -/
def verificarComandoAlteradorDivergente
    (ev : FonteTrecho) (c : BrLaw.Regras.ComandoAlterador) : Bool :=
  if ev.papel != "comando_alterador_divergente" ||
     ev.tipoFonte != .textoExtraido ||
     ev.ponteiroJson != "" then
    false
  else
    let csTexto := BrLaw.Texto.stringToChars ev.trechoExato
    let csCmd := BrLaw.Texto.stringToChars c.textoComando
    let csTrans := BrLaw.Texto.stringToChars c.textoTranscrito
    if csTexto.length > maxCodepointsRecorte then false
    else
      match posicaoSublista csCmd csTexto, posicaoSublista csTrans csTexto with
      | some posCmd, some posTrans =>
        let fimCmd := posCmd + csCmd.length
        if !(posCmd < posTrans && fimCmd ≤ posTrans) then false
        else
          let meio := (csTexto.drop fimCmd).take (posTrans - fimCmd)
          if temInterrupcaoNoMeio meio then false
          else
            match decodificarComandoAlteradorSingular c.textoComando,
                  decodificarArtigoTranscrito c.textoTranscrito with
            | some (artLei, artCmd), some (comAspas, artTrans) =>
              let okNaoProximoArtigoLei :=
                comAspas ||
                ((artTrans / 100 != artLei / 100 + 1 || artTrans % 100 != 0) &&
                 !ehMetaArtigoLeiAlteradora c.textoTranscrito)
              okNaoProximoArtigoLei &&
              artCmd == c.artComando &&
              artTrans == c.artTranscrito &&
              decide (BrLaw.Regras.comandoDivergente c)
            | _, _ => false
      | _, _ => false

/-- Evidência verificada pelo kernel para `comando_alterador_divergente`:
    ambos os trechos exatos (`textoComando` e `textoTranscrito`) ocorrem no mesmo recorte
    contíguo da lei alteradora (`contemSubtexto`), com `posComando < posTranscrito`, sem
    `Art.` não citado da própria lei alteradora entre eles, comando singular decodificando
    para `artComando`, linha transcrita com prefixo explícito `Art.`/`Artigo` decodificando
    para `artTranscrito`, e `comandoDivergente c` (`artComando ≠ artTranscrito`). -/
def ComandoAlteradorDivergenteConfere
    (ev : FonteTrecho) (c : BrLaw.Regras.ComandoAlterador) : Prop :=
  contemSubtexto ev.trechoExato c.textoComando = true ∧
  contemSubtexto ev.trechoExato c.textoTranscrito = true ∧
  BrLaw.Regras.comandoDivergente c ∧
  verificarComandoAlteradorDivergente ev c = true

instance (ev : FonteTrecho) (c : BrLaw.Regras.ComandoAlterador) :
    Decidable (ComandoAlteradorDivergenteConfere ev c) := by
  unfold ComandoAlteradorDivergenteConfere
  infer_instance

end BrLaw.Evidencia
