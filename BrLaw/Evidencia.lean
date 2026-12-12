import BrLaw.Texto
import BrLaw.Model
import BrLaw.Historico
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
* `ClausulaRevogacaoGenericaConfere` verifica a cláusula genérica de revogação no texto-fonte
  (`ehClausulaRevogacaoGenerica`) e o campo canônico `/data` (`decodificarDataSancao`) da mesma
  norma com `clausulaRevogacaoGenericaProibida = true` (LC 107/2001).
* `AnexoNormativoAusenteConfere` verifica a referência expressa ao anexo da própria norma
  (`ehReferenciaAnexoProprio`), o fecho completo com cláusula de vigência e assinatura sem
  marcador de truncamento (`ehFechoNormaCompleto`) e `BrLaw.Regras.anexoAusente`.
* `ComandoAlteradorDivergenteConfere` verifica que ambos os trechos exatos (`textoComando` e
  `textoTranscrito`) ocorrem no mesmo recorte da lei alteradora com `posComando < posTranscrito`,
  sem `Art.` não citado da lei alteradora no intervalo, com comando de artigo singular e prefixo
  explícito `Art.`/`Artigo` na linha transcrita, provando `comandoDivergente`.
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
* `RemissaoNormaRevogadaConfere`, `RemissaoFuturaConfere`, `RevogacaoDuplicadaConfere` e
  `RemissaoArtigoRevogadoConfere` decodificam os trechos-fonte e campos de catálogo
  diretamente no kernel antes de avaliar a regra.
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

def ehEspaco (c : Char) : Bool :=
  c == ' ' || c == '\t' || c == '\n' || c == '\r' || c == Char.ofNat 0xA0

private def ehEspacoHorizontal (c : Char) : Bool :=
  c == ' ' || c == '\t' || c == Char.ofNat 0xA0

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
  go (BrLaw.Texto.stringToChars s) [] []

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
  String.ofList ((BrLaw.Texto.stringToChars s).map charAsciiMinuscula)

private def normalizarPalavra (s : String) : String :=
  String.ofList ((BrLaw.Texto.stringToChars s).map minusculaPt)

def digitoNat (c : Char) : Option Nat :=
  if '0' ≤ c && c ≤ '9' then some (c.toNat - '0'.toNat) else none

def decodificarNatDigitos (s : String) (minLen maxLen : Nat) : Option Nat :=
  let cs := BrLaw.Texto.stringToChars s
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

/-- Mesmo documento de texto extraído entre dois recortes (tipo, URN, `sourceId`, snapshot e SHA-256). -/
def mesmoTexto (ev1 ev2 : FonteTrecho) : Bool :=
  ev1.tipoFonte == .textoExtraido &&
  ev2.tipoFonte == .textoExtraido &&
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

/-- Limite máximo de codepoints para cláusula de delegação a Decreto verificada no kernel. -/
def maxCodepointsDelegacao : Nat := 1024

private def charTokenDelegacao (c : Char) : Option Char :=
  let a := charAsciiMinuscula c
  if ('a' ≤ a && a ≤ 'z') || ('0' ≤ a && a ≤ '9') then
    some a
  else if c == Char.ofNat 0xB2 then
    some '2'
  else
    none

private def tokenizarDelegacao (cs : List Char) : List (List Char) :=
  let rec go (rest : List Char) (cur : List Char) (acc : List (List Char)) : List (List Char) :=
    match rest with
    | [] =>
      let acc := if cur.isEmpty then acc else cur.reverse :: acc
      acc.reverse
    | c :: tail =>
      match charTokenDelegacao c with
      | some ch => go tail (ch :: cur) acc
      | none =>
        let acc := if cur.isEmpty then acc else cur.reverse :: acc
        go tail [] acc
  go cs [] []

private def ehTokenNumerico (cs : List Char) : Bool :=
  !cs.isEmpty && cs.all (fun c => '0' ≤ c && c ≤ '9')

private def ehMarcadorNumero : List Char → Bool
  | ['n'] | ['n', 'o'] | ['n', 'r'] | ['n', 'g'] | ['n', 'u', 'm', 'e', 'r', 'o'] => true
  | t => ehTokenNumerico t

private def temDelegacaoDecreto : List (List Char) → Bool
  | [] => false
  | ['d', 'e', 'c', 'r', 'e', 't', 'o'] :: next :: rest =>
    if ehMarcadorNumero next then temDelegacaoDecreto rest else true
  | [['d', 'e', 'c', 'r', 'e', 't', 'o']] => true
  | _ :: rest => temDelegacaoDecreto rest

private def ehPalavraProibicao : List Char → Bool
  | ['v', 'e', 'd', 'a', 'd', 'o']
  | ['v', 'e', 'd', 'a', 'd', 'a']
  | ['v', 'e', 'd', 'a', 'd', 'o', 's']
  | ['v', 'e', 'd', 'a', 'd', 'a', 's']
  | ['p', 'r', 'o', 'i', 'b', 'i', 'd', 'o']
  | ['p', 'r', 'o', 'i', 'b', 'i', 'd', 'a']
  | ['p', 'r', 'o', 'i', 'b', 'i', 'd', 'o', 's']
  | ['p', 'r', 'o', 'i', 'b', 'i', 'd', 'a', 's']
  | ['d', 'e', 'f', 'e', 's', 'o']
  | ['d', 'e', 'f', 'e', 's', 'a'] => true
  | _ => false

private def ehVerboNegado : List Char → Bool
  | ['p', 'o', 'd', 'e', 'r', 'a']
  | ['p', 'o', 'd', 'e', 'r', 'a', 'o']
  | ['p', 'o', 'd', 'e']
  | ['p', 'o', 'd', 'e', 'm']
  | ['s', 'e', 'r', 'a']
  | ['s', 'e', 'r', 'a', 'o']
  | ['f', 'i', 'c', 'a']
  | ['f', 'i', 'c', 'a', 'm']
  | ['c', 'a', 'b', 'e']
  | ['c', 'a', 'b', 'e', 'r', 'a']
  | ['a', 'u', 't', 'o', 'r', 'i', 'z', 'a', 'd', 'o']
  | ['a', 'u', 't', 'o', 'r', 'i', 'z', 'a', 'd', 'a']
  | ['p', 'e', 'r', 'm', 'i', 't', 'i', 'd', 'o']
  | ['p', 'e', 'r', 'm', 'i', 't', 'i', 'd', 'a']
  | ['a', 'd', 'm', 'i', 't', 'i', 'd', 'o']
  | ['a', 'd', 'm', 'i', 't', 'i', 'd', 'a']
  | ['f', 'i', 'x', 'a', 'r']
  | ['d', 'e', 'f', 'i', 'n', 'i', 'r']
  | ['e', 's', 't', 'a', 'b', 'e', 'l', 'e', 'c', 'e', 'r']
  | ['c', 'o', 'n', 'c', 'e', 'd', 'e', 'r']
  | ['a', 't', 'u', 'a', 'l', 'i', 'z', 'a', 'r']
  | ['r', 'e', 'a', 'j', 'u', 's', 't', 'a', 'r']
  | ['f', 'a', 'r', 'a'] => true
  | _ => false

private def temProibicaoDelegacao : List (List Char) → Bool
  | [] => false
  | t :: rest =>
    if ehPalavraProibicao t then true
    else
      match t, rest with
      | ['n', 'a', 'o'], next :: tail =>
        if ehVerboNegado next then true
        else if next == ['e'] || next == ['s', 'e'] then
          match tail with
          | next2 :: _ => if ehVerboNegado next2 then true else temProibicaoDelegacao rest
          | [] => false
        else
          temProibicaoDelegacao rest
      | _, _ => temProibicaoDelegacao rest

private def ehIndiceSimples : List Char → Bool
  | ['i', 'n', 'p', 'c']
  | ['i', 'p', 'c', 'a']
  | ['i', 'g', 'p', 'm']
  | ['i', 'g', 'p']
  | ['u', 'f', 'm']
  | ['u', 'f', 'i', 'r']
  | ['v', 'r']
  | ['v', 'r', 'm']
  | ['u', 'f', 'e', 's', 'p']
  | ['s', 'e', 'l', 'i', 'c']
  | ['t', 'r']
  | ['i', 'p', 'c'] => true
  | _ => false

private def temIndiceInflacao : List (List Char) → Bool
  | [] => false
  | t :: rest =>
    if ehIndiceSimples t then true
    else
      match t, rest with
      | ['c', 'o', 'r', 'r', 'e', 'c', 'a', 'o'], ['m', 'o', 'n', 'e', 't', 'a', 'r', 'i', 'a'] :: _ => true
      | ['a', 't', 'u', 'a', 'l', 'i', 'z', 'a', 'c', 'a', 'o'], ['m', 'o', 'n', 'e', 't', 'a', 'r', 'i', 'a'] :: _ => true
      | ['i', 'n', 'd', 'i', 'c', 'e'], ['o', 'f', 'i', 'c', 'i', 'a', 'l'] :: _ => true
      | ['i', 'n', 'd', 'i', 'c', 'e', 's'], ['o', 'f', 'i', 'c', 'i', 'a', 'i', 's'] :: _ => true
      | ['v', 'a', 'r', 'i', 'a', 'c', 'a', 'o'], ['i', 'n', 'f', 'l', 'a', 'c', 'i', 'o', 'n', 'a', 'r', 'i', 'a'] :: _ => true
      | ['v', 'a', 'r', 'i', 'a', 'c', 'a', 'o'], ['m', 'o', 'n', 'e', 't', 'a', 'r', 'i', 'a'] :: _ => true
      | ['r', 'e', 'a', 'j', 'u', 's', 't', 'e'], ['m', 'o', 'n', 'e', 't', 'a', 'r', 'i', 'o'] :: _ => true
      | ['v', 'a', 'l', 'o', 'r'], ['d', 'e'] :: ['r', 'e', 'f', 'e', 'r', 'e', 'n', 'c', 'i', 'a'] :: _ => true
      | _, _ => temIndiceInflacao rest

private def pularMoeda : List (List Char) → List (List Char)
  | ['r'] :: rest => rest
  | ['r', 's'] :: rest => rest
  | xs => xs

private def pularNumero : List (List Char) → Option (List (List Char))
  | n :: rest =>
    if ehTokenNumerico n then
      let rec go : List (List Char) → List (List Char)
        | m :: tail => if ehTokenNumerico m then go tail else m :: tail
        | [] => []
      some (go rest)
    else
      none
  | [] => none

private def ehPalavraFaixa : List Char → Bool
  | ['m', 'i', 'n', 'i', 'm', 'o']
  | ['m', 'a', 'x', 'i', 'm', 'o']
  | ['p', 'i', 's', 'o']
  | ['t', 'e', 't', 'o']
  | ['f', 'a', 'i', 'x', 'a']
  | ['l', 'i', 'm', 'i', 't', 'e', 's'] => true
  | _ => false

