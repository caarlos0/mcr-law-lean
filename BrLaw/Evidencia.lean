import BrLaw.Model
import BrLaw.Texto
import BrLaw.Regras

/-!
# BrLaw.Evidencia: vínculo entre achados formais e texto-fonte exato

Cada achado pode carregar trechos exatos da fonte (`FonteTrecho`) com localização
(offsets em codepoints, linhas ou ponteiro JSON) e hash SHA-256 do snapshot analisado.

Fronteira explícita de verificação:
* O kernel do Lean (`decide +kernel`) prova a decodificação lexical dos trechos citados
  em `FonteTrecho` e o resultado da regra formal sobre os valores decodificados.
* O kernel NÃO busca arquivos externos, NÃO valida SHA-256 nem offsets contra o texto
  completo em disco (isso permanece no pipeline Python), NÃO prova completude da busca
  em toda a norma nem fidelidade de OCR ao documento oficial.
* `DataExtraidaConfere` verifica data por extenso impossível no calendário.
* `PalavraRepetidaExtraidaConfere`, `DuplicadoExtraidoConfere`, `SaltoExtraidoConfere`,
  `CoexistenciaParagrafoUnicoConfere` e `ParagrafoUnicoNumeradoConfere` verificam no
  kernel do Lean a extração a partir de recortes contíguos limitados de `FonteTrecho`.
* `ArtigoFormatacaoLC95Confere` verifica o cabeçalho de artigo (`decodificarCabecalhoArtigoLC95`)
  e o campo canônico `/data` (`decodificarDataSancao`) do mesmo registro de origem com
  violação de `formatacaoArtigoLC95Valida` a partir de `inicioVigenciaLC95`.
* `PublicacaoAnteriorSancaoExtraidaConfere` verifica par canônico `/data` e `/data_publicacao`
  do mesmo registro de catálogo e `publicacaoAnteriorSancao`.
* `PrazoVencidoExtraidoConfere` verifica frase de prazo com verbo gatilho + `/data_publicacao`
  da mesma norma e `prazoVencidoNaPublicacao`.
* `NumeralExtensoDivergenteExtraidoConfere` verifica par numeral/extenso (com `/data` da
  mesma norma quando a moeda histórica depende da janela temporal) e divergência numérica.
* `CreditoAdicionalSomaIncorretaExtraidaConfere` verifica bloco contíguo de crédito adicional
  (cabeçalho, dotações ordenadas e TOTAL igual ao declarado) e `somaConfere = false`.
* `FaixaMultaInvertidaExtraidaConfere` verifica faixa de multa ancorada (extremos e unidade)
  e `faixaOrdenada = false`.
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

/-- Trecho exato da fonte com localização e hash SHA-256 do snapshot analisado.
    Para recortes extensos, `trechoPartes` pode transportar o mesmo trecho exato em
    partes UTF-8 limitadas contíguas (exigindo `trechoExato = ""` para evitar ambiguidade). -/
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
  trechoPartes : List String := []
deriving Repr, DecidableEq

/-- Retorna as partes UTF-8 canônicas de um `FonteTrecho`, falhando fechado se `trechoExato`
    e `trechoPartes` estiverem ambos preenchidos ou se houver parte vazia em `trechoPartes`. -/
def FonteTrecho.partesTexto (ev : FonteTrecho) : Option (List String) :=
  if ev.trechoPartes.isEmpty then
    some [ev.trechoExato]
  else if ev.trechoExato.isEmpty && ev.trechoPartes.all (fun p => !p.isEmpty) then
    some ev.trechoPartes
  else
    none

private def ehEspaco (c : Char) : Bool :=
  c == ' ' || c == '\t' || c == '\n' || c == '\r'

private def ehEspacoHorizontal (c : Char) : Bool :=
  c == ' ' || c == '\t' || c == Char.ofNat 0xA0

private def digitoNat (c : Char) : Option Nat :=
  if '0' ≤ c && c ≤ '9' then some (c.toNat - '0'.toNat) else none

private def minusculaPt (c : Char) : Char :=
  if 'A' ≤ c && c ≤ 'Z' then Char.ofNat (c.toNat + 32) else c