private def temFaixaLegalMulta : List (List Char) → Bool
  | [] => false
  | t :: rest =>
    if ehPalavraFaixa t then true
    else
      match t with
      | ['d', 'e'] =>
        match pularNumero (pularMoeda rest) with
        | some (conn :: rest2) =>
          if conn == ['a'] || conn == ['a', 't', 'e'] then
            match pularNumero (pularMoeda rest2) with
            | some _ => true
            | none => temFaixaLegalMulta rest
          else
            temFaixaLegalMulta rest
        | _ => temFaixaLegalMulta rest
      | ['e', 'n', 't', 'r', 'e'] =>
        match pularNumero (pularMoeda rest) with
        | some (['e'] :: rest2) =>
          match pularNumero (pularMoeda rest2) with
          | some _ => true
          | none => temFaixaLegalMulta rest
        | _ => temFaixaLegalMulta rest
      | _ => temFaixaLegalMulta rest

private def ehMulta : List Char → Bool
  | ['m', 'u', 'l', 't', 'a'] | ['m', 'u', 'l', 't', 'a', 's'] => true
  | _ => false

private def ehValor : List Char → Bool
  | ['v', 'a', 'l', 'o', 'r'] | ['v', 'a', 'l', 'o', 'r', 'e', 's'] => true
  | _ => false

private def ehVerboFixacao : List Char → Bool
  | ['f', 'i', 'x', 'a', 'd', 'o']
  | ['f', 'i', 'x', 'a', 'd', 'o', 's']
  | ['f', 'i', 'x', 'a', 'd', 'a']
  | ['f', 'i', 'x', 'a', 'd', 'a', 's']
  | ['f', 'i', 'x', 'a', 'c', 'a', 'o']
  | ['f', 'i', 'x', 'a', 'r']
  | ['d', 'e', 'f', 'i', 'n', 'i', 'd', 'o']
  | ['d', 'e', 'f', 'i', 'n', 'i', 'd', 'o', 's']
  | ['d', 'e', 'f', 'i', 'n', 'i', 'd', 'a']
  | ['d', 'e', 'f', 'i', 'n', 'i', 'd', 'a', 's']
  | ['d', 'e', 'f', 'i', 'n', 'i', 'r']
  | ['e', 's', 't', 'a', 'b', 'e', 'l', 'e', 'c', 'i', 'd', 'o']
  | ['e', 's', 't', 'a', 'b', 'e', 'l', 'e', 'c', 'i', 'd', 'o', 's']
  | ['e', 's', 't', 'a', 'b', 'e', 'l', 'e', 'c', 'i', 'd', 'a']
  | ['e', 's', 't', 'a', 'b', 'e', 'l', 'e', 'c', 'i', 'd', 'a', 's']
  | ['e', 's', 't', 'a', 'b', 'e', 'l', 'e', 'c', 'e', 'r']
  | ['a', 'r', 'b', 'i', 't', 'r', 'a', 'd', 'o']
  | ['a', 'r', 'b', 'i', 't', 'r', 'a', 'd', 'o', 's'] => true
  | _ => false

private def ehReducao : List Char → Bool
  | ['r', 'e', 'd', 'u', 'c', 'a', 'o']
  | ['r', 'e', 'd', 'u', 'c', 'o', 'e', 's']
  | ['d', 'e', 's', 'c', 'o', 'n', 't', 'o']
  | ['d', 'e', 's', 'c', 'o', 'n', 't', 'o', 's'] => true
  | _ => false

private def ehVerboReducao : List Char → Bool
  | ['e', 's', 't', 'a', 'b', 'e', 'l', 'e', 'c', 'e', 'r']
  | ['c', 'o', 'n', 'c', 'e', 'd', 'e', 'r']
  | ['f', 'i', 'x', 'a', 'r']
  | ['d', 'e', 'f', 'i', 'n', 'i', 'r']
  | ['i', 'n', 's', 't', 'i', 't', 'u', 'i', 'r']
  | ['o', 'u', 't', 'o', 'r', 'g', 'a', 'r']
  | ['a', 'u', 't', 'o', 'r', 'i', 'z', 'a', 'd', 'o']
  | ['a', 'u', 't', 'o', 'r', 'i', 'z', 'a', 'd', 'a']
  | ['p', 'o', 'd', 'e', 'r', 'a'] => true
  | _ => false

private def ehTributo : List Char → Bool
  | ['i', 's', 's', 'q', 'n']
  | ['i', 's', 's']
  | ['i', 'p', 't', 'u']
  | ['i', 't', 'b', 'i']
  | ['t', 'a', 'x', 'a']
  | ['t', 'a', 'x', 'a', 's']
  | ['t', 'r', 'i', 'b', 'u', 't', 'o']
  | ['t', 'r', 'i', 'b', 'u', 't', 'o', 's']
  | ['i', 'm', 'p', 'o', 's', 't', 'o']
  | ['i', 'm', 'p', 'o', 's', 't', 'o', 's'] => true
  | _ => false

private def ehOrcamento : List Char → Bool
  | ['d', 'o', 't', 'a', 'c', 'a', 'o']
  | ['d', 'o', 't', 'a', 'c', 'o', 'e', 's']
  | ['o', 'r', 'c', 'a', 'm', 'e', 'n', 't', 'a', 'r', 'i', 'a']
  | ['o', 'r', 'c', 'a', 'm', 'e', 'n', 't', 'a', 'r', 'i', 'a', 's']
  | ['e', 'm', 'p', 'e', 'n', 'h', 'o']
  | ['e', 'm', 'p', 'e', 'n', 'h', 'o', 's'] => true
  | _ => false

private def ehAtualizacao : List Char → Bool
  | ['a', 't', 'u', 'a', 'l', 'i', 'z', 'a', 'c', 'a', 'o']
  | ['a', 't', 'u', 'a', 'l', 'i', 'z', 'a', 'r']
  | ['a', 't', 'u', 'a', 'l', 'i', 'z', 'a', 'r', 'a']
  | ['a', 't', 'u', 'a', 'l', 'i', 'z', 'a', 'd', 'o', 's']
  | ['a', 't', 'u', 'a', 'l', 'i', 'z', 'a', 'd', 'a', 's']
  | ['r', 'e', 'a', 'j', 'u', 's', 't', 'e']
  | ['r', 'e', 'a', 'j', 'u', 's', 't', 'a', 'r']
  | ['r', 'e', 'v', 'i', 's', 'a', 'o']
  | ['r', 'e', 'v', 'i', 's', 'a', 'r'] => true
  | _ => false

private def ehVenal : List Char → Bool
  | ['v', 'e', 'n', 'a', 'l'] | ['v', 'e', 'n', 'a', 'i', 's'] => true
  | _ => false

private def ehM2IptuVenal : List Char → Bool
  | ['m', '2'] | ['i', 'p', 't', 'u'] | ['v', 'e', 'n', 'a', 'l'] | ['v', 'e', 'n', 'a', 'i', 's'] => true
  | _ => false

private def temTabelaDeValores : List (List Char) → Bool
  | [] => false
  | ['t', 'a', 'b', 'e', 'l', 'a'] :: ['d', 'e'] :: ['v', 'a', 'l', 'o', 'r', 'e', 's'] :: _ => true
  | _ :: rest => temTabelaDeValores rest

private def temPlantaGenerica : List (List Char) → Bool
  | [] => false
  | ['p', 'l', 'a', 'n', 't', 'a'] :: ['g', 'e', 'n', 'e', 'r', 'i', 'c', 'a'] :: _ => true
  | _ :: rest => temPlantaGenerica rest

/-- Decodifica estritamente uma cláusula textual de delegação a Decreto em matéria
    sob reserva legal estrita (multas, reduções tributárias ou Tabela de Valores do IPTU). -/
def decodificarClausulaDelegacao (s : String) : Option BrLaw.Regras.ClausulaDelegacao :=
  let cs := BrLaw.Texto.stringToChars s
  if cs.isEmpty || cs.length > maxCodepointsDelegacao then none
  else if ehEspaco (cs.headD ' ') || ehEspaco (cs.getLastD ' ') then none
  else
    let toks := tokenizarDelegacao cs
    if !temDelegacaoDecreto toks || temProibicaoDelegacao toks then none
    else if toks.any ehMulta && toks.any ehValor && toks.any ehVerboFixacao then
      some {
        materia := .fixacaoMultaSemFaixa,
        instrumento := .decreto,
        possuiLimiteInflacaoOuFaixaLegal := temIndiceInflacao toks || temFaixaLegalMulta toks
      }
    else if toks.any ehReducao && toks.any ehVerboReducao && toks.any ehTributo && !toks.any ehOrcamento then
      some {
        materia := .reducaoTributaria,
        instrumento := .decreto,
        possuiLimiteInflacaoOuFaixaLegal := false
      }
    else
      let temTabelaIptu :=
        temTabelaDeValores toks ||
        (toks.any (fun t => t == ['v', 'a', 'l', 'o', 'r', 'e', 's']) &&
          (toks.any ehM2IptuVenal || temPlantaGenerica toks)) ||
        (toks.any (fun t => t == ['v', 'a', 'l', 'o', 'r']) && toks.any ehVenal)
      if toks.any ehAtualizacao && temTabelaIptu && !toks.any (fun t => t == ['d', 'e', 's', 'c', 'r', 'i', 't', 'i', 'v', 'o']) then
        some {
          materia := .atualizacaoTabelaIptuSemIndice,
          instrumento := .decreto,
          possuiLimiteInflacaoOuFaixaLegal := temIndiceInflacao toks
        }
      else
        none

/-- Evidência verificada pelo kernel para `delegacao_decreto_reserva_legal`:
    o trecho textual decodifica estritamente para a `ClausulaDelegacao` declarada
    e satisfaz `BrLaw.Regras.violaReservaLegal`. -/
def DelegacaoDecretoReservaLegalConfere
    (evClausula : FonteTrecho) (c : BrLaw.Regras.ClausulaDelegacao) : Prop :=
  evClausula.papel = "clausula_delegacao_decreto" ∧
  evClausula.tipoFonte = .textoExtraido ∧
  evClausula.ponteiroJson = "" ∧
  decodificarClausulaDelegacao evClausula.trechoExato = some c ∧
  BrLaw.Regras.violaReservaLegal c

instance (evClausula : FonteTrecho) (c : BrLaw.Regras.ClausulaDelegacao) :
    Decidable (DelegacaoDecretoReservaLegalConfere evClausula c) := by
  unfold DelegacaoDecretoReservaLegalConfere
  infer_instance

/-- Limite de codepoints para cláusula de vinculação ao salário mínimo no kernel. -/
private def maxCodepointsClausulaSM : Nat := 1024

private def ehCharTokenSM (c : Char) : Bool :=
  ('a' ≤ c && c ≤ 'z') || ('0' ≤ c && c ≤ '9')

private def ehDigitoChar (c : Char) : Bool :=
  '0' ≤ c && c ≤ '9'