/-- Compatibilidade de nome: delega para `BrLaw.Texto.decodificarDataExtenso`. -/
def decodificarDataExtenso (s : String) : Option (Nat × Nat × Nat) :=
  BrLaw.Texto.decodificarDataExtenso s

/-- Mesma norma entre uma evidência de texto extraído e uma de catálogo (URN e `sourceId`). -/
def mesmaFonteTextoCatalogo (evTexto evCatalogo : FonteTrecho) : Bool :=
  evTexto.urn == evCatalogo.urn && evTexto.sourceId == evCatalogo.sourceId

/-- Mesmo registro de catálogo entre dois campos canônicos (tipo, URN, `sourceId`, snapshot e SHA-256). -/
def mesmoCatalogo (ev1 ev2 : FonteTrecho) : Bool :=
  ev1.tipoFonte == .catalogoSapl &&
  ev2.tipoFonte == .catalogoSapl &&
  ev1.urn == ev2.urn &&
  ev1.sourceId == ev2.sourceId &&
  ev1.snapshot == ev2.snapshot &&
  ev1.sha256 == ev2.sha256

/-- Evidência verificada pelo kernel: o trecho citado decodifica exatamente para
    `(dia, mes, ano)` na gramática estrita e a data não existe no calendário. -/
def DataExtraidaConfere (ev : FonteTrecho) (dia mes ano : Nat) : Prop :=
  ev.papel = "data_citada" ∧
  ev.tipoFonte = .textoExtraido ∧
  ev.ponteiroJson = "" ∧
  BrLaw.Texto.decodificarDataExtenso ev.trechoExato = some (dia, mes, ano) ∧
  BrLaw.Texto.dataValida dia mes ano = false

instance (ev : FonteTrecho) (dia mes ano : Nat) :
    Decidable (DataExtraidaConfere ev dia mes ano) :=
  inferInstanceAs
    (Decidable (ev.papel = "data_citada" ∧
      ev.tipoFonte = .textoExtraido ∧
      ev.ponteiroJson = "" ∧
      BrLaw.Texto.decodificarDataExtenso ev.trechoExato = some (dia, mes, ano) ∧
      BrLaw.Texto.dataValida dia mes ano = false))

/-- Evidência verificada pelo kernel: o trecho citado decodifica exatamente para o par `(p1, p2)`
    na gramática estrita de palavras latinas e `palavrasRepetidas [p1, p2] = [0]`. -/
def PalavraRepetidaExtraidaConfere (ev : FonteTrecho) (p1 p2 : String) : Prop :=
  BrLaw.Texto.decodificarParPalavras ev.trechoExato = some (p1, p2) ∧
  BrLaw.Texto.palavrasRepetidas [p1, p2] = [0]

instance (ev : FonteTrecho) (p1 p2 : String) :
    Decidable (PalavraRepetidaExtraidaConfere ev p1 p2) :=
  inferInstanceAs
    (Decidable (BrLaw.Texto.decodificarParPalavras ev.trechoExato = some (p1, p2) ∧
      BrLaw.Texto.palavrasRepetidas [p1, p2] = [0]))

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

private def ehDigitoAscii (c : Char) : Bool :=
  '0' ≤ c && c ≤ '9'

private def ehAlfanumLatina (c : Char) : Bool :=
  BrLaw.Texto.ehLetraLatina c || ehDigitoAscii c

private def minusculaSemAcento (c : Char) : Char :=
  match BrLaw.Texto.minusculaLatina c with
  | 'á' | 'à' | 'â' | 'ã' | 'ä' => 'a'
  | 'é' | 'è' | 'ê' | 'ë' => 'e'
  | 'í' | 'ì' | 'î' | 'ï' => 'i'
  | 'ó' | 'ò' | 'ô' | 'õ' | 'ö' => 'o'
  | 'ú' | 'ù' | 'û' | 'ü' => 'u'
  | 'ç' => 'c'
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
  | '-' :: c :: rest =>
    if ehLetraMaiusculaAscii c then
      match rest with
      | nxt :: _ =>
        if ehAlfanumLatina nxt then none
        else some (c.toNat - 'A'.toNat + 1, rest)
      | [] => some (c.toNat - 'A'.toNat + 1, [])
    else
      none
  | '-' :: [] => none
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