private def tokenizarClausulaSM (s : String) : Option (List String) :=
  let cs := BrLaw.Texto.stringToChars s
  if cs.isEmpty || cs.length > maxCodepointsClausulaSM then none
  else
    match cs with
    | [] => none
    | c0 :: _ =>
      if ehEspaco c0 then none
      else
        let rec ultimoEspaco : List Char → Bool
          | [] => false
          | [c] => ehEspaco c
          | _ :: rest => ultimoEspaco rest
        if ultimoEspaco cs then none
        else
          let flush (cur : List Char) (acc : List String) : List String :=
            if cur.isEmpty then acc else String.ofList cur.reverse :: acc
          let rec go (rest : List Char) (cur : List Char) (acc : List String) : List String :=
            match rest with
            | [] => (flush cur acc).reverse
            | raw :: more =>
              let c := charAsciiMinuscula raw
              if c == '(' then
                go more [] ("(" :: flush cur acc)
              else if c == ')' then
                go more [] (")" :: flush cur acc)
              else if c == '½' then
                go more [] ("½" :: flush cur acc)
              else if c == '⅓' then
                go more [] ("⅓" :: flush cur acc)
              else if c == '¼' then
                go more [] ("¼" :: flush cur acc)
              else if ehCharTokenSM c then
                go more (c :: cur) acc
              else if (c == ',' || c == '/') then
                match cur, more with
                | prev :: _, nxt :: _ =>
                  if ehDigitoChar prev && ehDigitoChar (charAsciiMinuscula nxt) then
                    go more (c :: cur) acc
                  else
                    go more [] (flush cur acc)
                | _, _ => go more [] (flush cur acc)
              else if c == '%' then
                match cur with
                | prev :: _ =>
                  if ehDigitoChar prev then
                    go more [] (String.ofList (('%' :: cur).reverse) :: acc)
                  else
                    go more [] (flush cur acc)
                | [] => go more [] acc
              else
                go more [] (flush cur acc)
          some (go cs [] [])

private def ehParSalarioMinimo (a b : String) : Bool :=
  (a == "salario" && b == "minimo") || (a == "salarios" && b == "minimos")

private def contemParSalarioMinimo : List String → Bool
  | a :: b :: rest => ehParSalarioMinimo a b || contemParSalarioMinimo (b :: rest)
  | _ => false

private def ehTermoIndexadoSM (t : String) : Bool :=
  t == "bolsa" || t == "bolsas" || t == "estagio" || t == "estagiario" || t == "estagiarios" ||
  t == "auxilio" || t == "auxilios" || t == "subsidio" || t == "subsidios" ||
  t == "subvencao" || t == "subvencoes" ||
  t == "taxa" || t == "taxas" || t == "tarifa" || t == "tarifas" ||
  t == "adicional" || t == "adicionais" || t == "insalubridade" || t == "periculosidade" ||
  t == "jeton" || t == "jetons" || t == "jetom" || t == "gratificacao" || t == "gratificacoes" ||
  t == "diaria" || t == "diarias" || t == "abono" || t == "abonos" ||
  t == "indenizacao" || t == "remuneracao" || t == "vencimento" || t == "vencimentos" ||
  t == "labore"

private def ehTermoVinculacaoAfirmativaSM (t : String) : Bool :=
  t == "valor" || t == "valores" || t == "quantia" || t == "importancia" ||
  t == "equivalente" || t == "equivale" || t == "equivalencia" ||
  t == "correspondente" || t == "corresponde" ||
  t == "calculado" || t == "calculada" || t == "calculados" || t == "calculadas" || t == "calculo" ||
  t == "incide" || t == "incidira" || t == "incidente" ||
  t == "fixado" || t == "fixada" || t == "fixados" || t == "fixadas" ||
  t == "estipulado" || t == "estipulada" || t == "estabelecido" || t == "estabelecida" ||
  t == "acrescido" || t == "acrescida" || t == "razao" || t == "percentual" ||
  t == "base" || t == "ate" || t == "maximo" || t == "limite" || t == "limitado" || t == "limitada" ||
  t == "proporcional" || t == "reajustado" || t == "reajustada" ||
  t == "indexado" || t == "indexada" || t == "vinculado" || t == "vinculada" || t == "referencia"

private def ehModificadorNaoAfirmativoSM (t : String) : Bool :=
  t == "superior" || t == "excedente" ||
  t == "contributiva" || t == "contributivo" ||
  t == "cumulativa" || t == "cumulativo" ||
  t == "incorporavel" || t == "incorporaveis" ||
  t == "remunerada" || t == "remunerado" ||
  t == "obrigatoria" || t == "obrigatorio" ||
  t == "presencial" || t == "docente" ||
  t == "efetiva" || t == "efetivo" || t == "permanente"

private def ehTermoProibicaoVinculacaoSM (t : String) : Bool :=
  t == "vinculacao" || t == "indexacao" || t == "utilizacao" || t == "adocao" ||
  t == "fixacao" || t == "calculo" || t == "base" || t == "referencia" || t == "equivalencia"

private def ehDeterminanteSemSM (t : String) : Bool :=
  t == "qualquer" || t == "quaisquer" || t == "nenhuma" || t == "nenhum" ||
  t == "alguma" || t == "algum" || t == "a" || t == "o" || t == "uma" || t == "um" ||
  t == "tipo" || t == "especie" || t == "forma" || t == "de" || t == "que" ||
  t == "haja" || t == "ter" || t == "tenha" || t == "possuir" || t == "manter"

private def semGovernaVinculacaoSM : List String → Bool
  | [] => false
  | t :: rest =>
    if ehTermoProibicaoVinculacaoSM t then true
    else if ehDeterminanteSemSM t then semGovernaVinculacaoSM rest
    else false

private def temExclusaoSM (toks : List String) : Bool :=
  let semPar := toks.filter (fun t => t != "(" && t != ")")
  let temVinculacaoOuIndexacao := semPar.any (fun t => t == "vinculacao" || t == "indexacao")
  let rec go : List String → Bool
    | [] => false
    | t1 :: rest =>
      let ex1 :=
        t1 == "percapita" || t1 == "hipossuficiencia" || t1 == "equiparacao" ||
        t1 == "rpv" || t1 == "precatorio" || t1 == "precatorios" ||
        t1 == "bpc" || t1 == "loas" ||
        t1 == "multa" || t1 == "multas" ||
        t1 == "desvinculado" || t1 == "desvinculada" || t1 == "desvinculacao" ||
        (t1 == "sem" && semGovernaVinculacaoSM rest) ||
        ((t1 == "vedada" || t1 == "vedado" || t1 == "proibida" || t1 == "proibido") &&
          (contemParSalarioMinimo rest || rest.any ehTermoProibicaoVinculacaoSM || temVinculacaoOuIndexacao))
      if ex1 then true
      else
        match rest with
        | [] => false
        | t2 :: rest2 =>
          let ex2 :=
            (t1 == "renda" && (t2 == "familiar" || t2 == "per" || t2 == "mensal" ||
              t2 == "bruta" || t2 == "liquida" || t2 == "nao" || t2 == "igual" ||
              t2 == "inferior" || t2 == "superior" || t2 == "de" || t2 == "entre")) ||
            ((t1 == "possuir" || t1 == "comprovar" || t1 == "com") && t2 == "renda") ||
            (t1 == "recebem" && t2 == "mensalmente") ||
            ((t1 == "minimo" || t1 == "minimos") && t2 == "per") ||
            ((t1 == "nao" || t1 == "nunca" || t1 == "jamais") &&
              (t2 == "inferior" ||
                (!ehModificadorNaoAfirmativoSM t2 &&
                  (contemParSalarioMinimo rest || rest.any ehTermoVinculacaoAfirmativaSM)))) ||
            (t1 == "piso" && t2 == "salarial") ||
            ((t1 == "nenhum" || t1 == "nenhuma") && (t2 == "servidor" || t2 == "servidora")) ||
            (t1 == "debitos" && t2 == "judiciais") ||
            (t1 == "pequeno" && t2 == "valor") ||
            (t1 == "prestacao" && t2 == "continuada")
          if ex2 then true
          else
            match rest2 with
            | t3 :: _ =>
              let ex3 :=
                (t1 == "abaixo" && t2 == "do" && (t3 == "salario" || t3 == "salarios")) ||
                (t1 == "inferior" && t2 == "ao" && (t3 == "salario" || t3 == "salarios"))
              if ex3 then true else go rest
            | [] => go rest
  go semPar

private def decodificarDecimalEscala (s : String) (escala : Nat) : Option Nat :=
  let cs := BrLaw.Texto.stringToChars s
  let rec splitVirgula (rest : List Char) (intAcc : List Char) : Option (List Char × List Char) :=
    match rest with
    | [] => some (intAcc.reverse, [])
    | ',' :: frac =>
      if frac.contains ',' then none else some (intAcc.reverse, frac)
    | c :: more => splitVirgula more (c :: intAcc)
  let rec parseDigs : List Char → Nat → Option Nat
    | [], acc => some acc
    | c :: more, acc =>
      match digitoNat c with
      | none => none
      | some d => parseDigs more (acc * 10 + d)
  match splitVirgula cs [] with
  | none => none
  | some (intCs, fracCs) =>
    if intCs.isEmpty || intCs.length > 5 || fracCs.length > 4 then none
    else
      match parseDigs intCs 0 with
      | none => none
      | some intVal =>
        if fracCs.isEmpty then some (intVal * escala)
        else
          match parseDigs fracCs 0 with
          | none => none
          | some fracVal =>
            let rec pow10 : Nat → Nat
              | 0 => 1
              | n + 1 => 10 * pow10 n
            let denom := pow10 fracCs.length
            some (intVal * escala + (fracVal * escala) / denom)

private def decodificarCardinalSM (t : String) : Option Nat :=
  match t with
  | "meio" | "meia" | "½" | "1/2" => some 5000
  | "⅓" | "1/3" => some 3333
  | "¼" | "1/4" => some 2500
  | "um" | "uma" => some 10000
  | "dois" | "duas" => some 20000
  | "tres" => some 30000
  | "quatro" => some 40000
  | "cinco" => some 50000
  | "seis" => some 60000
  | "sete" => some 70000
  | "oito" => some 80000
  | "nove" => some 90000
  | "dez" => some 100000
  | _ => none

private def decodificarTokenMultiplicadorSM (t : String) : Option Nat :=
  let cs := BrLaw.Texto.stringToChars t
  match cs.reverse with
  | '%' :: numRev =>
    if numRev.isEmpty then none
    else decodificarDecimalEscala (String.ofList numRev.reverse) 100
  | _ =>
    match decodificarCardinalSM t with
    | some v => some v
    | none => decodificarDecimalEscala t 10000

private def pularParenteseRev : List String → List String
  | ")" :: rest =>
    let rec dropUntilOpen (depth : Nat) : List String → List String
      | [] => []
      | ")" :: more => dropUntilOpen (depth + 1) more
      | "(" :: more => if depth == 0 then more else dropUntilOpen (depth - 1) more
      | _ :: more => dropUntilOpen depth more
    dropUntilOpen 0 rest
  | xs => xs

private def pularConectoresSM (rev : List String) : List String × Bool :=
  let rec go (xs : List String) (viuDireto : Bool) : List String × Bool :=
    match xs with
    | t :: more =>
      if t == "do" || t == "ao" || t == "no" || t == "o" then
        go more true
      else if t == "da" || t == "de" || t == "a" || t == "sobre" || t == "vezes" then
        go more viuDireto
      else
        (xs, viuDireto)
    | [] => ([], viuDireto)
  go rev false

private def decodificarMultiplicadorToksSM (toks : List String) : Option Nat :=
  let rec buscarPrefixo (xs : List String) (prefRev : List String) : Option (List String) :=
    match xs with
    | a :: b :: rest =>
      if ehParSalarioMinimo a b then some prefRev
      else buscarPrefixo (b :: rest) (a :: prefRev)
    | _ => none
  match buscarPrefixo toks [] with
  | none => none
  | some prefRev =>
    let (semCon1, viuDireto1) := pularConectoresSM prefRev
    let semPar := pularParenteseRev semCon1
    let (semCon2, viuDireto2) := pularConectoresSM semPar
    let viuDireto := viuDireto1 || viuDireto2
    match semCon2 with
    | "cento" :: "por" :: numTok :: _ =>
      match decodificarDecimalEscala numTok 100 with
      | some v => if v > 0 then some v else none
      | none => none
    | t :: _ =>
      match decodificarTokenMultiplicadorSM t with
      | some v => if v > 0 then some v else none
      | none => if viuDireto then some 10000 else none
    | [] => if viuDireto then some 10000 else none

/-- Decodifica o multiplicador em basis points (10000 = 1 salário mínimo, 1000 = 10%)
    a partir do trecho exato de uma cláusula de vinculação ao salário mínimo. -/
def decodificarMultiplicadorBpsSM (s : String) : Option Nat :=
  match tokenizarClausulaSM s with
  | none => none
  | some toks => decodificarMultiplicadorToksSM toks

/-- Reconhece estritamente o trecho-fonte de cláusula que indexa afirmativamente bolsa, auxílio,
    subsídio, remuneração ou taxa ao salário mínimo, excluindo multas administrativas (STF Tema 1.244),
    negações expressas de vinculação, critérios de renda/hipossuficiência, garantias de piso salarial
    constitucional, RPV e BPC/LOAS. -/
def ehClausulaVinculacaoSalarioMinimo (s : String) : Bool :=
  match tokenizarClausulaSM s with
  | none => false
  | some toks =>
    contemParSalarioMinimo toks &&
    toks.any ehTermoIndexadoSM &&
    toks.any ehTermoVinculacaoAfirmativaSM &&
    !temExclusaoSM toks

/-- Decodifica em passagem única de tokenização: valida a cláusula e retorna o multiplicador
    em basis points se e somente se `ehClausulaVinculacaoSalarioMinimo s = true`. -/
def decodificarClausulaSalarioMinimoBps (s : String) : Option Nat :=
  match tokenizarClausulaSM s with
  | none => none
  | some toks =>
    if contemParSalarioMinimo toks &&
       toks.any ehTermoIndexadoSM &&
       toks.any ehTermoVinculacaoAfirmativaSM &&
       !temExclusaoSM toks then
      decodificarMultiplicadorToksSM toks
    else none

/-- Evidência verificada pelo kernel para `vinculacao_salario_minimo` (CF/88, art. 7º, IV; SV 4/STF):
    o trecho textual é reconhecido estritamente como cláusula de indexação ao salário mínimo,
    seu multiplicador em basis points confere com `n.multiplicadorBps`, o metadado canônico `/data`
    da mesma norma decodifica para `n.dataNorma`, e `violaVedacaoSalarioMinimo n = true`. -/
def VinculacaoSalarioMinimoConfere
    (evClausula evData : FonteTrecho) (n : BrLaw.Regras.NormaIndexacaoSM) : Prop :=
  evClausula.papel = "clausula_vinculacao_salario_minimo" ∧
  evClausula.tipoFonte = .textoExtraido ∧
  evClausula.ponteiroJson = "" ∧
  evData.papel = "data_norma" ∧
  evData.tipoFonte = .catalogoSapl ∧
  evData.ponteiroJson = "/data" ∧
  mesmaFonteTextoCatalogo evClausula evData = true ∧
  decodificarClausulaSalarioMinimoBps evClausula.trechoExato = some n.multiplicadorBps ∧
  decodificarDataSancao evData.trechoExato = some n.dataNorma ∧
  BrLaw.Regras.violaVedacaoSalarioMinimo n = true

instance (evClausula evData : FonteTrecho) (n : BrLaw.Regras.NormaIndexacaoSM) :
    Decidable (VinculacaoSalarioMinimoConfere evClausula evData n) := by
  unfold VinculacaoSalarioMinimoConfere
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

/-- Evidência verificada pelo kernel para `vigencia_anterior_sancao`:
    a cláusula de vigência no texto extraído decodifica para `(v.dataVigencia, v.declaraRetroatividade)`,
    a data de assinatura interna no mesmo texto decodifica para `v.dataAssinaturaTexto`,
    o campo canônico `/data` do catálogo SAPL da mesma norma decodifica para `v.dataSancaoCatalogo`,
    e `BrLaw.Regras.vigenciaAnteriorSancao v = true`. -/
def VigenciaAnteriorSancaoExtraidaConfere
    (evVigencia evAssinatura evSancao : FonteTrecho)
    (v : BrLaw.Regras.ClausulaVigenciaFixa) : Prop :=
  evVigencia.papel = "clausula_vigencia" ∧
  evVigencia.tipoFonte = .textoExtraido ∧
  evVigencia.ponteiroJson = "" ∧
  evAssinatura.papel = "data_assinatura_texto" ∧
  evAssinatura.tipoFonte = .textoExtraido ∧
  evAssinatura.ponteiroJson = "" ∧
  evSancao.papel = "data_sancao_catalogo" ∧
  evSancao.tipoFonte = .catalogoSapl ∧
  evSancao.ponteiroJson = "/data" ∧
  mesmoTexto evVigencia evAssinatura = true ∧
  mesmaFonteTextoCatalogo evVigencia evSancao = true ∧
  BrLaw.Texto.decodificarClausulaVigenciaFixa evVigencia.trechoExato =
    some (v.dataVigencia, v.declaraRetroatividade) ∧
  BrLaw.Texto.decodificarDataAssinaturaTexto evAssinatura.trechoExato =
    some v.dataAssinaturaTexto ∧
  BrLaw.Texto.decodificarCampoDataCatalogo "data" evSancao.trechoExato =
    some v.dataSancaoCatalogo ∧
  BrLaw.Regras.vigenciaAnteriorSancao v = true

instance (evVigencia evAssinatura evSancao : FonteTrecho)
    (v : BrLaw.Regras.ClausulaVigenciaFixa) :
    Decidable (VigenciaAnteriorSancaoExtraidaConfere evVigencia evAssinatura evSancao v) := by
  unfold VigenciaAnteriorSancaoExtraidaConfere
  infer_instance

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

/-! ## Decodificadores de datas ISO, números e identidade normativa -/

/-- Decodifica estritamente uma data ISO `YYYY-MM-DD` com validação de calendário gregoriano. -/
def decodificarIsoData (s : String) : Option Dia :=
  match BrLaw.Texto.stringToChars s with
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
  let cs := BrLaw.Texto.stringToChars s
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
  let n := (BrLaw.Texto.stringToChars s).length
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
  | dec
  | res
  | dl
deriving Repr, DecidableEq

def TipoNormaSigla.deString (s : String) : Option TipoNormaSigla :=
  match normalizarAscii s with
  | "lo" | "lei" | "lei ordinaria" | "lei municipal" => some .lo
  | "lc" | "lei complementar" => some .lc
  | "lom" | "lei organica" => some .lom
  | "elo" | "emenda a lei organica" => some .elo
  | "dec" | "decreto" => some .dec
  | "res" | "resolucao" => some .res
  | "dl" | "decreto legislativo" => some .dl
  | _ => none

def TipoNormaSigla.paraSigla : TipoNormaSigla → String
  | .lo => "LO"
  | .lc => "LC"
  | .lom => "LOM"
  | .elo => "ELO"
  | .dec => "DEC"
  | .res => "RES"
  | .dl => "DL"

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
  go (BrLaw.Texto.stringToChars s) .idle []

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
    match BrLaw.Texto.stringToChars w with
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

private def fimClausulaOperativa : List Tok → Bool
  | [.sym '.'] => true
  | _ => false

/-- Decodifica estritamente uma cláusula operativa de revogação (norma integral ou artigo).
    Exige ponto final explícito (`.`) para garantir que a cláusula não foi truncada nem
    seguida por ressalva após `;`, e falha fechado diante de prefixos ou qualificadores. -/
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
        | some (chave, dataEsc, tail) =>
          if fimClausulaOperativa tail then
            some { alvo := chave, artigo := art, dataEscrita := dataEsc, origem := .clausulaOperativa }
          else none
        | none => none
      | none => none
    | none =>
      -- Revogação integral de norma
      let restNorm := pularArtigoDefinido (pularModificadorIntegral rest1)
      match consumirRefLei restNorm with
      | some (chave, dataEsc, tail) =>
        if fimClausulaOperativa tail then
          some { alvo := chave, artigo := 0, dataEscrita := dataEsc, origem := .clausulaOperativa }
        else none
      | none => none
  | none =>
    match consumirDisposicoesContrarioEspecialmente ts0 with
    | some rest1 =>
      let restNorm := pularArtigoDefinido (pularModificadorIntegral rest1)
      match consumirRefLei restNorm with
      | some (chave, dataEsc, tail) =>
        if fimClausulaOperativa tail then
          some { alvo := chave, artigo := 0, dataEscrita := dataEsc, origem := .clausulaOperativa }
        else none
      | none => none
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

/-- Decodifica estritamente um cabeçalho isolado de artigo (`Art. 1º`, `Art. 14-A.`, `Artigo 10.`). -/
def decodificarCabecalhoArtigoEstrito (s : String) : Option Desig :=
  match consumirArtigo (tokenizarTexto s) with
  | some (desig, []) => some desig
  | some (desig, [.sym '.']) => some desig
  | some (desig, [.sym ',']) => some desig
  | some (desig, [.sym '-']) => some desig
  | some (desig, [.sym '–']) => some desig
  | some (desig, [.sym '—']) => some desig
  | _ => none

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
  let cs := BrLaw.Texto.stringToChars s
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
    let cs := BrLaw.Texto.stringToChars ev.trechoExato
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
          decodificarCabecalhoArtigoEstrito evArtigoAlvo.trechoExato,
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

/-! ## Remissão ambígua a dispositivo duplicado -/