private def propagarRevogacaoClausula (linhas : List (LinhaEscaneada × Bool)) : List LinhaEscaneada :=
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

private def finalizarLinhaScan
    (curRev : List Char)
    (prevRefArt prevRefSub : Bool)
    (lineCount : Nat)
    (acc : List (LinhaEscaneada × Bool)) :
    Option (Bool × Bool × Nat × List (LinhaEscaneada × Bool)) :=
  let nextLineCount := lineCount + 1
  if nextLineCount > maxLinhasRecorte then none
  else
    let ln := match curRev with | '\r' :: t => t.reverse | _ => curRev.reverse
    match classificarLinha prevRefArt prevRefSub ln with
    | .invalida => none
    | item =>
      let (nextRefArt, nextRefSub) :=
        if (pularEspacosH ln).isEmpty then (prevRefArt, prevRefSub)
        else (linhaAnteriorIndicaReferenciaQuebrada ln true,
              linhaAnteriorIndicaReferenciaQuebrada ln false)
      some (nextRefArt, nextRefSub, nextLineCount, (item, contemMarcadorRevogado ln) :: acc)

/-- Escaneia um `FonteTrecho` contíguo (em `trechoExato` ou `trechoPartes`) respeitando
    os limites de codepoints e linhas, processando uma linha por vez sem materializar o
    recorte inteiro em `List Char`.
    Retorna `none` se vazio, acima do limite, ou se houver qualquer linha inválida/ambígua. -/
def escanearRecorte (ev : FonteTrecho) : Option (List LinhaEscaneada) :=
  match ev.partesTexto with
  | none => none
  | some partes =>
    let rec feedChars
        (rest : List Char)
        (curRev : List Char)
        (charCount lineCount : Nat)
        (prevRefArt prevRefSub : Bool)
        (acc : List (LinhaEscaneada × Bool)) :
        Option (List Char × Nat × Nat × Bool × Bool × List (LinhaEscaneada × Bool)) :=
      match rest with
      | [] => some (curRev, charCount, lineCount, prevRefArt, prevRefSub, acc)
      | c :: tail =>
        let nextCharCount := charCount + 1
        if nextCharCount > maxCodepointsRecorte then none
        else if c == '\n' then
          match finalizarLinhaScan curRev prevRefArt prevRefSub lineCount acc with
          | none => none
          | some (nRefArt, nRefSub, nLines, nAcc) =>
            feedChars tail [] nextCharCount nLines nRefArt nRefSub nAcc
        else
          feedChars tail (c :: curRev) nextCharCount lineCount prevRefArt prevRefSub acc
    let rec goPartes
        (ps : List String)
        (curRev : List Char)
        (charCount lineCount : Nat)
        (prevRefArt prevRefSub : Bool)
        (acc : List (LinhaEscaneada × Bool)) :
        Option (List (LinhaEscaneada × Bool)) :=
      match ps with
      | [] =>
        if charCount == 0 then none
        else
          match finalizarLinhaScan curRev prevRefArt prevRefSub lineCount acc with
          | none => none
          | some (_, _, _, nAcc) => some nAcc.reverse
      | p :: tail =>
        match feedChars (BrLaw.Texto.stringToChars p) curRev charCount lineCount prevRefArt prevRefSub acc with
        | none => none
        | some (curRev', charCount', lineCount', prevRefArt', prevRefSub', acc') =>
          goPartes tail curRev' charCount' lineCount' prevRefArt' prevRefSub' acc'
    match goPartes partes [] 0 0 false false [] with
    | none => none
    | some raw => some (propagarRevogacaoClausula raw)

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

def verificarDuplicadoExtraido (ev : FonteTrecho) (tipo : TipoCabecalho) (dups : List Desig) : Bool :=
  match escanearRecorte ev with
  | none => false
  | some linhas =>
    match extrairSequenciaMesmoPai linhas tipo (tipo == .paragrafo) with
    | none => false
    | some seq => BrLaw.todosDuplicados seq dups

/-- Evidência verificada pelo kernel para duplicidade de artigos, parágrafos, incisos ou alíneas:
    toda designação em `dups` aparece em pelo menos duas linhas distintas dentro de uma mesma
    ocorrência do dispositivo pai no recorte contíguo `ev`. -/