/-- Modo da remissão decodificada em `decodificarCitacaoDispositivo`. -/
inductive ModoCitacaoDispositivo where
  | internaExplicita
  | nomeada (alvo : ChaveNorma) (dataEscrita : Option Dia)
deriving Repr, DecidableEq

/-- Citação completa de um dispositivo (artigo, parágrafo/caput, inciso e alínea). -/
structure CitacaoDispositivo where
  modo : ModoCitacaoDispositivo
  caminho : BrLaw.Regras.CaminhoDispositivo
deriving Repr, DecidableEq

/-- Contexto de identidade da remissão a dispositivo duplicado. -/
inductive ContextoRemissaoDuplicado where
  | internaExplicita
  | internaNomeada (catOrigem catAlvo : EvidenciaCatalogo)
  | externa (catOrigem catAlvo : EvidenciaCatalogo)
deriving Repr

private def ehAspaAlinea (c : Char) : Bool :=
  c == '"' || c == '\'' || c == '“' || c == '”' || c == '‘' || c == '’'

private def pularAspaAlinea : List Tok → List Tok
  | .sym c :: rest => if ehAspaAlinea c then rest else .sym c :: rest
  | ts => ts

private def pularFechaParen : List Tok → List Tok
  | .sym ')' :: rest => rest
  | ts => ts

private def consumirAlinea : List Tok → Option (Desig × List Tok)
  | .word "alinea" :: rest =>
    let rest1 := pularAspaAlinea rest
    match rest1 with
    | .word w :: rest2 =>
      match BrLaw.Texto.stringToChars w with
      | [c] =>
        if 'a' ≤ c && c ≤ 'z' then
          let (suf, rest3) := consumirSufixoLetra rest2
          let rest4 := pularFechaParen (pularAspaAlinea rest3)
          some ((c.toNat - 'a'.toNat + 1) * 100 + suf, rest4)
        else none
      | _ => none
    | _ => none
  | _ => none

private def maiusculaAscii (c : Char) : Char :=
  if 'a' ≤ c && c ≤ 'z' then Char.ofNat (c.toNat - 32) else c

private def consumirInciso : List Tok → Option (Desig × List Tok)
  | .word "inciso" :: .word rom :: rest =>
    let romUpper := String.ofList ((BrLaw.Texto.stringToChars rom).map maiusculaAscii)
    match decodificarRomanoCanonico romUpper with
    | none => none
    | some val =>
      let (suf, rest1) := consumirSufixoLetra rest
      some (val * 100 + suf, rest1)
  | _ => none

private def consumirCaput : List Tok → Option (List Tok)
  | .word "caput" :: rest => some rest
  | _ => none

private def pularQualificadorLeiPropria : List Tok → List Tok
  | .word w :: rest =>
    if w == "complementar" || w == "municipal" || w == "ordinaria" then rest
    else .word w :: rest
  | ts => ts

private def consumirRefPropria : List Tok → Option (List Tok)
  | .word "desta" :: .word "lei" :: rest => some (pularQualificadorLeiPropria rest)
  | .word "da" :: .word "presente" :: .word "lei" :: rest => some (pularQualificadorLeiPropria rest)
  | _ => none

private def consumirAlvoLei (ts : List Tok) : Option (ModoCitacaoDispositivo × List Tok) :=
  match consumirRefPropria ts with
  | some rest => some (.internaExplicita, rest)
  | none =>
    match consumirPreposicaoDoDa ts with
    | none => none
    | some rest1 =>
      match consumirRefLei rest1 with
      | some (chave, dataEsc, rest2) => some (.nomeada chave dataEsc, rest2)
      | none => none

/-- Decodifica estritamente uma citação singular completa a dispositivo (até 4 níveis) com
    alvo próprio explícito (`desta`/`da presente` Lei) ou lei nomeada. -/
def decodificarCitacaoDispositivo (s : String) : Option CitacaoDispositivo :=
  let ts0 := tokenizarTexto s
  let stepAlinea : Option (Desig × List Tok) :=
    match consumirAlinea ts0 with
    | some (a, rest) =>
      match consumirPreposicaoDoDa (pularVirgula rest) with
      | some rest2 => some (a, rest2)
      | none => none
    | none => some (0, ts0)
  match stepAlinea with
  | none => none
  | some (ali, ts1) =>
    let stepInciso : Option (Desig × List Tok) :=
      match consumirInciso ts1 with
      | some (i, rest) =>
        match consumirPreposicaoDoDa (pularVirgula rest) with
        | some rest2 => some (i, rest2)
        | none => none
      | none =>
        if ali != 0 then none else some (0, ts1)
    match stepInciso with
    | none => none
    | some (inc, ts2) =>
      let stepCaputOuPar : Option (Bool × Desig × List Tok) :=
        match consumirCaput ts2 with
        | some rest =>
          match consumirPreposicaoDoDa (pularVirgula rest) with
          | some rest2 => some (true, 0, rest2)
          | none => none
        | none =>
          match consumirParagrafo ts2 with
          | some (p, rest) =>
            match consumirPreposicaoDoDa (pularVirgula rest) with
            | some rest2 => some (false, p, rest2)
            | none => none
          | none => some (false, 0, ts2)
      match stepCaputOuPar with
      | none => none
      | some (hasCaput, parAntes, ts3) =>
        match consumirArtigo ts3 with
        | none => none
        | some (art, restArt) =>
          let restArt1 := pularVirgula restArt
          let (parFinal, restPar) :=
            if ali == 0 && inc == 0 && !hasCaput && parAntes == 0 then
              match consumirParagrafo restArt1 with
              | some (p2, r2) => (p2, pularVirgula r2)
              | none => (0, restArt1)
            else
              (parAntes, restArt1)
          match consumirAlvoLei restPar with
          | some (modo, []) =>
            let caminho : BrLaw.Regras.CaminhoDispositivo :=
              { artigo := art, paragrafo := parFinal, inciso := inc, alinea := ali }
            if caminho.valido then some { modo := modo, caminho := caminho } else none
          | _ => none

/-- Verifica a citação, o contexto de identidade (interna explícita, interna nomeada ou externa)
    e o vínculo com os registros de catálogo quando aplicável. -/
def verificarCitacaoRemissaoDuplicado
    (evCit evAlvo : FonteTrecho)
    (ctx : ContextoRemissaoDuplicado)
    (caminho : BrLaw.Regras.CaminhoDispositivo) : Bool :=
  if !caminho.valido then false
  else
    match decodificarCitacaoDispositivo evCit.trechoExato with
    | none => false
    | some cit =>
      if cit.caminho != caminho then false
      else
        match ctx, cit.modo with
        | .internaExplicita, .internaExplicita =>
          evCit.tipoFonte == .textoExtraido &&
          evAlvo.tipoFonte == .textoExtraido &&
          !evCit.sha256.isEmpty &&
          evCit.sourceId == evAlvo.sourceId &&
          evCit.urn == evAlvo.urn &&
          evCit.snapshot == evAlvo.snapshot &&
          evCit.sha256 == evAlvo.sha256
        | .internaNomeada catOrig catAlvo, .nomeada chave dataEsc =>
          match decodificarRegistroCatalogo catOrig, decodificarRegistroCatalogo catAlvo with
          | some orig, some alvo =>
            orig.urn == alvo.urn &&
            orig.sourceId == alvo.sourceId &&
            trechoPertenceAoRegistro evCit orig &&
            trechoPertenceAoRegistro evAlvo alvo &&
            evCit.snapshot == evAlvo.snapshot &&
            evCit.sha256 == evAlvo.sha256 &&
            chave == alvo.chave &&
            dataEscritaConfereComCatalogo dataEsc alvo
          | _, _ => false
        | .externa catOrig catAlvo, .nomeada chave dataEsc =>
          match decodificarRegistroCatalogo catOrig, decodificarRegistroCatalogo catAlvo with
          | some orig, some alvo =>
            orig.urn != alvo.urn &&
            orig.sourceId != alvo.sourceId &&
            trechoPertenceAoRegistro evCit orig &&
            trechoPertenceAoRegistro evAlvo alvo &&
            chave == alvo.chave &&
            dataEscritaConfereComCatalogo dataEsc alvo
          | _, _ => false
        | _, _ => false

/-- Verifica sobre as linhas escaneadas do recorte contíguo `evAlvo` que `pos1 < pos2` apontam
    para duas ocorrências ativas distintas do dispositivo folha em `caminho` dentro de uma única
    ocorrência ativa de cada ancestral, sem saídas de escopo, ancestrais duplicados ou marcadores
    inválidos/revogados. Suporta `parágrafo único` repetido e incisos no `caput`. -/
def verificarAlvoDuplicadoLinhas
    (linhas : List LinhaEscaneada)
    (caminho : BrLaw.Regras.CaminhoDispositivo)
    (pos1 pos2 : Nat) : Bool :=
  if !BrLaw.Regras.remissaoDispositivoDuplicadoValida caminho
      { caminho := caminho, pos1 := pos1, pos2 := pos2 } then false
  else
    let parOk (curPar : Option Desig) (curParRev : Bool) : Bool :=
      if caminho.paragrafo == 0 then curPar == none
      else curPar == some caminho.paragrafo && !curParRev
    let ehArtigo := caminho.paragrafo == 0 && caminho.inciso == 0 && caminho.alinea == 0
    let ehParagrafo := caminho.paragrafo != 0 && caminho.inciso == 0 && caminho.alinea == 0
    let ehInciso := caminho.inciso != 0 && caminho.alinea == 0
    let rec go
        (idx : Nat)
        (rest : List LinhaEscaneada)
        (curPar : Option Desig) (curParRev : Bool) (parSeen : Nat)
        (curInc : Option Desig) (curIncRev : Bool) (incSeen : Nat)
        (m1 m2 : Bool) : Bool :=
      match rest with
      | [] => m1 && m2
      | .fimNorma :: _ => false
      | .invalida :: _ => false
      | ln :: tail =>
        if idx == 0 then
          match ln with
          | .cabecalho .artigo d rev =>
            if d != caminho.artigo || rev then false
            else if ehArtigo then
              if pos1 != 0 then false
              else go 1 tail none false 0 none false 0 true false
            else
              if pos1 == 0 then false
              else go 1 tail none false 0 none false 0 false false
          | _ => false
        else if ehArtigo then
          match ln with
          | .cabecalho .artigo d rev =>
            if idx == pos2 then
              if d == caminho.artigo && !rev then
                go (idx + 1) tail curPar curParRev parSeen curInc curIncRev incSeen m1 true
              else false
            else
              go (idx + 1) tail curPar curParRev parSeen curInc curIncRev incSeen m1 m2
          | _ =>
            if idx == pos2 then false
            else go (idx + 1) tail curPar curParRev parSeen curInc curIncRev incSeen m1 m2
        else if ehParagrafo then
          match ln with
          | .cabecalho .artigo _ _ => false
          | .cabecalho .paragrafo d rev =>
            if idx == pos1 then
              if d == caminho.paragrafo && !rev then
                go (idx + 1) tail curPar curParRev parSeen curInc curIncRev incSeen true m2
              else false
            else if idx == pos2 then
              if d == caminho.paragrafo && !rev then
                go (idx + 1) tail curPar curParRev parSeen curInc curIncRev incSeen m1 true
              else false
            else
              go (idx + 1) tail curPar curParRev parSeen curInc curIncRev incSeen m1 m2
          | _ =>
            if idx == pos1 || idx == pos2 then false
            else go (idx + 1) tail curPar curParRev parSeen curInc curIncRev incSeen m1 m2
        else if ehInciso then
          match ln with
          | .cabecalho .artigo _ _ => false
          | .cabecalho .paragrafo d rev =>
            if idx == pos1 || idx == pos2 then false
            else if caminho.paragrafo == 0 then false
            else if m1 then false
            else
              let parSeen' := if d == caminho.paragrafo then parSeen + 1 else parSeen
              if parSeen' > 1 then false
              else go (idx + 1) tail (some d) rev parSeen' none false 0 m1 m2
          | .cabecalho .inciso d rev =>
            if idx == pos1 then
              if d == caminho.inciso && !rev && parOk curPar curParRev then
                go (idx + 1) tail curPar curParRev parSeen curInc curIncRev incSeen true m2
              else false
            else if idx == pos2 then
              if d == caminho.inciso && !rev && parOk curPar curParRev then
                go (idx + 1) tail curPar curParRev parSeen curInc curIncRev incSeen m1 true
              else false
            else
              go (idx + 1) tail curPar curParRev parSeen curInc curIncRev incSeen m1 m2
          | _ =>
            if idx == pos1 || idx == pos2 then false
            else go (idx + 1) tail curPar curParRev parSeen curInc curIncRev incSeen m1 m2
        else
          -- Alínea (caminho.alinea != 0 && caminho.inciso != 0)
          match ln with
          | .cabecalho .artigo _ _ => false
          | .cabecalho .paragrafo d rev =>
            if idx == pos1 || idx == pos2 then false
            else if caminho.paragrafo == 0 then false
            else if m1 then false
            else
              let parSeen' := if d == caminho.paragrafo then parSeen + 1 else parSeen
              if parSeen' > 1 then false
              else go (idx + 1) tail (some d) rev parSeen' none false 0 m1 m2
          | .cabecalho .inciso d rev =>
            if idx == pos1 || idx == pos2 then false
            else if m1 then false
            else
              let incSeen' :=
                if parOk curPar curParRev && d == caminho.inciso then incSeen + 1 else incSeen
              if incSeen' > 1 then false
              else go (idx + 1) tail curPar curParRev parSeen (some d) rev incSeen' m1 m2
          | .cabecalho .alinea d rev =>
            if idx == pos1 then
              if d == caminho.alinea && !rev && parOk curPar curParRev &&
                 curInc == some caminho.inciso && !curIncRev then
                go (idx + 1) tail curPar curParRev parSeen curInc curIncRev incSeen true m2
              else false
            else if idx == pos2 then
              if d == caminho.alinea && !rev && parOk curPar curParRev &&
                 curInc == some caminho.inciso && !curIncRev then
                go (idx + 1) tail curPar curParRev parSeen curInc curIncRev incSeen m1 true
              else false
            else
              go (idx + 1) tail curPar curParRev parSeen curInc curIncRev incSeen m1 m2
          | _ =>
            if idx == pos1 || idx == pos2 then false
            else go (idx + 1) tail curPar curParRev parSeen curInc curIncRev incSeen m1 m2
    go 0 linhas none false 0 none false 0 false false

def checkRemissaoDispositivoDuplicado
    (evCit evAlvo : FonteTrecho)
    (ctx : ContextoRemissaoDuplicado)
    (caminho : BrLaw.Regras.CaminhoDispositivo)
    (pos1 pos2 : Nat) : Bool :=
  if !verificarCitacaoRemissaoDuplicado evCit evAlvo ctx caminho then false
  else
    match escanearRecorte evAlvo with
    | none => false
    | some linhas => verificarAlvoDuplicadoLinhas linhas caminho pos1 pos2

def RemissaoDispositivoDuplicadoConfere
    (evCit evAlvo : FonteTrecho)
    (ctx : ContextoRemissaoDuplicado)
    (caminho : BrLaw.Regras.CaminhoDispositivo)
    (pos1 pos2 : Nat) : Prop :=
  checkRemissaoDispositivoDuplicado evCit evAlvo ctx caminho pos1 pos2 = true

instance (evCit evAlvo : FonteTrecho) (ctx : ContextoRemissaoDuplicado)
    (caminho : BrLaw.Regras.CaminhoDispositivo) (pos1 pos2 : Nat) :
    Decidable (RemissaoDispositivoDuplicadoConfere evCit evAlvo ctx caminho pos1 pos2) :=
  inferInstanceAs (Decidable (_ = true))

theorem remissaoDispositivoDuplicadoConfere_of_partes
    {evCit evAlvo : FonteTrecho} {partes : List String}
    {stFinal : CursorScan}
    {emitidas : List (LinhaEscaneada × Bool)}
    {ultima : LinhaEscaneada × Bool}
    {ctx : ContextoRemissaoDuplicado}
    {caminho : BrLaw.Regras.CaminhoDispositivo}
    {pos1 pos2 : Nat}
    (hPartes : evAlvo.partesTexto = some partes)
    (hScan : escanearPartes cursorScanInicial partes = some (stFinal, emitidas))
    (hFim : finalizarScan stFinal = some ultima)
    (hCit : verificarCitacaoRemissaoDuplicado evCit evAlvo ctx caminho = true)
    (hAlvo : verificarAlvoDuplicadoLinhas (propagarRevogacaoClausula (emitidas ++ [ultima])) caminho pos1 pos2 = true) :
    RemissaoDispositivoDuplicadoConfere evCit evAlvo ctx caminho pos1 pos2 := by
  simp [RemissaoDispositivoDuplicadoConfere, checkRemissaoDispositivoDuplicado,
        escanearRecorte, hPartes, hScan, hFim, hCit, hAlvo]

example : decodificarCitacaoDispositivo "art. 1º desta Lei" =
    some { modo := .internaExplicita, caminho := { artigo := 100, paragrafo := 0, inciso := 0, alinea := 0 } } := by decide
example : decodificarCitacaoDispositivo "parágrafo único do art. 2º da Lei nº 100/2020" =
    some { modo := .nomeada { tipo := .lo, numero := 100, ano := 2020 } none,
           caminho := { artigo := 200, paragrafo := 1, inciso := 0, alinea := 0 } } := by decide
example : decodificarCitacaoDispositivo "inciso II-A do caput do art. 3º da presente Lei" =
    some { modo := .internaExplicita, caminho := { artigo := 300, paragrafo := 0, inciso := 201, alinea := 0 } } := by decide
example : decodificarCitacaoDispositivo "alínea \"a\" do inciso II do § 1º do art. 4º desta Lei" =
    some { modo := .internaExplicita, caminho := { artigo := 400, paragrafo := 100, inciso := 200, alinea := 100 } } := by decide
example : decodificarCitacaoDispositivo "alínea a do art. 4º desta Lei" = none := by decide
example : decodificarCitacaoDispositivo "inciso IIV do art. 4º desta Lei" = none := by decide
example : decodificarCitacaoDispositivo "art. 2º da mesma Lei" = none := by decide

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
  let t := pularEspacos ln
  let afterLeadingQuote :=
    match t with
    | '"' :: rest => rest
    | _ => t
  t.any (fun c => c == '”' || c == '»') || afterLeadingQuote.any (fun c => c == '"')

private def linhaIntermediariaEncerraComando (ln : List Char) : Bool :=
  let t := (pularEspacos (pularEspacos ln).reverse).reverse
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
  let r := pularEspacos cs
  match r with
  | ',' :: t =>
    match pularEspacos t with
    | d :: _ => ehDigito d
    | [] => false
  | _ =>
    let w := palavraInicialSemAcento r
    if w == ['e'] || w == ['a'] || w == ['a', 't', 'e'] then
      let afterW := r.drop w.length
      match afterW with
      | c :: t =>
        if ehEspaco c then
          match pularEspacos t with
          | d :: _ => ehDigito d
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

example : decodificarDataExtenso "31 de abril de 2024" = some (31, 4, 2024) := by decide
example : decodificarDataExtenso "31 de Março de 2024" = some (31, 3, 2024) := by decide
example : decodificarDataExtenso "31º de abril de 2024" = some (31, 4, 2024) := by decide
example : decodificarDataExtenso "31/04/2024" = none := by decide
example : decodificarCabecalhoArtigo "Art. 1º Dispõe sobre o tema." = some 100 := by decide
example : decodificarCabecalhoArtigo "Art.\u00a01º Um." = some 100 := by decide
example : decodificarCabecalhoArtigo "Art. 14-A. Texto incluído." = some 1401 := by decide
example : decodificarCabecalhoArtigo "Art. 12-l. Malformado." = none := by decide
example : decodificarCabecalhoArtigo "Art. 1º--A texto." = none := by decide
example : decodificarCabecalhoArtigo "Art. 2º, Par. 1º, Alínea I da Lei 4.320/64" = none := by decide
example : decodificarCabecalhoParagrafo "§ 1º Primeiro." = some 100 := by decide
example : decodificarCabecalhoParagrafo "§ 1º--A texto." = none := by decide
example : decodificarCabecalhoParagrafo "Parágrafo único. Único." = some 1 := by decide
example : decodificarCabecalhoParagrafo "Parágrafo único do art. 2º." = none := by decide
example : decodificarRomanoCanonico "XIV" = some 14 := by decide
example : decodificarRomanoCanonico "CCLXXXVIII" = some 288 := by decide
example : decodificarRomanoCanonico "MMMDCCCLXXXVIII" = some 3888 := by decide
example : decodificarRomanoCanonico "IIV" = none := by decide
example : decodificarCabecalhoInciso "IV - quarto;" = some 400 := by decide
example : decodificarCabecalhoInciso "V- ações;" = some 500 := by decide
example : decodificarCabecalhoInciso "VII-" = some 700 := by decide
example : decodificarCabecalhoInciso "XI- 25 cargos;" = some 1100 := by decide
example : decodificarCabecalhoInciso "V– ações;" = some 500 := by decide
example : decodificarCabecalhoInciso "II-A - acrescido;" = some 201 := by decide
example : decodificarCabecalhoInciso "II-A- acrescido;" = some 201 := by decide
example : decodificarCabecalhoInciso "V-a malformado;" = none := by decide
example : decodificarCabecalhoInciso "V-1 malformado;" = none := by decide
example : decodificarCabecalhoInciso "V-Ab malformado;" = none := by decide
example : decodificarCabecalhoInciso "V-- malformado;" = none := by decide
example : decodificarCabecalhoInciso "IIV- inválido;" = none := by decide
example : decodificarCabecalhoInciso "IIV - inválido;" = none := by decide
example : decodificarCabecalhoInciso "D) ambíguo;" = none := by decide
example : decodificarCabecalhoAlinea "a) primeira;" = some 100 := by decide
example : decodificarCabecalhoAlinea "b-A) segunda;" = some 201 := by decide
example : decodificarCabecalhoAlinea "b- texto;" = none := by decide
example : decodificarCabecalhoAlinea "b-a) malformado;" = none := by decide
example : ¬ SaltoExtraidoConfere
    { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "", sourceId := 1,
      snapshot := "", sha256 := "", inicio := 0, fim := 33, linhaInicio := 1, linhaFim := 4,
      trechoExato := "I - item:\na) Um;\nb)Dois;\nc) Três." }
    .alinea 100 300 := by decide