def DuplicadoExtraidoConfere (ev : FonteTrecho) (tipo : TipoCabecalho) (dups : List Desig) : Prop :=
  verificarDuplicadoExtraido ev tipo dups = true

instance (ev : FonteTrecho) (tipo : TipoCabecalho) (dups : List Desig) :
    Decidable (DuplicadoExtraidoConfere ev tipo dups) :=
  inferInstanceAs (Decidable (verificarDuplicadoExtraido ev tipo dups = true))

def verificarSaltoExtraido
    (ev : FonteTrecho) (tipo : TipoCabecalho) (anterior posterior : Desig) : Bool :=
  match escanearRecorte ev with
  | none => false
  | some linhas =>
    match extrairSequenciaMesmoPai linhas tipo (tipo == .paragrafo) with
    | none => false
    | some seq => BrLaw.temSalto seq anterior posterior

/-- Evidência verificada pelo kernel para salto de numeração de artigos, parágrafos, incisos ou
    alíneas: `(anterior, posterior)` são irmãos consecutivos no recorte contíguo `ev` dentro de uma
    única ocorrência do pai, contando inclusive irmãos revogados/vetados. -/
def SaltoExtraidoConfere (ev : FonteTrecho) (tipo : TipoCabecalho) (anterior posterior : Desig) : Prop :=
  verificarSaltoExtraido ev tipo anterior posterior = true

instance (ev : FonteTrecho) (tipo : TipoCabecalho) (anterior posterior : Desig) :
    Decidable (SaltoExtraidoConfere ev tipo anterior posterior) :=
  inferInstanceAs (Decidable (verificarSaltoExtraido ev tipo anterior posterior = true))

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

def verificarCoexistenciaParagrafoUnico
    (ev : FonteTrecho) (paragrafosAtivos : List Desig) : Bool :=
  match escanearRecorte ev with
  | none => false
  | some linhas =>
    match extrairParagrafosAtivosMesmoArtigo linhas with
    | none => false
    | some ativos =>
      BrLaw.Regras.conflitoParagrafoUnico ativos &&
      BrLaw.Regras.conflitoParagrafoUnico paragrafosAtivos &&
      paragrafosAtivos.all (fun p => ativos.contains p)

/-- Evidência verificada pelo kernel para coexistência de `Parágrafo único` e `§ nº` ativos
    na mesma ocorrência de artigo (LC 95/1998, art. 10, II). -/
def CoexistenciaParagrafoUnicoConfere (ev : FonteTrecho) (paragrafosAtivos : List Desig) : Prop :=
  verificarCoexistenciaParagrafoUnico ev paragrafosAtivos = true

instance (ev : FonteTrecho) (paragrafosAtivos : List Desig) :
    Decidable (CoexistenciaParagrafoUnicoConfere ev paragrafosAtivos) :=
  inferInstanceAs (Decidable (verificarCoexistenciaParagrafoUnico ev paragrafosAtivos = true))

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

def verificarParagrafoUnicoNumerado (ev : FonteTrecho) (artigo : Desig) : Bool :=
  match escanearRecorte ev with
  | none => false
  | some linhas =>
    match extrairParagrafosArtigoCompleto linhas artigo with
    | none => false
    | some (ativos, revogados) =>
      BrLaw.Regras.paragrafoNumeradoIsolado ativos revogados

/-- Evidência verificada pelo kernel para `§ 1º` isolado (LC 95/1998, art. 10, II):
    o recorte cobre integralmente `artigo` desde seu cabeçalho até a fronteira terminal
    (próximo artigo ou fechamento/anexo) e contém exaustivamente apenas `§ 1º` ativo e nenhum
    parágrafo revogado ou `Parágrafo único`. -/
def ParagrafoUnicoNumeradoConfere (ev : FonteTrecho) (artigo : Desig) : Prop :=
  verificarParagrafoUnicoNumerado ev artigo = true

instance (ev : FonteTrecho) (artigo : Desig) :
    Decidable (ParagrafoUnicoNumeradoConfere ev artigo) :=
  inferInstanceAs (Decidable (verificarParagrafoUnicoNumerado ev artigo = true))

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

/-- Decodifica estritamente o campo canônico `"data":"YYYY-MM-DD"` do catálogo SAPL
    em `Dia` (`YYYYMMDD`), exigindo dígitos ASCII de largura fixa e data gregoriana válida. -/
def decodificarDataSancao (s : String) : Option Dia :=
  BrLaw.Texto.decodificarCampoDataCatalogo "data" s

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

/-- Evidência verificada pelo kernel: campos canônicos `/data` e `/data_publicacao` do mesmo
    registro de catálogo decodificam para `(dataSancao, dataPublicacao)` e publicação < sanção. -/
def PublicacaoAnteriorSancaoExtraidaConfere
    (evSancao evPublicacao : FonteTrecho) (dataSancao dataPublicacao : Nat) : Prop :=
  evSancao.papel = "metadado_sancao" ∧
  evSancao.ponteiroJson = "/data" ∧
  evPublicacao.papel = "metadado_publicacao" ∧
  evPublicacao.ponteiroJson = "/data_publicacao" ∧
  mesmoCatalogo evSancao evPublicacao = true ∧
  BrLaw.Texto.decodificarCampoDataCatalogo "data" evSancao.trechoExato = some dataSancao ∧
  BrLaw.Texto.decodificarCampoDataCatalogo "data_publicacao" evPublicacao.trechoExato = some dataPublicacao ∧
  BrLaw.Regras.publicacaoAnteriorSancao dataSancao dataPublicacao = true

instance (evSancao evPublicacao : FonteTrecho) (dataSancao dataPublicacao : Nat) :
    Decidable (PublicacaoAnteriorSancaoExtraidaConfere evSancao evPublicacao dataSancao dataPublicacao) :=
  inferInstanceAs
    (Decidable (evSancao.papel = "metadado_sancao" ∧
      evSancao.ponteiroJson = "/data" ∧
      evPublicacao.papel = "metadado_publicacao" ∧
      evPublicacao.ponteiroJson = "/data_publicacao" ∧
      mesmoCatalogo evSancao evPublicacao = true ∧
      BrLaw.Texto.decodificarCampoDataCatalogo "data" evSancao.trechoExato = some dataSancao ∧
      BrLaw.Texto.decodificarCampoDataCatalogo "data_publicacao" evPublicacao.trechoExato = some dataPublicacao ∧
      BrLaw.Regras.publicacaoAnteriorSancao dataSancao dataPublicacao = true))

/-- Evidência verificada pelo kernel: trecho de prazo com verbo gatilho + campo `/data_publicacao`
    da mesma norma decodificam para `(prazo, publicacao)` e o prazo já estava vencido. -/
def PrazoVencidoExtraidoConfere
    (evPrazo evPublicacao : FonteTrecho) (prazo publicacao : Nat) : Prop :=
  evPrazo.papel = "prazo_citado" ∧
  evPrazo.tipoFonte = .textoExtraido ∧
  evPrazo.ponteiroJson = "" ∧
  evPublicacao.papel = "data_publicacao" ∧
  evPublicacao.tipoFonte = .catalogoSapl ∧
  evPublicacao.ponteiroJson = "/data_publicacao" ∧
  mesmaFonteTextoCatalogo evPrazo evPublicacao = true ∧
  BrLaw.Texto.decodificarPrazoExtenso evPrazo.trechoExato = some prazo ∧
  BrLaw.Texto.decodificarCampoDataCatalogo "data_publicacao" evPublicacao.trechoExato = some publicacao ∧
  BrLaw.Texto.prazoVencidoNaPublicacao prazo publicacao = true

instance (evPrazo evPublicacao : FonteTrecho) (prazo publicacao : Nat) :
    Decidable (PrazoVencidoExtraidoConfere evPrazo evPublicacao prazo publicacao) :=
  inferInstanceAs
    (Decidable (evPrazo.papel = "prazo_citado" ∧
      evPrazo.tipoFonte = .textoExtraido ∧
      evPrazo.ponteiroJson = "" ∧
      evPublicacao.papel = "data_publicacao" ∧
      evPublicacao.tipoFonte = .catalogoSapl ∧
      evPublicacao.ponteiroJson = "/data_publicacao" ∧
      mesmaFonteTextoCatalogo evPrazo evPublicacao = true ∧
      BrLaw.Texto.decodificarPrazoExtenso evPrazo.trechoExato = some prazo ∧
      BrLaw.Texto.decodificarCampoDataCatalogo "data_publicacao" evPublicacao.trechoExato = some publicacao ∧
      BrLaw.Texto.prazoVencidoNaPublicacao prazo publicacao = true))