example : decodificarCabecalhoArtigoLC95 "Art. 10º Dez." = some (10, true, true) := by decide
example : decodificarCabecalhoArtigoLC95 "Art. 1 ° Um." = some (1, true, true) := by decide
example : decodificarCabecalhoArtigoLC95 "Artigo\n7º Quebra." = some (7, false, true) := by decide
example : decodificarCabecalhoArtigoLC95 "Artigo 41- Os recursos" = some (41, false, false) := by decide
example : decodificarClausulaDelegacao
    "Art. 3º A fixação do valor e do procedimento para fiscalização e aplicação da multa serão definidos pelo Poder Executivo Municipal através de Decreto." =
    some { materia := .fixacaoMultaSemFaixa, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := false } := by decide +kernel
example : decodificarClausulaDelegacao
    "§ 4° O Poder Executivo fica autorizado a estabelecer, por Decreto, redução sobre o ISSQN Fixo limitada a 20% (vinte por cento) do tributo." =
    some { materia := .reducaoTributaria, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := false } := by decide +kernel
example : decodificarClausulaDelegacao
    "Art. 20 A atualização do Anexo 11 e Anexo 111 - Tabela de Valores por m2 se fará através de Decreto do Executivo Municipal." =
    some { materia := .atualizacaoTabelaIptuSemIndice, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := false } := by decide +kernel
example : decodificarClausulaDelegacao
    "Art. 2º A atualização monetária da Tabela de Valores por m² se fará por Decreto, limitada ao INPC." =
    some { materia := .atualizacaoTabelaIptuSemIndice, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := true } := by decide +kernel
example : decodificarClausulaDelegacao
    "Art. 5º O valor da multa será fixado por Decreto, observados o mínimo de 10 UFM e o máximo de 100 UFM." =
    some { materia := .fixacaoMultaSemFaixa, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := true } := by decide +kernel
example : decodificarClausulaDelegacao
    "Art. 1º O valor da multa será fixado por Decreto entre 0,5% e 2,5% do valor da operação." =
    some { materia := .fixacaoMultaSemFaixa, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := true } := by decide +kernel
example : decodificarClausulaDelegacao
    "Art. 4º Fica o Poder Executivo autorizado a regulamentar esta Lei por Decreto no prazo de 90 dias." = none := by decide +kernel
example : decodificarClausulaDelegacao
    "Art. 1º É vedado ao Poder Executivo fixar por Decreto o valor da multa." = none := by decide +kernel
example : decodificarClausulaDelegacao
    "Art. 1º O Poder Executivo não poderá fixar por Decreto o valor da multa." = none := by decide +kernel
example : DelegacaoDecretoReservaLegalConfere
    { papel := "clausula_delegacao_decreto", tipoFonte := .textoExtraido, urn := "", sourceId := 10992,
      snapshot := "txt/10992.txt", sha256 := "", inicio := 0, fim := 150, linhaInicio := 1, linhaFim := 2,
      trechoExato := "Art. 3º A fixação do valor e do procedimento para fiscalização e aplicação da multa serão definidos pelo Poder Executivo Municipal através de Decreto." }
    { materia := .fixacaoMultaSemFaixa, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := false } := by decide +kernel
example : ¬ DelegacaoDecretoReservaLegalConfere
    { papel := "clausula_delegacao_decreto", tipoFonte := .textoExtraido, urn := "", sourceId := 10028,
      snapshot := "txt/10028.txt", sha256 := "", inicio := 0, fim := 99, linhaInicio := 1, linhaFim := 1,
      trechoExato := "Art. 2º A atualização monetária da Tabela de Valores por m² se fará por Decreto, limitada ao INPC." }
    { materia := .atualizacaoTabelaIptuSemIndice, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := true } := by decide +kernel
example : decodificarCabecalhoArtigoLC95 "Art. 9º-A Nove A." = some (9, true, true) := by decide
example : decodificarCabecalhoArtigoLC95 "Art. 1o OCR." = none := by decide
example : decodificarCabecalhoArtigoLC95 "Art 9. Bare." = none := by decide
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

/-- Tokeniza uma string em palavras alfanuméricas ASCII minúsculas sem acentos. -/
def tokensAlfanumAscii (s : String) : List String :=
  let rec go (cs : List Char) (cur : List Char) (acc : List String) : List String :=
    match cs with
    | [] =>
      let acc := if cur.isEmpty then acc else String.ofList cur.reverse :: acc
      acc.reverse
    | c :: rest =>
      let lc := charAsciiMinuscula c
      if ehAlfanumAsciiMinuscula lc then
        go rest (lc :: cur) acc
      else if cur.isEmpty then
        go rest [] acc
      else
        go rest [] (String.ofList cur.reverse :: acc)
  go (BrLaw.Texto.stringToChars s) [] []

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
def ehFechoNormaCompleto (s : String) : Bool :=
  let toks := tokensAlfanumAscii s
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
  ehFechoNormaCompleto evFecho.trechoExato = true ∧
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

example : decodificarDataSancao "\"data\":\"1998-05-28\"" = some 19980528 := by decide
example : decodificarDataSancao "\"data\":\"2024-02-30\"" = none := by decide

/-! ## Anterioridade e irretroatividade tributária (CF/88 art. 150, III, a/b/c e § 1º) -/

private def ehAlnumAscii (c : Char) : Bool :=
  ('a' ≤ c && c ≤ 'z') || ('0' ≤ c && c ≤ '9')

private def tokenizarPalavrasAscii (s : String) : List String :=
  let rec go (cs : List Char) (cur : List Char) (acc : List String) : List String :=
    match cs with
    | [] =>
      let acc := if cur.isEmpty then acc else String.ofList cur.reverse :: acc
      acc.reverse
    | c :: rest =>
      let lc := charAsciiMinuscula c
      if ehAlnumAscii lc then
        go rest (lc :: cur) acc
      else if cur.isEmpty then
        go rest [] acc
      else
        go rest [] (String.ofList cur.reverse :: acc)
  go (BrLaw.Texto.stringToChars s) [] []

private def comecaComTokens : List String → List String → Bool
  | _, [] => true
  | [], _ :: _ => false
  | x :: xs, y :: ys => x == y && comecaComTokens xs ys

private def contemSequenciaTokens : List String → List String → Bool
  | _, [] => true
  | [], _ :: _ => false
  | x :: xs, pat => comecaComTokens (x :: xs) pat || contemSequenciaTokens xs pat

/-- Decodifica `/data_publicacao` ou `/data` do catálogo SAPL em `BrLaw.Regras.Data`. -/
def decodificarDataPublicacaoOuSancao (ev : FonteTrecho) : Option BrLaw.Regras.Data :=
  if ev.tipoFonte != .catalogoSapl then none
  else if ev.ponteiroJson == "/data_publicacao" then
    match BrLaw.Texto.decodificarCampoDataCatalogo "data_publicacao" ev.trechoExato with
    | some d => BrLaw.Regras.Data.deDia? d
    | none => none
  else if ev.ponteiroJson == "/data" then
    match BrLaw.Texto.decodificarCampoDataCatalogo "data" ev.trechoExato with
    | some d => BrLaw.Regras.Data.deDia? d
    | none => none
  else
    none

/-- `true` se a cláusula de vigência ressalva expressamente a anterioridade/noventena constitucional. -/
def contemRessalvaAnterioridade (s : String) : Bool :=
  let toks := tokenizarPalavrasAscii s
  contemSequenciaTokens toks ["art", "150"] ||
  contemSequenciaTokens toks ["artigo", "150"] ||
  contemSequenciaTokens toks ["noventa", "dias"] ||
  contemSequenciaTokens toks ["90", "dias"] ||
  contemSequenciaTokens toks ["noventa", "90"] ||
  contemSequenciaTokens toks ["90", "noventa"] ||
  toks.contains "anterioridade" ||
  toks.contains "nonagesimal" ||
  toks.contains "noventena"

private def decodificarDiaToken (tok : String) : Option Nat :=
  if tok == "1o" || tok == "1a" then some 1
  else decodificarNatDigitos tok 1 2

private def extrairDataAposGatilho : List String → Option BrLaw.Regras.Data
  | [] => none
  | diaTok :: "de" :: mesTok :: "de" :: anoTok :: rest =>
    match decodificarDiaToken diaTok, decodificarMesPt mesTok, decodificarNatDigitos anoTok 4 4 with
    | some dia, some mes, some ano =>
      let d : BrLaw.Regras.Data := { ano := ano, mes := mes, dia := dia }
      if d.valida then some d else extrairDataAposGatilho rest
    | _, _, _ => extrairDataAposGatilho ("de" :: mesTok :: "de" :: anoTok :: rest)
  | _ :: rest => extrairDataAposGatilho rest

private def extrairDataEfeitosTokens (toks : List String) : Option BrLaw.Regras.Data :=
  let rec procurar : List String → Option BrLaw.Regras.Data
    | [] => none
    | "efeitos" :: rest =>
      match extrairDataAposGatilho rest with
      | some d => some d
      | none => procurar rest
    | "retroagindo" :: rest =>
      match extrairDataAposGatilho rest with
      | some d => some d
      | none => procurar rest
    | "retroativos" :: rest =>
      match extrairDataAposGatilho rest with
      | some d => some d
      | none => procurar rest
    | _ :: rest => procurar rest
  procurar toks

private def extrairDataInicioVigenciaTokens (toks : List String) : Option BrLaw.Regras.Data :=
  let rec procurar : List String → Option BrLaw.Regras.Data
    | [] => none
    | "a" :: "partir" :: "de" :: rest =>
      match extrairDataAposGatilho rest with
      | some d => some d
      | none => procurar rest
    | "a" :: "contar" :: "de" :: rest =>
      match extrairDataAposGatilho rest with
      | some d => some d
      | none => procurar rest
    | "em" :: "vigor" :: "em" :: rest =>
      match extrairDataAposGatilho rest with
      | some d => some d
      | none => procurar rest
    | _ :: rest => procurar rest
  procurar toks