/-- Decodifica par numeral/extenso com evidência opcional de `/data` da mesma norma. -/
def decodificarParNumeralEvidencia
    (evNumeral : FonteTrecho) (evDataNorma : Option FonteTrecho) :
    Option (BrLaw.Texto.UnidadeNumeral × Nat × Nat) :=
  if evNumeral.papel != "numeral_extenso" ||
     evNumeral.tipoFonte != .textoExtraido ||
     evNumeral.ponteiroJson != "" then
    none
  else
    match evDataNorma with
    | none => BrLaw.Texto.decodificarParNumeral evNumeral.trechoExato none
    | some evData =>
      if evData.papel != "data_norma" ||
         evData.tipoFonte != .catalogoSapl ||
         evData.ponteiroJson != "/data" ||
         !mesmaFonteTextoCatalogo evNumeral evData then
        none
      else
        match BrLaw.Texto.decodificarCampoDataCatalogo "data" evData.trechoExato with
        | some d => BrLaw.Texto.decodificarParNumeral evNumeral.trechoExato (some d)
        | none => none

/-- Evidência verificada pelo kernel: par numeral/extenso decodifica para `(unidade, numerico, porExtenso)`
    (usando `/data` da mesma norma quando exigido pela moeda histórica) e os valores divergem. -/
def NumeralExtensoDivergenteExtraidoConfere
    (evNumeral : FonteTrecho) (evDataNorma : Option FonteTrecho)
    (unidade : BrLaw.Texto.UnidadeNumeral) (numerico porExtenso : Nat) : Prop :=
  decodificarParNumeralEvidencia evNumeral evDataNorma = some (unidade, numerico, porExtenso) ∧
  numerico ≠ porExtenso

instance (evNumeral : FonteTrecho) (evDataNorma : Option FonteTrecho)
    (unidade : BrLaw.Texto.UnidadeNumeral) (numerico porExtenso : Nat) :
    Decidable (NumeralExtensoDivergenteExtraidoConfere evNumeral evDataNorma unidade numerico porExtenso) :=
  inferInstanceAs
    (Decidable (decodificarParNumeralEvidencia evNumeral evDataNorma = some (unidade, numerico, porExtenso) ∧
      numerico ≠ porExtenso))

/-- Decodifica bloco contíguo de crédito adicional a partir de `FonteTrecho`
    (suportando `trechoExato` ou `trechoPartes`). -/
def decodificarBlocoCreditoEvidencia (evBloco : FonteTrecho) : Option (Nat × List Nat) :=
  match evBloco.partesTexto with
  | none => none
  | some partes => BrLaw.Texto.decodificarBlocoCreditoPartes partes

/-- Evidência verificada pelo kernel: bloco contíguo de crédito adicional decodifica para
    `(declarado, parcelas)` com fechamento TOTAL = declarado e `somaConfere = false`. -/
def CreditoAdicionalSomaIncorretaExtraidaConfere
    (evBloco : FonteTrecho) (declarado : Nat) (parcelas : List Nat) : Prop :=
  evBloco.papel = "bloco_credito" ∧
  evBloco.tipoFonte = .textoExtraido ∧
  evBloco.ponteiroJson = "" ∧
  decodificarBlocoCreditoEvidencia evBloco = some (declarado, parcelas) ∧
  BrLaw.Regras.somaConfere declarado parcelas = false

instance (evBloco : FonteTrecho) (declarado : Nat) (parcelas : List Nat) :
    Decidable (CreditoAdicionalSomaIncorretaExtraidaConfere evBloco declarado parcelas) :=
  inferInstanceAs
    (Decidable (evBloco.papel = "bloco_credito" ∧
      evBloco.tipoFonte = .textoExtraido ∧
      evBloco.ponteiroJson = "" ∧
      decodificarBlocoCreditoEvidencia evBloco = some (declarado, parcelas) ∧
      BrLaw.Regras.somaConfere declarado parcelas = false))