/-- Decodifica a data de produção de efeitos a partir da cláusula de vigência e da data de publicação:
    rejeita cláusulas com ressalva de anterioridade/noventena; dá precedência à data expressa de
    produção de efeitos ou retroatividade sobre a data geral de entrada em vigor; jamais recua para
    vigência geral ou imediata quando há cláusula expressa de efeitos/retroatividade não decodificada. -/
def decodificarVigenciaTributaria (clausula : String) (publicacao : BrLaw.Regras.Data) :
    Option BrLaw.Regras.Data :=
  if !publicacao.valida || contemRessalvaAnterioridade clausula then none
  else
    let toks := tokenizarPalavrasAscii clausula
    let temVigor := contemSequenciaTokens toks ["em", "vigor"] ||
      contemSequenciaTokens toks ["efeitos"]
    if !temVigor then none
    else
      match extrairDataEfeitosTokens toks with
      | some d => some d
      | none =>
        let mencionaEfeitosOuRetro :=
          toks.contains "efeitos" ||
          toks.contains "eteitos" ||
          toks.contains "retroagindo" ||
          toks.contains "retroativos" ||
          toks.contains "retroativo"
        if mencionaEfeitosOuRetro then
          none
        else
          match extrairDataInicioVigenciaTokens toks with
          | some d => some d
          | none =>
            if contemSequenciaTokens toks ["na", "data", "de", "sua", "publicacao"] ||
               contemSequenciaTokens toks ["a", "partir", "de", "sua", "publicacao"] ||
               contemSequenciaTokens toks ["a", "partir", "da", "data", "de", "sua", "publicacao"] ||
               contemSequenciaTokens toks ["na", "data", "da", "sua", "publicacao"] then
              some publicacao
            else
              none

private def tokensOneracaoTributaria : List String :=
  [ "institui", "instituido", "instituida", "instituidos", "instituidas"
  , "cria", "criado", "criada", "criados", "criadas"
  , "majora", "majorado", "majorada", "majorados", "majoradas"
  , "aumenta", "aumentado", "aumentada", "eleva", "elevado", "elevada"
  , "altera", "alterado", "alterada", "alterados", "alteradas"
  , "atualiza", "atualizado", "atualizada"
  , "reajusta", "reajustado", "reajustada"
  , "corrige", "corrigido", "corrigida"
  , "fixa", "fixado", "fixada", "fixados", "fixadas"
  , "estabelece", "estabelecido", "estabelecida", "estabelecidos", "estabelecidas"
  , "aprova", "aprovado", "aprovada", "aprovados", "aprovadas"
  , "acrescenta", "acrescentado", "acrescentada"
  , "inclui", "incluido", "incluida"
  , "incide", "incidira", "incidencia"
  , "cobranca", "cobrado", "cobrada", "cobrados", "cobradas"
  ]

/-- Verifica se o trecho da cláusula tributária contém verbo ou expressão operativa de
    instituição, majoração, alteração, atualização ou cobrança (rejeitando cláusulas meramente
    informativas, como avisos em carnê de IPTU). -/
def clausulaTributariaIndicaOneracao (trecho : String) : Bool :=
  let toks := tokenizarPalavrasAscii trecho
  tokensOneracaoTributaria.any (fun w => toks.contains w) ||
  contemSequenciaTokens toks ["passa", "a", "vigorar"] ||
  contemSequenciaTokens toks ["passam", "a", "vigorar"] ||
  contemSequenciaTokens toks ["passa", "a", "ser"] ||
  contemSequenciaTokens toks ["passam", "a", "ser"] ||
  contemSequenciaTokens toks ["nova", "redacao"] ||
  contemSequenciaTokens toks ["fato", "gerador"] ||
  contemSequenciaTokens toks ["tem", "como", "base", "de", "calculo"]

private def tokensPreservacaoAliquota : List String :=
  [ "mantida", "mantidas", "mantido", "mantidos", "mantem"
  , "inalterada", "inalteradas", "permanece", "permanecem"
  , "conservada", "conservadas", "observada", "observadas"
  , "respeitada", "respeitadas", "conforme", "sem"
  ]

private def prefixosNomeIptuAposAliquota : List (List String) :=
  [ ["do", "imposto", "sobre", "a", "propriedade", "predial", "e", "territorial", "urbana", "iptu"]
  , ["do", "imposto", "sobre", "a", "propriedade", "predial", "e", "territorial", "urbana"]
  , ["do", "imposto", "predial", "e", "territorial", "urbano", "iptu"]
  , ["do", "imposto", "predial", "e", "territorial", "urbano"]
  , ["do", "imposto", "predial", "iptu"]
  , ["do", "imposto", "predial"]
  , ["do", "iptu"]
  ]

private def pularNomeIptuAposAliquota (after : List String) : List String :=
  match prefixosNomeIptuAposAliquota.find? (fun p => p.isPrefixOf after) with
  | some p => after.drop p.length
  | none => after

private def faixaOneracaoAliquota (toks : List String) (i : Nat) : Bool :=
  let pre3 := (toks.drop (i - 3)).take (min 3 i)
  let afterRate := pularNomeIptuAposAliquota (toks.drop (i + 1))
  let post3 := afterRate.take 3
  let preservada :=
    tokensPreservacaoAliquota.any (fun w => pre3.contains w || post3.contains w)
  if preservada then
    false
  else
    let pre4 := (toks.drop (i - 4)).take (min 4 i)
    let oneraLogoAntes := tokensOneracaoTributaria.any (fun w => pre4.contains w)
    let pre10 := (toks.drop (i - 10)).take (min 10 i)
    let coordenadaComE :=
      ((i ≥ 1 && toks[i - 1]? == some "e") ||
       (i ≥ 2 && toks[i - 2]? == some "e" &&
        (toks[i - 1]? == some "a" || toks[i - 1]? == some "as" ||
         toks[i - 1]? == some "sua" || toks[i - 1]? == some "suas"))) &&
      tokensOneracaoTributaria.any (fun w => pre10.contains w) &&
      !tokensPreservacaoAliquota.any (fun w => pre10.contains w)
    let post7 := afterRate.take 7
    let oneraLogoDepois :=
      tokensOneracaoTributaria.any (fun w => post7.contains w) ||
      contemSequenciaTokens post7 ["passa", "a", "vigorar"] ||
      contemSequenciaTokens post7 ["passam", "a", "vigorar"] ||
      contemSequenciaTokens post7 ["passa", "a", "ser"] ||
      contemSequenciaTokens post7 ["passam", "a", "ser"] ||
      contemSequenciaTokens post7 ["nova", "redacao"]
    oneraLogoAntes || coordenadaComE || oneraLogoDepois

/-- Verifica se a cláusula vincula a oneração (instituição/majoração/alteração) à própria
    alíquota, rejeitando cláusulas que apenas mencionam alíquotas mantidas ou inalteradas. -/
def clausulaIndicaOneracaoAliquota (toks : List String) : Bool :=
  (List.range toks.length).any fun i =>
    (toks[i]? == some "aliquota" || toks[i]? == some "aliquotas") &&
    faixaOneracaoAliquota toks i

/-- Verifica se o trecho da cláusula tributária corresponde à espécie tributária declarada. -/
def clausulaTributariaConfereEspecie (trecho : String) (especie : BrLaw.Regras.EspecieTributo) : Bool :=
  let toks := tokenizarPalavrasAscii trecho
  match especie with
  | .iptuBaseCalculo =>
    contemSequenciaTokens toks ["planta", "generica", "de", "valores"] ||
    contemSequenciaTokens toks ["planta", "genenca", "de", "valores"] ||
    contemSequenciaTokens toks ["planta", "de", "valores"] ||
    contemSequenciaTokens toks ["valor", "venal"] ||
    ((toks.contains "iptu" || contemSequenciaTokens toks ["imposto", "predial"]) &&
     contemSequenciaTokens toks ["base", "de", "calculo"])
  | .iptuAliquota =>
    (toks.contains "iptu" || contemSequenciaTokens toks ["imposto", "predial"]) &&
    clausulaIndicaOneracaoAliquota toks
  | .issqn =>
    toks.contains "issqn" ||
    toks.contains "iss" ||
    contemSequenciaTokens toks ["imposto", "sobre", "servicos"] ||
    contemSequenciaTokens toks ["servicos", "de", "qualquer", "natureza"]
  | .itbi =>
    toks.contains "itbi" ||
    contemSequenciaTokens toks ["transmissao", "de", "bens", "imoveis"] ||
    contemSequenciaTokens toks ["inter", "vivos"]
  | .taxa =>
    toks.contains "taxa" || toks.contains "taxas"
  | .contribuicao =>
    toks.contains "cosip" ||
    toks.contains "cip" ||
    contemSequenciaTokens toks ["iluminacao", "publica"] ||
    contemSequenciaTokens toks ["contribuicao", "de", "melhoria"]

/-- Evidência verificada pelo kernel para `anterioridade_e_irretroatividade_tributaria`:
    comprova no kernel que a cláusula tributária corresponde à espécie declarada, a data de
    publicação (ou sanção, quando ausente a publicação) do catálogo SAPL da mesma norma é
    posterior à CF/88, a cláusula de vigência sem ressalva de anterioridade produz efeitos
    em `norma.efeitos`, e `norma` viola o art. 150, III, `a`, `b` ou `c` da CF/88. -/
def AnterioridadeTributariaConfere
    (evTributo evVigencia evPublicacao : FonteTrecho)
    (norma : BrLaw.Regras.NormaTributaria) : Prop :=
  evTributo.papel = "clausula_tributaria" ∧
  evTributo.tipoFonte = .textoExtraido ∧
  evTributo.ponteiroJson = "" ∧
  evVigencia.papel = "clausula_vigencia" ∧
  evVigencia.tipoFonte = .textoExtraido ∧
  evVigencia.ponteiroJson = "" ∧
  evPublicacao.papel = "data_publicacao" ∧
  evPublicacao.tipoFonte = .catalogoSapl ∧
  (evPublicacao.ponteiroJson = "/data_publicacao" ∨ evPublicacao.ponteiroJson = "/data") ∧
  mesmaFonteTextoCatalogo evTributo evPublicacao = true ∧
  mesmaFonteTextoCatalogo evVigencia evPublicacao = true ∧
  decodificarDataPublicacaoOuSancao evPublicacao = some norma.publicacao ∧
  BrLaw.Regras.inicioConstituicao1988 ≤ norma.publicacao ∧
  decodificarVigenciaTributaria evVigencia.trechoExato norma.publicacao = some norma.efeitos ∧
  clausulaTributariaConfereEspecie evTributo.trechoExato norma.especie = true ∧
  clausulaTributariaIndicaOneracao evTributo.trechoExato = true ∧
  BrLaw.Regras.violaAnterioridadeOuIrretroatividade norma

instance
    (evTributo evVigencia evPublicacao : FonteTrecho)
    (norma : BrLaw.Regras.NormaTributaria) :
    Decidable (AnterioridadeTributariaConfere evTributo evVigencia evPublicacao norma) := by
  unfold AnterioridadeTributariaConfere
  infer_instance

end BrLaw.Evidencia