/-- Evidência verificada pelo kernel: trecho de faixa de multa ancorado decodifica para
    `(minVal, maxVal, unidade)` e a faixa está invertida (`faixaOrdenada = false`). -/
def FaixaMultaInvertidaExtraidaConfere
    (evFaixa : FonteTrecho) (minVal maxVal : Nat) (unidade : BrLaw.Texto.UnidadeMulta) : Prop :=
  evFaixa.papel = "faixa_multa" ∧
  evFaixa.tipoFonte = .textoExtraido ∧
  evFaixa.ponteiroJson = "" ∧
  BrLaw.Texto.decodificarFaixaMulta evFaixa.trechoExato = some (minVal, maxVal, unidade) ∧
  BrLaw.Regras.faixaOrdenada minVal maxVal = false

instance (evFaixa : FonteTrecho) (minVal maxVal : Nat) (unidade : BrLaw.Texto.UnidadeMulta) :
    Decidable (FaixaMultaInvertidaExtraidaConfere evFaixa minVal maxVal unidade) :=
  inferInstanceAs
    (Decidable (evFaixa.papel = "faixa_multa" ∧
      evFaixa.tipoFonte = .textoExtraido ∧
      evFaixa.ponteiroJson = "" ∧
      BrLaw.Texto.decodificarFaixaMulta evFaixa.trechoExato = some (minVal, maxVal, unidade) ∧
      BrLaw.Regras.faixaOrdenada minVal maxVal = false))

/-- Regra verificada pelo kernel sobre dados extraídos sem prova formal da extração textual. -/
def RegraSobreDadosExtraidos (_evidencias : List FonteTrecho) (regra : Prop) : Prop :=
  regra

instance (evidencias : List FonteTrecho) (regra : Prop) [Decidable regra] :
    Decidable (RegraSobreDadosExtraidos evidencias regra) :=
  inferInstanceAs (Decidable regra)

example : decodificarDataExtenso "31 de abril de 2024" = some (31, 4, 2024) := by decide
example : decodificarDataExtenso "31 de Março de 2024" = some (31, 3, 2024) := by decide
example : decodificarDataExtenso "31º de abril de 2024" = some (31, 4, 2024) := by decide
example : decodificarDataExtenso "31/04/2024" = none := by decide
example : decodificarCabecalhoArtigo "Art. 1º Dispõe sobre o tema." = some 100 := by decide
example : decodificarCabecalhoArtigo "Art.\u00a01º Um." = some 100 := by decide
example : decodificarCabecalhoArtigo "Art. 14-A. Texto incluído." = some 1401 := by decide
example : decodificarCabecalhoArtigo "Art. 12-l. Malformado." = none := by decide
example : decodificarCabecalhoArtigo "Art. 2º, Par. 1º, Alínea I da Lei 4.320/64" = none := by decide
example : decodificarCabecalhoParagrafo "§ 1º Primeiro." = some 100 := by decide
example : decodificarCabecalhoParagrafo "Parágrafo único. Único." = some 1 := by decide
example : decodificarCabecalhoParagrafo "Parágrafo único do art. 2º." = none := by decide
example : decodificarRomanoCanonico "XIV" = some 14 := by decide
example : decodificarRomanoCanonico "CCLXXXVIII" = some 288 := by decide
example : decodificarRomanoCanonico "MMMDCCCLXXXVIII" = some 3888 := by decide
example : decodificarRomanoCanonico "IIV" = none := by decide
example : decodificarCabecalhoInciso "IV - quarto;" = some 400 := by decide
example : decodificarCabecalhoInciso "IIV - inválido;" = none := by decide
example : decodificarCabecalhoInciso "D) ambíguo;" = none := by decide
example : decodificarCabecalhoAlinea "a) primeira;" = some 100 := by decide
example : decodificarCabecalhoAlinea "b-A) segunda;" = some 201 := by decide
example : ¬ SaltoExtraidoConfere
    { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "", sourceId := 1,
      snapshot := "", sha256 := "", inicio := 0, fim := 33, linhaInicio := 1, linhaFim := 4,
      trechoExato := "I - item:\na) Um;\nb)Dois;\nc) Três." }
    .alinea 100 300 := by decide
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
