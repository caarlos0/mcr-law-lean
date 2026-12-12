/-!
# BrLaw.Texto: verificações formais de texto legislativo

Regras verificáveis pelo kernel do Lean:
* toda data citada deve existir no calendário (ex.: não existe "31 de abril" nem "29 de fevereiro de 2023");
* duas palavras iguais seguidas ("de de") indicam erro material;
* um par de palavras repetido em sequência ("do disposto do disposto") indica erro material;
* um prazo ("até 15 de maio de 2020") já vencido na data de publicação não pode ser cumprido.
-/
namespace BrLaw.Texto

def bissexto (ano : Nat) : Bool :=
  (ano % 4 == 0 && ano % 100 != 0) || ano % 400 == 0

def diasDoMes (mes ano : Nat) : Nat :=
  match mes with
  | 2 => if bissexto ano then 29 else 28
  | 4 | 6 | 9 | 11 => 30
  | _ => 31

/-- `true` se `dia/mes/ano` existe no calendário gregoriano. -/
def dataValida (dia mes ano : Nat) : Bool :=
  1 ≤ mes && mes ≤ 12 && 1 ≤ dia && dia ≤ diasDoMes mes ano

/-- Limite de comprimento por palavra no decodificador estrito de palavras repetidas. -/
def maxComprimentoPalavra : Nat := 64

/-- Letras latinas suportadas (`A-Za-z`, `À-Ö`, `Ø-ö`, `ø-ÿ`), excluindo `×` (`0xD7`) e `÷` (`0xF7`). -/
def ehLetraLatina (c : Char) : Bool :=
  let n := c.toNat
  (0x41 ≤ n && n ≤ 0x5A) ||
  (0x61 ≤ n && n ≤ 0x7A) ||
  (0xC0 ≤ n && n ≤ 0xD6) ||
  (0xD8 ≤ n && n ≤ 0xF6) ||
  (0xF8 ≤ n && n ≤ 0xFF)

/-- Conversão determinística para minúscula no intervalo latino (`A-Z`, `À-Ö`, `Ø-Þ`). -/
def minusculaLatina (c : Char) : Char :=
  let n := c.toNat
  if (0x41 ≤ n && n ≤ 0x5A) || (0xC0 ≤ n && n ≤ 0xD6) || (0xD8 ≤ n && n ≤ 0xDE) then
    Char.ofNat (n + 32)
  else
    c

private def separarEmUnicoEspaco (cs : List Char) : Option (List Char × List Char) :=
  let rec go (rest : List Char) (acc : List Char) : Option (List Char × List Char) :=
    match rest with
    | [] => none
    | c :: tail =>
      if c == ' ' then
        if tail.contains ' ' then none
        else some (acc.reverse, tail)
      else
        go tail (c :: acc)
  go cs []

/-- Decodifica UTF-8 de `s.toByteArray.data.toList` em `List Char` em tempo linear no kernel,
    evitando a redução quadrática de `String.toList` no Lean 4.36. -/
def stringToChars (s : String) : List Char :=
  let rec go (rest : List UInt8) (acc : List Char) : List Char :=
    match rest with
    | [] => acc.reverse
    | b0 :: tail =>
      let n0 := b0.toNat
      if n0 < 0x80 then
        go tail (Char.ofNat n0 :: acc)
      else if n0 < 0xE0 then
        match tail with
        | b1 :: tail' =>
          let cp := ((n0 &&& 0x1F) <<< 6) ||| (b1.toNat &&& 0x3F)
          go tail' (Char.ofNat cp :: acc)
        | [] => acc.reverse
      else if n0 < 0xF0 then
        match tail with
        | b1 :: b2 :: tail' =>
          let cp := ((n0 &&& 0x0F) <<< 12) ||| ((b1.toNat &&& 0x3F) <<< 6) ||| (b2.toNat &&& 0x3F)
          go tail' (Char.ofNat cp :: acc)
        | _ => acc.reverse
      else
        match tail with
        | b1 :: b2 :: b3 :: tail' =>
          let cp := ((n0 &&& 0x07) <<< 18) ||| ((b1.toNat &&& 0x3F) <<< 12) |||
            ((b2.toNat &&& 0x3F) <<< 6) ||| (b3.toNat &&& 0x3F)
          go tail' (Char.ofNat cp :: acc)
        | _ => acc.reverse
  go s.toByteArray.data.toList []

/-- Decodifica estritamente um par de palavras latinas não vazias separadas por um único espaço ASCII,
    com limite de comprimento e conversão determinística para minúsculas. -/
def decodificarParPalavras (s : String) : Option (String × String) :=
  match separarEmUnicoEspaco (stringToChars s) with
  | none => none
  | some (w1, w2) =>
    if w1.isEmpty || w2.isEmpty then none
    else if w1.length > maxComprimentoPalavra || w2.length > maxComprimentoPalavra then none
    else if w1.all ehLetraLatina && w2.all ehLetraLatina then
      some (String.ofList (w1.map minusculaLatina), String.ofList (w2.map minusculaLatina))
    else
      none

/-- Índices `i` onde a palavra `i` é igual à palavra `i + 1`. -/
def palavrasRepetidas (ws : List String) : List Nat :=
  let rec go : List String → Nat → List Nat
    | a :: b :: t, i => if a == b then i :: go (b :: t) (i + 1) else go (b :: t) (i + 1)
    | _, _ => []
  go ws 0

/-- Índices `i` onde o par `(i, i+1)` repete imediatamente em `(i+2, i+3)`. -/
def paresRepetidos (ws : List String) : List Nat :=
  let rec go : List String → Nat → List Nat
    | a :: b :: c :: d :: t, i =>
      if a == c && b == d then i :: go (b :: c :: d :: t) (i + 1) else go (b :: c :: d :: t) (i + 1)
    | _, _ => []
  go ws 0

/-- Prazo (`aaaammdd`) já anterior à data de publicação (`aaaammdd`). -/
def prazoVencidoNaPublicacao (prazo publicacao : Nat) : Bool :=
  prazo < publicacao

/-!
## Decodificadores lexicais estritos verificáveis pelo kernel (`decide +kernel`)

Estes decodificadores são puros, fechados (consumo integral do trecho) e retornam `Option`.
Entradas malformadas, truncadas, ambíguas ou fora da gramática suportada retornam `none`.
-/

/-- Moeda canônica suportada para pares numeral/extenso. -/
inductive Moeda where
  | brl
  | cr
  | cz
  | ncz
  | ncr
  | crReal
deriving Repr, DecidableEq

/-- Unidade tipada de um par numeral/extenso. -/
inductive UnidadeNumeral where
  | centavos (moeda : Moeda)
  | centesimosPercentuais
deriving Repr, DecidableEq

/-- Unidade tipada de uma faixa de multa. -/
inductive UnidadeMulta where
  | brl
  | ufm
  | vr
deriving Repr, DecidableEq

/-- Modo de casas decimais para `decodificarValorEscalado`. -/
inductive ModoDecimal where
  | opcional2
  | obrigatorio2
  | opcional1ou2
deriving Repr, DecidableEq

def ehEspaco (c : Char) : Bool :=
  c == ' ' || c == '\t' || c == '\n' || c == '\r' || c == Char.ofNat 0xA0

private def ehEspacoHoriz (c : Char) : Bool :=
  c == ' ' || c == '\t'

def ehDigitoAscii (c : Char) : Bool :=
  '0' ≤ c && c ≤ '9'

private def ehLetraAsciiMin (c : Char) : Bool :=
  'a' ≤ c && c ≤ 'z'

def digitoNat (c : Char) : Option Nat :=
  if ehDigitoAscii c then some (c.toNat - '0'.toNat) else none

private def decodificarNatDigitosChars (cs : List Char) (minLen maxLen : Nat) : Option Nat :=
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

def decodificarNatDigitos (s : String) (minLen maxLen : Nat) : Option Nat :=
  decodificarNatDigitosChars (stringToChars s) minLen maxLen

/-- Converte letra ASCII/portuguesa para minúscula sem acento (mantendo demais caracteres). -/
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

/-- Converte letra latina (`minusculaLatina`) para minúscula sem acento, incluindo `å`, `ñ`, `ý`/`ÿ`. -/
def minusculaSemAcento (c : Char) : Char :=
  match minusculaLatina c with
  | 'å' => 'a'
  | 'ñ' => 'n'
  | 'ý' | 'ÿ' => 'y'
  | other => charAsciiMinuscula other

def normalizarAscii (s : String) : String :=
  String.ofList ((stringToChars s).map charAsciiMinuscula)

private def minusculaPtEstrita (c : Char) : Char :=
  match c with
  | 'A' => 'a' | 'B' => 'b' | 'C' => 'c' | 'D' => 'd' | 'E' => 'e'
  | 'F' => 'f' | 'G' => 'g' | 'H' => 'h' | 'I' => 'i' | 'J' => 'j'
  | 'K' => 'k' | 'L' => 'l' | 'M' => 'm' | 'N' => 'n' | 'O' => 'o'
  | 'P' => 'p' | 'Q' => 'q' | 'R' => 'r' | 'S' => 's' | 'T' => 't'
  | 'U' => 'u' | 'V' => 'v' | 'W' => 'w' | 'X' => 'x' | 'Y' => 'y'
  | 'Z' => 'z' | 'Ç' => 'ç'
  | _ => c

private def dobrarLetraPt (c : Char) : Option Char :=
  match c with
  | 'a' | 'A' | 'á' | 'Á' | 'à' | 'À' | 'â' | 'Â' | 'ã' | 'Ã' => some 'a'
  | 'b' | 'B' => some 'b'
  | 'c' | 'C' | 'ç' | 'Ç' => some 'c'
  | 'd' | 'D' => some 'd'
  | 'e' | 'E' | 'é' | 'É' | 'ê' | 'Ê' => some 'e'
  | 'f' | 'F' => some 'f'
  | 'g' | 'G' => some 'g'
  | 'h' | 'H' => some 'h'
  | 'i' | 'I' | 'í' | 'Í' => some 'i'
  | 'j' | 'J' => some 'j'
  | 'k' | 'K' => some 'k'
  | 'l' | 'L' => some 'l'
  | 'm' | 'M' => some 'm'
  | 'n' | 'N' => some 'n'
  | 'o' | 'O' | 'ó' | 'Ó' | 'ô' | 'Ô' | 'õ' | 'Õ' => some 'o'
  | 'p' | 'P' => some 'p'
  | 'q' | 'Q' => some 'q'
  | 'r' | 'R' => some 'r'
  | 's' | 'S' => some 's'
  | 't' | 'T' => some 't'
  | 'u' | 'U' | 'ú' | 'Ú' | 'ü' | 'Ü' => some 'u'
  | 'v' | 'V' => some 'v'
  | 'w' | 'W' => some 'w'
  | 'x' | 'X' => some 'x'
  | 'y' | 'Y' => some 'y'
  | 'z' | 'Z' => some 'z'
  | _ => none

private def normalizarPalavraEstrita (s : String) : String :=
  String.ofList ((stringToChars s).map minusculaPtEstrita)

private def normalizarPalavraPt (s : String) : Option String :=
  let rec go : List Char → List Char → Option String
    | [], acc => if acc.isEmpty then none else some (String.ofList acc.reverse)
    | c :: rest, acc =>
      match dobrarLetraPt c with
      | none => none
      | some folded => go rest (folded :: acc)
  go (stringToChars s) []

private def normalizarTokenTexto (s : String) : String :=
  String.ofList ((stringToChars s).map fun c =>
    match dobrarLetraPt c with
    | some f => f
    | none => c)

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
  go (stringToChars s) [] []

private def apararChars (pred : Char → Bool) (cs : List Char) : List Char :=
  let cs1 := cs.dropWhile pred
  (cs1.reverse.dropWhile pred).reverse

private def apararHoriz (s : String) : String :=
  String.ofList (apararChars ehEspacoHoriz (stringToChars s))

private def dividirPorChar (sep : Char) (cs : List Char) : List (List Char) :=
  let rec go (xs : List Char) (cur : List Char) (acc : List (List Char)) : List (List Char) :=
    match xs with
    | [] => (cur.reverse :: acc).reverse
    | c :: rest =>
      if c == sep then go rest [] (cur.reverse :: acc)
      else go rest (c :: cur) acc
  go cs [] []

private def temLinhaEmBranco (s : String) : Bool :=
  let rec go : List Char → Bool → Bool
    | [], _ => false
    | '\n' :: _, true => true
    | '\n' :: rest, false => go rest true
    | c :: rest, true =>
      if c == ' ' || c == '\t' || c == '\r' then go rest true
      else go rest false
    | _ :: rest, false => go rest false
  go (stringToChars s) false

/-! ### Decodificador compartilhado de números escalados (2 casas decimais) -/

private def decodificarInteiroAgrupado (cs : List Char) (exigeAgrupamento4 : Bool) : Option Nat :=
  if cs.isEmpty then none
  else
    let grupos := dividirPorChar '.' cs
    match grupos with
    | [unico] =>
      if exigeAgrupamento4 && unico.length ≥ 4 then none
      else decodificarNatDigitosChars unico 1 unico.length
    | primeiro :: resto =>
      if primeiro.length < 1 || primeiro.length > 3 then none
      else
        match decodificarNatDigitosChars primeiro 1 3 with
        | none => none
        | some acc0 =>
          let rec go : List (List Char) → Nat → Option Nat
            | [], acc => some acc
            | g :: gs, acc =>
              if g.length != 3 then none
              else
                match decodificarNatDigitosChars g 3 3 with
                | none => none
                | some v => go gs (acc * 1000 + v)
          go resto acc0
    | [] => none

/-- Decodifica um número pt-BR para inteiro escalado por 100 conforme `modo`. -/
def decodificarValorEscalado (s : String) (modo : ModoDecimal) : Option Nat :=
  let partes := dividirPorChar ',' (stringToChars s)
  match partes with
  | [inteiroCs] =>
    match modo with
    | .obrigatorio2 => none
    | .opcional2 | .opcional1ou2 =>
      (decodificarInteiroAgrupado inteiroCs false).map (· * 100)
  | [inteiroCs, fracCs] =>
    let exige4 := match modo with | .obrigatorio2 => true | _ => false
    match decodificarInteiroAgrupado inteiroCs exige4 with
    | none => none
    | some inteiro =>
      match modo with
      | .opcional2 | .obrigatorio2 =>
        if fracCs.length != 2 then none
        else (decodificarNatDigitosChars fracCs 2 2).map (fun f => inteiro * 100 + f)
      | .opcional1ou2 =>
        if fracCs.length == 1 then
          (decodificarNatDigitosChars fracCs 1 1).map (fun f => inteiro * 100 + f * 10)
        else if fracCs.length == 2 then
          (decodificarNatDigitosChars fracCs 2 2).map (fun f => inteiro * 100 + f)
        else none
  | _ => none

/-- Ramo dedicado BRL com ponto decimal único e exatamente 2 dígitos (`1234.56`). -/
def decodificarDotDecimalBrl (s : String) : Option Nat :=
  match dividirPorChar '.' (stringToChars s) with
  | [inteiroCs, fracCs] =>
    if inteiroCs.isEmpty || fracCs.length != 2 then none
    else
      match decodificarNatDigitosChars inteiroCs 1 inteiroCs.length,
            decodificarNatDigitosChars fracCs 2 2 with
      | some inteiro, some frac => some (inteiro * 100 + frac)
      | _, _ => none
  | _ => none

/-! ### Datas por extenso, ISO e fragmentos canônicos do catálogo -/

def decodificarMesPt (s : String) : Option Nat :=
  match normalizarPalavraEstrita s with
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

private def decodificarDiaComOrdinalOpcional (s : String) : Option Nat :=
  let cs := stringToChars s
  match cs.reverse with
  | 'º' :: revRest | '°' :: revRest => decodificarNatDigitosChars revRest.reverse 1 2
  | _ => decodificarNatDigitosChars cs 1 2

/-- Decodifica estritamente uma data por extenso em português (`<dia>[º|°] de <mês> de <ano>`). -/
def decodificarDataExtenso (s : String) : Option (Nat × Nat × Nat) :=
  match dividirTokens s with
  | [diaTok, de1, mesTok, de2, anoTok] =>
    if normalizarPalavraEstrita de1 != "de" || normalizarPalavraEstrita de2 != "de" then
      none
    else
      match decodificarDiaComOrdinalOpcional diaTok, decodificarMesPt mesTok, decodificarNatDigitos anoTok 4 4 with
      | some dia, some mes, some ano => some (dia, mes, ano)
      | _, _, _ => none
  | [diaTok, ordTok, de1, mesTok, de2, anoTok] =>
    if (ordTok != "º" && ordTok != "°") ||
       normalizarPalavraEstrita de1 != "de" ||
       normalizarPalavraEstrita de2 != "de" then
      none
    else
      match decodificarNatDigitos diaTok 1 2, decodificarMesPt mesTok, decodificarNatDigitos anoTok 4 4 with
      | some dia, some mes, some ano => some (dia, mes, ano)
      | _, _, _ => none
  | _ => none

/-- Converte `(dia, mes, ano)` para `aaaammdd` somente se a data for válida e `ano > 0`. -/
def dataParaInt (dia mes ano : Nat) : Option Nat :=
  if ano > 0 && dataValida dia mes ano then
    some (ano * 10000 + mes * 100 + dia)
  else
    none

/-- Decodifica estritamente uma data ISO `YYYY-MM-DD` válida para `aaaammdd`. -/
def decodificarDataIsoValida (s : String) : Option Nat :=
  match stringToChars s with
  | [y1, y2, y3, y4, '-', m1, m2, '-', d1, d2] =>
    match decodificarNatDigitosChars [y1, y2, y3, y4] 4 4,
          decodificarNatDigitosChars [m1, m2] 2 2,
          decodificarNatDigitosChars [d1, d2] 2 2 with
    | some ano, some mes, some dia => dataParaInt dia mes ano
    | _, _, _ => none
  | _ => none

/-- Decodifica exatamente um fragmento JSON canônico `"campo":"YYYY-MM-DD"` com data válida. -/
def decodificarCampoDataCatalogo (campo : String) (s : String) : Option Nat :=
  let prefixo := stringToChars ("\"" ++ campo ++ "\":\"")
  let cs := stringToChars s
  if cs.length != prefixo.length + 11 then none
  else if cs.take prefixo.length != prefixo then none
  else
    let resto := cs.drop prefixo.length
    if resto.getLast? != some '"' then none
    else decodificarDataIsoValida (String.ofList (resto.take 10))

/-! ### Prazo com verbo gatilho -/

private def prefixoPrazoGatilho (toks : List String) : Option (List String) :=
  match toks with
  | "no" :: "prazo" :: rest => some rest
  | "prazo" :: "maximo" :: rest => some rest
  | "prazo" :: "limite" :: rest => some rest
  | "prazo" :: "final" :: rest => some rest
  | "entrega" :: rest => some rest
  | "entregue" :: rest => some rest
  | "apresentar" :: rest => some rest
  | "protocolar" :: rest => some rest
  | "requerer" :: rest => some rest
  | "recolher" :: rest => some rest
  | "enviar" :: rest => some rest
  | "encaminhar" :: rest => some rest
  | "prestar" :: "contas" :: rest => some rest
  | "vencera" :: rest => some rest
  | _ => none

/-- Decodifica um trecho de prazo com verbo gatilho + `até` + `[o dia]` + data válida para `aaaammdd`. -/
def decodificarPrazoExtenso (s : String) : Option Nat :=
  let rawToks := dividirTokens s
  let rec consumirGatilho : List String → Option (List String)
    | [] => none
    | t1 :: t2 :: rest =>
      match normalizarPalavraPt t1, normalizarPalavraPt t2 with
      | some "no", some "prazo" => some rest
      | some "prazo", some "maximo" => some rest
      | some "prazo", some "limite" => some rest
      | some "prazo", some "final" => some rest
      | some "prestar", some "contas" => some rest
      | some w1, _ =>
        match prefixoPrazoGatilho [w1] with
        | some [] => some (t2 :: rest)
        | _ => none
      | none, _ => none
    | [t1] =>
      match normalizarPalavraPt t1 with
      | some w1 =>
        match prefixoPrazoGatilho [w1] with
        | some [] => some []
        | _ => none
      | none => none
  match consumirGatilho rawToks with
  | none => none
  | some (ateTok :: aposAte) =>
    if normalizarPalavraPt ateTok != some "ate" then none
    else
      let dataToks :=
        match aposAte with
        | oTok :: diaTok :: resto =>
          if normalizarPalavraPt oTok == some "o" && normalizarPalavraPt diaTok == some "dia" then
            resto
          else
            aposAte
        | _ => aposAte
      match decodificarDataExtenso (String.intercalate " " dataToks) with
      | some (dia, mes, ano) => dataParaInt dia mes ano
      | none => none
  | some [] => none

/-! ### Cláusula de vigência com data fixa e data de assinatura interna -/

private def ehPontuacaoBorda (c : Char) : Bool :=
  c == '.' || c == ',' || c == ';' || c == ':' || c == '(' || c == ')'

private def removerPontuacaoBorda (s : String) : String :=
  let cs := (stringToChars s).dropWhile ehPontuacaoBorda
  String.ofList (cs.reverse.dropWhile ehPontuacaoBorda).reverse

private def ehAdjetivoEfeito (w : String) : Bool :=
  w == "financeiro" || w == "financeiros" ||
  w == "juridico" || w == "juridicos" ||
  w == "legal" || w == "legais" ||
  w == "fiscal" || w == "fiscais" ||
  w == "funcional" || w == "funcionais" ||
  w == "orcamentario" || w == "orcamentarios" ||
  w == "pecuniario" || w == "pecuniarios" ||
  w == "tributario" || w == "tributarios"

private def iniciaMarcadorEfeitoData : List (Option String) → Bool
  | some "a" :: some "contar" :: some "de" :: _ => true
  | some "a" :: some "partir" :: some "de" :: _ => true
  | some "no" :: some "dia" :: _ => true
  | some "desde" :: _ => true
  | some "em" :: _ => true
  | _ => false

private def temExpressaoRetroatividade : List (Option String) → Bool
  | [] => false
  | some w :: rest =>
    if w.startsWith "retroag" || w.startsWith "retroativ" then true
    else if w == "efeito" || w == "efeitos" then
      let aposAdj :=
        match rest with
        | some adj :: tail => if ehAdjetivoEfeito adj then tail else rest
        | _ => rest
      if iniciaMarcadorEfeitoData aposAdj then true
      else temExpressaoRetroatividade rest
    else temExpressaoRetroatividade rest
  | none :: rest => temExpressaoRetroatividade rest

private def consumirSujeitoVigencia : List String → Option (List String)
  | t1 :: t2 :: rest =>
    match normalizarPalavraPt (removerPontuacaoBorda t1), normalizarPalavraPt (removerPontuacaoBorda t2) with
    | some "esta", some "lei" | some "esta", some "lel" =>
      match rest with
      | t3 :: tail =>
        match normalizarPalavraPt (removerPontuacaoBorda t3) with
        | some "complementar" | some "municipal" | some "organica" => some tail
        | _ => some rest
      | [] => some []
    | some "a", some "presente" =>
      match rest with
      | t3 :: tail =>
        match normalizarPalavraPt (removerPontuacaoBorda t3) with
        | some "lei" | some "lel" =>
          match tail with
          | t4 :: tail2 =>
            match normalizarPalavraPt (removerPontuacaoBorda t4) with
            | some "complementar" | some "municipal" | some "organica" => some tail2
            | _ => some tail
          | [] => some []
        | _ => none
      | [] => none
    | _, _ => none
  | _ => none

private def consumirDataExtensoPrefixo (toks : List String) : Option (Nat × List String) :=
  match toks with
  | d :: de1 :: m :: de2 :: a :: rest =>
    match decodificarDataExtenso (String.intercalate " " [d, de1, m, de2, removerPontuacaoBorda a]) with
    | some (dia, mes, ano) =>
      match dataParaInt dia mes ano with
      | some dt => some (dt, rest)
      | none => none
    | none =>
      match rest with
      | a2 :: rest2 =>
        match decodificarDataExtenso (String.intercalate " " [d, de1, m, de2, a, removerPontuacaoBorda a2]) with
        | some (dia, mes, ano) =>
          match dataParaInt dia mes ano with
          | some dt => some (dt, rest2)
          | none => none
        | none => none
      | [] => none
  | _ => none

/-- Decodifica uma cláusula de vigência com data fixa (`Esta Lei entra(rá) em vigor em|a partir de|no dia <data>`),
    retornando `(dataVigencia, declaraRetroatividade)`. -/
def decodificarClausulaVigenciaFixa (s : String) : Option (Nat × Bool) :=
  let rawToks := dividirTokens s
  match consumirSujeitoVigencia rawToks with
  | none => none
  | some (v1 :: v2 :: v3 :: aposVigor) =>
    let okVerbo :=
      match normalizarPalavraPt v1, normalizarPalavraPt v2, normalizarPalavraPt v3 with
      | some "entra", some "em", some "vigor" => true
      | some "entrara", some "em", some "vigor" => true
      | _, _, _ => false
    if !okVerbo then none
    else
      let aposPrep : Option (List String) :=
        match aposVigor with
        | p1 :: r1 =>
          if normalizarPalavraPt p1 == some "em" then some r1
          else
            match r1 with
            | p2 :: r2 =>
              if normalizarPalavraPt p1 == some "no" && normalizarPalavraPt p2 == some "dia" then
                some r2
              else
                match r2 with
                | p3 :: r3 =>
                  if normalizarPalavraPt p1 == some "a" &&
                     normalizarPalavraPt p2 == some "partir" &&
                     normalizarPalavraPt p3 == some "de" then
                    some r3
                  else none
                | [] => none
            | [] => none
        | [] => none
      match aposPrep with
      | none => none
      | some dataMaisResto =>
        match consumirDataExtensoPrefixo dataMaisResto with
        | none => none
        | some (dataVigencia, _) =>
          let normToks := rawToks.map (fun t => normalizarPalavraPt (removerPontuacaoBorda t))
          some (dataVigencia, temExpressaoRetroatividade normToks)
  | _ => none

private def ehAncoraAssinatura (tok : String) : Bool :=
  match normalizarPalavraPt (removerPontuacaoBorda tok) with
  | some "gabinete" | some "paco" | some "sala" | some "prefeitura" | some "camara" | some "em" => true
  | _ => false

/-- Decodifica a data de assinatura interna no fecho da norma (`Gabinete do ... [em] <data por extenso>[.]`). -/
def decodificarDataAssinaturaTexto (s : String) : Option Nat :=
  let rawToks := dividirTokens s
  match rawToks with
  | [] => none
  | first :: _ =>
    if !ehAncoraAssinatura first then none
    else
      let n := rawToks.length
      if n < 5 then none
      else
        let ultimos5 := rawToks.drop (n - 5)
        match consumirDataExtensoPrefixo ultimos5 with
        | some (dt, []) => some dt
        | _ =>
          if n < 6 then none
          else
            let ultimos6 := rawToks.drop (n - 6)
            match consumirDataExtensoPrefixo ultimos6 with
            | some (dt, []) => some dt
            | _ => none

/-! ### Numerais por extenso (cardinais, moedas e percentuais) -/

private def tokenizarPalavrasPt (s : String) : Option (List String) :=
  let rec go (cs : List Char) (cur : List Char) (acc : List String) : Option (List String) :=
    match cs with
    | [] =>
      let finalAcc :=
        if cur.isEmpty then some acc
        else (normalizarPalavraPt (String.ofList cur.reverse)).map (· :: acc)
      match finalAcc with
      | none => none
      | some xs =>
        let res := xs.reverse
        if res.isEmpty || res.getLast? == some "," then none else some res
    | c :: rest =>
      if ehEspaco c then
        if cur.isEmpty then go rest [] acc
        else
          match normalizarPalavraPt (String.ofList cur.reverse) with
          | none => none
          | some w => go rest [] (w :: acc)
      else if c == ',' then
        if !cur.isEmpty then
          match normalizarPalavraPt (String.ofList cur.reverse) with
          | none => none
          | some w => go rest [] ("," :: w :: acc)
        else if acc.isEmpty || acc.head? == some "," then
          none
        else
          go rest [] ("," :: acc)
      else
        go rest (c :: cur) acc
  go (stringToChars s) [] []

private def valorUnidade (tok : String) (permiteHum : Bool) : Option Nat :=
  match tok with
  | "um" | "uma" => some 1
  | "dois" | "duas" => some 2
  | "tres" => some 3
  | "quatro" => some 4
  | "cinco" => some 5
  | "seis" => some 6
  | "sete" => some 7
  | "oito" => some 8
  | "nove" => some 9
  | "hum" => if permiteHum then some 1 else none
  | _ => none

private def valorDigitoSimples (tok : String) : Option Nat :=
  if tok == "zero" then some 0 else valorUnidade tok false

private def valorDezenaEspecial (tok : String) : Option Nat :=
  match tok with
  | "dez" => some 10
  | "onze" => some 11
  | "doze" => some 12
  | "treze" => some 13
  | "quatorze" | "catorze" => some 14
  | "quinze" => some 15
  | "dezesseis" => some 16
  | "dezessete" => some 17
  | "dezoito" => some 18
  | "dezenove" => some 19
  | _ => none

private def valorDezena (tok : String) : Option Nat :=
  match tok with
  | "vinte" => some 20
  | "trinta" => some 30
  | "quarenta" => some 40
  | "cinquenta" => some 50
  | "sessenta" => some 60
  | "setenta" => some 70
  | "oitenta" => some 80
  | "noventa" => some 90
  | _ => none

private def valorCentena (tok : String) : Option Nat :=
  match tok with
  | "duzentos" | "duzentas" => some 200
  | "trezentos" | "trezentas" => some 300
  | "quatrocentos" | "quatrocentas" => some 400
  | "quinhentos" | "quinhentas" => some 500
  | "seiscentos" | "seiscentas" => some 600
  | "setecentos" | "setecentas" => some 700
  | "oitocentos" | "oitocentas" => some 800
  | "novecentos" | "novecentas" => some 900
  | _ => none

private def ehCardinalFeminino (tok : String) : Bool :=
  match tok with
  | "uma" | "duas" | "duzentas" | "trezentas" | "quatrocentas"
  | "quinhentas" | "seiscentas" | "setecentas" | "oitocentas" | "novecentas" => true
  | _ => false

private def valorEscala (tok : String) : Option (Nat × Option Bool) :=
  match tok with
  | "mil" => some (1000, none)
  | "milhao" => some (1000000, some true)
  | "milhoes" => some (1000000, some false)
  | "bilhao" => some (1000000000, some true)
  | "bilhoes" => some (1000000000, some false)
  | _ => none

private def decodificarAbaixo100 (toks : List String) (permiteHum : Bool) : Option (Nat × List String) :=
  match toks with
  | [] => none
  | tok :: rest =>
    match valorUnidade tok permiteHum with
    | some v => some (v, rest)
    | none =>
      match valorDezenaEspecial tok with
      | some v => some (v, rest)
      | none =>
        match valorDezena tok with
        | none => none
        | some v =>
          match rest with
          | "e" :: uTok :: rest2 =>
            match valorUnidade uTok permiteHum with
            | some u => some (v + u, rest2)
            | none => some (v, rest)
          | _ => some (v, rest)

private def decodificarAbaixo1000 (toks : List String) (permiteHum : Bool) : Option (Nat × List String) :=
  match toks with
  | [] => none
  | "cem" :: rest => some (100, rest)
  | "cento" :: "e" :: rest =>
    match decodificarAbaixo100 rest permiteHum with
    | some (v, rest2) => some (100 + v, rest2)
    | none => none
  | "cento" :: _ => none
  | tok :: rest =>
    match valorCentena tok with
    | some v =>
      match rest with
      | "e" :: rest2 =>
        match decodificarAbaixo100 rest2 permiteHum with
        | some (u, rest3) => some (v + u, rest3)
        | none => some (v, rest)
      | _ => some (v, rest)
    | none => decodificarAbaixo100 (tok :: rest) permiteHum

private def decodificarCardinalTokens (toks : List String) (permiteHum : Bool) : Option Nat :=
  if toks.isEmpty then none
  else if toks == ["zero"] then some 0
  else if toks.contains "zero" then none
  else
    let rec go : Nat → List String → Nat → Nat → Option Nat
      | 0, [], total, _ => some total
      | 0, _ :: _, _, _ => none
      | _ + 1, [], total, _ => some total
      | fuel + 1, cur, total, maxScale =>
        let step : Option (Nat × Nat × List String) :=
          match cur with
          | "mil" :: rest => some (1, 1000, rest)
          | _ =>
            match decodificarAbaixo1000 cur permiteHum with
            | none => none
            | some (mult, rest) =>
              match rest with
              | sTok :: rest2 =>
                match valorEscala sTok with
                | some (scale, req) =>
                  let okReq :=
                    match req with
                    | none => true
                    | some true => mult == 1
                    | some false => mult ≥ 2
                  if okReq then some (mult, scale, rest2) else none
                | none => some (mult, 1, rest)
              | [] => some (mult, 1, [])
        match step with
        | none => none
        | some (mult, scale, rest) =>
          if scale ≥ maxScale then none
          else
            let total' := total + mult * scale
            match rest with
            | [] => some total'
            | sep :: afterSep =>
              if scale == 1 then none
              else if sep == "," || sep == "e" then
                match afterSep with
                | [] => none
                | nextTok :: _ =>
                  if nextTok == "," || nextTok == "e" then none
                  else go fuel afterSep total' scale
              else
                go fuel rest total' scale
    go (toks.length + 1) toks 0 1000000000000

private def numeroUnidadeValido (val : Nat) (tok singular plural : String) : Bool :=
  if val == 1 then tok == singular else tok == plural

private def frasesMoeda : Moeda → List String × List String
  | .brl => (["real"], ["reais"])
  | .cr => (["cruzeiro"], ["cruzeiros"])
  | .cz => (["cruzado"], ["cruzados"])
  | .ncz => (["cruzado", "novo"], ["cruzados", "novos"])
  | .ncr => (["cruzeiro", "novo"], ["cruzeiros", "novos"])
  | .crReal => (["cruzeiro", "real"], ["cruzeiros", "reais"])

private def buscarFrasesMoeda (toks singular plural : List String) : List (Nat × Nat × Bool) :=
  let sLen := singular.length
  let pLen := plural.length
  let rec go : Nat → Nat → List String → List (Nat × Nat × Bool) → List (Nat × Nat × Bool)
    | 0, _, _, acc => acc.reverse
    | _ + 1, _, [], acc => acc.reverse
    | fuel + 1, idx, cur, acc =>
      if cur.take sLen == singular then
        go fuel (idx + sLen) (cur.drop sLen) ((idx, idx + sLen, true) :: acc)
      else if cur.take pLen == plural then
        go fuel (idx + pLen) (cur.drop pLen) ((idx, idx + pLen, false) :: acc)
      else
        go fuel (idx + 1) cur.tail acc
  go (toks.length + 1) 0 toks []

private def decodificarCentavosTokens (toks : List String) (permiteHum : Bool) : Option Nat :=
  if toks.length < 2 then none
  else
    match toks.getLast? with
    | some lastTok =>
      if lastTok != "centavo" && lastTok != "centavos" then none
      else
        match decodificarCardinalTokens toks.dropLast permiteHum with
        | some cents =>
          if cents ≤ 99 && numeroUnidadeValido cents lastTok "centavo" "centavos" then
            some cents
          else none
        | none => none
    | none => none

/-- Decodifica valor monetário por extenso em centavos para `moeda`. -/
def decodificarPalavrasMoeda (texto : String) (moeda : Moeda) (permiteCentavos : Bool) : Option Nat :=
  let (singular, plural) := frasesMoeda moeda
  let permiteHum := moeda != .brl
  match tokenizarPalavrasPt texto with
  | none => none
  | some toks =>
    let centOnly : Option Nat :=
      if !permiteCentavos then none
      else
        let deSuffix := "de" :: singular
        let cand : Option (List String) :=
          if toks.length ≥ 2 + deSuffix.length &&
             toks.drop (toks.length - deSuffix.length) == deSuffix then
            let pre := toks.take (toks.length - deSuffix.length)
            if pre.getLast? == some "centavo" || pre.getLast? == some "centavos" then
              some pre
            else none
          else if toks.length ≥ 2 && (toks.getLast? == some "centavo" || toks.getLast? == some "centavos") then
            some toks
          else none
        match cand with
        | some centToks =>
          if (buscarFrasesMoeda centToks singular plural).isEmpty then
            decodificarCentavosTokens centToks permiteHum
          else none
        | none => none
    match centOnly with
    | some v => some v
    | none =>
      match buscarFrasesMoeda toks singular plural with
      | [(uStart, uEnd, isSing)] =>
        let mainRaw := toks.take uStart
        let rest := toks.drop uEnd
        let hasDe := mainRaw.getLast? == some "de"
        let mainToks := if hasDe then mainRaw.dropLast else mainRaw
        match decodificarCardinalTokens mainToks permiteHum with
        | none => none
        | some mainVal =>
          if hasDe && !(mainVal > 0 && mainVal % 1000000 == 0) then none
          else if (mainVal == 1) != isSing then none
          else
            match rest with
            | [] => some (mainVal * 100)
            | "e" :: centRest =>
              if !permiteCentavos then none
              else
                (decodificarCentavosTokens centRest permiteHum).map (fun c => mainVal * 100 + c)
            | _ => none
      | _ => none

private def dividirUnicaOcorrencia (alvo : String) (toks : List String) : Option (List String × List String) :=
  let rec go : List String → List String → Option (List String × List String)
    | [], _ => none
    | t :: rest, pre =>
      if t == alvo then
        if rest.contains alvo then none
        else some (pre.reverse, rest)
      else go rest (t :: pre)
  go toks []

/-- Decodifica percentual por extenso em centésimos de ponto percentual. -/
def decodificarPalavrasPercentual (texto : String) : Option Nat :=
  match tokenizarPalavrasPt texto with
  | none => none
  | some toks =>
    if toks.length < 3 || toks.drop (toks.length - 2) != ["por", "cento"] then
      none
    else
      let body := toks.take (toks.length - 2)
      if body == ["meio"] then
        some 50
      else if body.length ≥ 3 && body.drop (body.length - 2) == ["e", "meio"] then
        let wholeToks := body.take (body.length - 2)
        if wholeToks.any ehCardinalFeminino then none
        else
          match decodificarCardinalTokens wholeToks false with
          | some w => if w ≥ 1 then some (w * 100 + 50) else none
          | none => none
      else if body.contains "virgula" then
        match dividirUnicaOcorrencia "virgula" body with
        | none => none
        | some (wholeToks, fracToks) =>
          match decodificarCardinalTokens wholeToks false with
          | none => none
          | some w =>
            match fracToks with
            | [] => none
            | [dTok] =>
              match valorDigitoSimples dTok with
              | some d => some (w * 100 + d * 10)
              | none =>
                match decodificarCardinalTokens [dTok] false with
                | some f => if 10 ≤ f && f ≤ 99 then some (w * 100 + f) else none
                | none => none
            | ["zero", dTok] =>
              (valorDigitoSimples dTok).map (fun d => w * 100 + d)
            | _ =>
              match decodificarCardinalTokens fracToks false with
              | some f => if 10 ≤ f && f ≤ 99 then some (w * 100 + f) else none
              | none => none
      else
        match body.getLast? with
        | some lastTok =>
          if lastTok == "decimo" || lastTok == "decimos" ||
             lastTok == "centesimo" || lastTok == "centesimos" then
            let prefixo := body.dropLast
            let intPos := prefixo.filter (fun t => t == "inteiro" || t == "inteiros")
            let parsedInt : Option (Nat × List String) :=
              if intPos.isEmpty then
                some (0, prefixo)
              else if intPos.length != 1 then
                none
              else
                let splitOpt :=
                  match dividirUnicaOcorrencia "inteiro" prefixo with
                  | some (a, b) => some (a, "inteiro", b)
                  | none =>
                    (dividirUnicaOcorrencia "inteiros" prefixo).map (fun (a, b) => (a, "inteiros", b))
                match splitOpt with
                | none => none
                | some (wholeToks, iUnit, "e" :: fracToks) =>
                  if fracToks.isEmpty then none
                  else
                    match decodificarCardinalTokens wholeToks false with
                    | some w =>
                      if numeroUnidadeValido w iUnit "inteiro" "inteiros" then
                        some (w, fracToks)
                      else none
                    | none => none
                | _ => none
            match parsedInt with
            | none => none
            | some (w, fracToks) =>
              match decodificarCardinalTokens fracToks false with
              | none => none
              | some f =>
                if lastTok == "decimo" || lastTok == "decimos" then
                  if 1 ≤ f && f ≤ 9 && numeroUnidadeValido f lastTok "decimo" "decimos" then
                    some (w * 100 + f * 10)
                  else none
                else
                  if 1 ≤ f && f ≤ 99 && numeroUnidadeValido f lastTok "centesimo" "centesimos" then
                    some (w * 100 + f)
                  else none
          else
            (decodificarCardinalTokens body false).map (· * 100)
        | none => none

private def janelaCruzeiroCentavos (d : Nat) : Bool :=
  (19421101 ≤ d && d ≤ 19641201) ||
  (19700515 ≤ d && d ≤ 19840815) ||
  (19900316 ≤ d && d ≤ 19930731)

private def janelaCruzeiroSemCentavos (d : Nat) : Bool :=
  (19641202 ≤ d && d ≤ 19670212) ||
  (19840816 ≤ d && d ≤ 19860227)

private def janelaCruzeiroReal (d : Nat) : Bool :=
  19930801 ≤ d && d ≤ 19940630

/-- Resolve símbolo monetário bruto + data opcional da norma (`aaaammdd`) para `(Moeda, permiteCentavos)`. -/
def resolverSimboloMoeda (simbolo : String) (dataNorma : Option Nat) : Option (Moeda × Bool) :=
  match simbolo with
  | "R$" => some (.brl, true)
  | "Cz$" | "CZ$" => some (.cz, true)
  | "NCz$" | "NCZ$" => some (.ncz, true)
  | "NCr$" | "NCR$" | "Ncr$" => some (.ncr, true)
  | "Cr$" =>
    match dataNorma with
    | some d => some (.cr, janelaCruzeiroCentavos d)
    | none => none
  | "CR$" =>
    match dataNorma with
    | none => none
    | some d =>
      if janelaCruzeiroReal d then some (.crReal, true)
      else if janelaCruzeiroCentavos d then some (.cr, true)
      else if janelaCruzeiroSemCentavos d then some (.cr, false)
      else none
  | _ => none

private def separarParentesesPlano (s : String) : Option (String × String) :=
  let cs := stringToChars s
  if cs.getLast? != some ')' then none
  else
    let rec acharAbre : List Char → List Char → Option (List Char × List Char)
      | [], _ => none
      | '(' :: rest, pre =>
        if rest.isEmpty then none
        else
          let inner := rest.dropLast
          if inner.isEmpty || inner.contains '(' || inner.contains ')' then none
          else some (pre.reverse, inner)
      | ')' :: _, _ => none
      | c :: rest, pre => acharAbre rest (c :: pre)
    match acharAbre cs [] with
    | none => none
    | some (preCs, innerCs) =>
      let inner := String.ofList innerCs
      if temLinhaEmBranco inner then none
      else
        -- Entre o número e `(` permite-se espaço/tab e no máximo uma quebra de linha simples
        let rec apararSep : List Char → Bool → Option (List Char)
          | [], _ => some []
          | '\n' :: '\r' :: rest, viuNl =>
            if viuNl then none else apararSep rest true
          | '\n' :: rest, viuNl =>
            if viuNl then none else apararSep rest true
          | c :: rest, viuNl =>
            if c == ' ' || c == '\t' then apararSep rest viuNl
            else if c == '\r' then none
            else some (c :: rest)
        match apararSep preCs.reverse false with
        | none => none
        | some trimmedRev =>
          let leftStr := String.ofList trimmedRev.reverse
          if leftStr.isEmpty then none else some (leftStr, inner)

private def separarSimboloMoeda (s : String) : Option (String × String) :=
  let candidatos := ["NCz$", "NCZ$", "NCr$", "NCR$", "Ncr$", "Cz$", "CZ$", "Cr$", "CR$", "R$"]
  let cs := stringToChars s
  let rec go : List String → Option (String × String)
    | [] => none
    | sym :: rest =>
      let symCs := stringToChars sym
      if cs.take symCs.length == symCs then
        let tailCs := (cs.drop symCs.length).dropWhile ehEspacoHoriz
        if tailCs.isEmpty then none else some (sym, String.ofList tailCs)
      else go rest
  go candidatos

/-- Decodifica um par `<valor> (<por extenso>)` (moeda ou percentual) em consumo integral. -/
def decodificarParNumeral (trecho : String) (dataNorma : Option Nat) : Option (UnidadeNumeral × Nat × Nat) :=
  match separarParentesesPlano trecho with
  | none => none
  | some (esq, interno) =>
    let esqCs := stringToChars esq
    if esqCs.getLast? == some '%' then
      let numCs := (esqCs.dropLast.reverse.dropWhile ehEspacoHoriz).reverse
      let numStr := String.ofList numCs
      match decodificarValorEscalado numStr .opcional1ou2, decodificarPalavrasPercentual interno with
      | some numerico, some extenso => some (.centesimosPercentuais, numerico, extenso)
      | _, _ => none
    else
      match separarSimboloMoeda esq with
      | none => none
      | some (sym, numStr) =>
        let numOpt :=
          match decodificarValorEscalado numStr .opcional2 with
          | some v => some v
          | none => if sym == "R$" then decodificarDotDecimalBrl numStr else none
        match numOpt, resolverSimboloMoeda sym dataNorma with
        | some numerico, some (moeda, permiteCentavos) =>
          if !permiteCentavos && numerico % 100 != 0 then none
          else
            match decodificarPalavrasMoeda interno moeda permiteCentavos with
            | some extenso => some (.centavos moeda, numerico, extenso)
            | none => none
        | _, _ => none

/-! ### Bloco contíguo de crédito adicional (Lei 4.320/1964, art. 43) -/

private def dividirLinhasCharsPartes (partes : List String) : List (List Char) :=
  match partes with
  | [] => []
  | _ =>
    let rec feedChars (rest : List Char) (cur : List Char) (acc : List (List Char)) :
        List Char × List (List Char) :=
      match rest with
      | [] => (cur, acc)
      | '\n' :: tail =>
        let line := match cur with | '\r' :: t => t.reverse | _ => cur.reverse
        feedChars tail [] (line :: acc)
      | c :: tail => feedChars tail (c :: cur) acc
    let rec goPartes (ps : List String) (cur : List Char) (acc : List (List Char)) :
        List (List Char) :=
      match ps with
      | [] =>
        let line := match cur with | '\r' :: t => t.reverse | _ => cur.reverse
        (line :: acc).reverse
      | p :: tail =>
        let (cur', acc') := feedChars (stringToChars p) cur acc
        goPartes tail cur' acc'
    goPartes partes [] []

private def extrairValoresBrlLinhaChars (cs : List Char) : Option (List Nat) :=
  let rec go : Nat → List Char → List Nat → Option (List Nat)
    | 0, [], acc => some acc.reverse
    | 0, _ :: _, _ => none
    | _ + 1, [], acc => some acc.reverse
    | fuel + 1, 'R' :: '$' :: rest, acc =>
      let rest1 := rest.dropWhile ehEspacoHoriz
      let numCs := rest1.takeWhile (fun c => ehDigitoAscii c || c == '.' || c == ',')
      let afterNum := rest1.drop numCs.length
      -- Recusa se houver dígito/ponto/vírgula colado ou valor malformado após `R$`
      match decodificarValorEscalado (String.ofList numCs) .obrigatorio2 with
      | none => none
      | some v => go fuel afterNum (v :: acc)
    | fuel + 1, _ :: rest, acc => go fuel rest acc
  go (cs.length + 1) cs []

private def ehLimitePalavra (c : Char) : Bool :=
  !(ehDigitoAscii c || (dobrarLetraPt c).isSome)

private def normalizarTokenChars (cs : List Char) : List Char :=
  cs.map fun c =>
    match dobrarLetraPt c with
    | some f => f
    | none => c

private def dividirTokensEspacoChars (cs : List Char) : List (List Char) :=
  let rec go (rest : List Char) (cur : List Char) (acc : List (List Char)) : List (List Char) :=
    match rest with
    | [] =>
      let acc := if cur.isEmpty then acc else cur.reverse :: acc
      acc.reverse
    | c :: tail =>
      if ehEspaco c then
        if cur.isEmpty then go tail [] acc
        else go tail [] (cur.reverse :: acc)
      else
        go tail (c :: cur) acc
  go cs [] []

private def ehCabecalhoCreditoChars (cs : List Char) : Bool :=
  match dividirTokensEspacoChars cs with
  | t1 :: t2 :: t3 :: _ =>
    let w1 := normalizarTokenChars t1
    let w2 := normalizarTokenChars t2
    let w3 := ((normalizarTokenChars t3).reverse.dropWhile (fun c => c == ',' || c == ':')).reverse
    w1 == ['c', 'r', 'e', 'd', 'i', 't', 'o'] &&
    w2 == ['a', 'd', 'i', 'c', 'i', 'o', 'n', 'a', 'l'] &&
    (w3 == ['s', 'u', 'p', 'l', 'e', 'm', 'e', 'n', 't', 'a', 'r'] ||
     w3 == ['e', 's', 'p', 'e', 'c', 'i', 'a', 'l'])
  | _ => false

private def ehLinhaTotalChars (linha : List Char) : Bool :=
  let cs := linha.dropWhile (fun c => c == ' ' || c == '\t' || c == '\x0c')
  let rec matchChars : List Char → List Char → Option (List Char)
    | [], rest => some rest
    | target :: ts, cur =>
      match cur.dropWhile ehEspacoHoriz with
      | c :: rest =>
        if dobrarLetraPt c == some target then matchChars ts rest else none
      | [] => none
  match matchChars ['t', 'o', 't', 'a', 'l'] cs with
  | some [] => true
  | some (c :: _) => ehLimitePalavra c
  | none => false

private def ehPrefixoFolhaDotacaoChars (linha : List Char) : Bool :=
  let cs := linha.dropWhile (fun c => c == ' ' || c == '\t' || c == '\x0c')
  match cs with
  | d0 :: '.' :: d1 :: '.' :: d2 :: d3 :: '.' :: d4 :: d5 :: rest =>
    if (d0 == '3' || d0 == '4') &&
       ehDigitoAscii d1 && ehDigitoAscii d2 && ehDigitoAscii d3 &&
       ehDigitoAscii d4 && ehDigitoAscii d5 &&
       !(d4 == '0' && d5 == '0') then
      match rest with
      | [] => true
      | '.' :: suf =>
        let sufDigs := suf.takeWhile ehDigitoAscii
        let afterSuf := suf.drop sufDigs.length
        if 2 ≤ sufDigs.length && sufDigs.length ≤ 4 then
          match afterSuf with
          | [] => true
          | c :: _ => ehLimitePalavra c
        else false
      | c :: _ => ehLimitePalavra c
    else false
  | _ => false

private def pareceFolhaNaoReconhecidaChars (linha : List Char) : Bool :=
  let cs := linha.dropWhile (fun c => c == ' ' || c == '\t' || c == '\x0c')
  match cs with
  | d0 :: '.' :: d1 :: _ => (d0 == '3' || d0 == '4') && ehDigitoAscii d1
  | _ => false

/-- Decodifica bloco contíguo de crédito adicional representado em partes UTF-8 limitadas. -/
def decodificarBlocoCreditoPartes (partes : List String) : Option (Nat × List Nat) :=
  let linhas := dividirLinhasCharsPartes partes
  if linhas.length < 4 then none
  else
    match linhas with
    | [] => none
    | cabecalho :: resto =>
      if !ehCabecalhoCreditoChars cabecalho then none
      else
        match extrairValoresBrlLinhaChars cabecalho with
        | some [declarado] =>
          if declarado == 0 then none
          else
            match resto.getLast? with
            | none => none
            | some linhaFinal =>
              if !ehLinhaTotalChars linhaFinal then none
              else
                match extrairValoresBrlLinhaChars linhaFinal with
                | some [totalVal] =>
                  if totalVal != declarado then none
                  else
                    let meio := resto.dropLast
                    let rec goMeio : List (List Char) → List Nat → Option (List Nat)
                      | [], acc =>
                        let res := acc.reverse
                        if res.length ≥ 2 then some res else none
                      | ln :: lns, acc =>
                        let trimmed := apararChars ehEspacoHoriz ln
                        if trimmed.isEmpty then
                          goMeio lns acc
                        else if ehLinhaTotalChars ln then
                          none
                        else if ehPrefixoFolhaDotacaoChars ln then
                          match extrairValoresBrlLinhaChars ln with
                          | some [v] => goMeio lns (v :: acc)
                          | _ => none
                        else
                          -- Falha fechada em qualquer linha não classificada com valor R$ ou cara de dotação 3/4.*
                          match extrairValoresBrlLinhaChars ln with
                          | some [] =>
                            if pareceFolhaNaoReconhecidaChars ln then none
                            else goMeio lns acc
                          | _ => none
                    (goMeio meio []).map (fun parcelas => (declarado, parcelas))
                | _ => none
        | _ => none

/-- Decodifica bloco contíguo de crédito adicional (cabeçalho -> dotações -> TOTAL único). -/
def decodificarBlocoCredito (bloco : String) : Option (Nat × List Nat) :=
  decodificarBlocoCreditoPartes [bloco]

/-! ### Faixa de multa (BRL / UFM / VR) -/

private inductive TokenMulta where
  | palavra (raw : String)
  | virgula
  | paren
deriving Repr, DecidableEq

private def tokenizarMulta (s : String) : Option (List TokenMulta) :=
  let rec go : Nat → List Char → List Char → List TokenMulta → Option (List TokenMulta)
    | 0, [], cur, acc =>
      let acc' := if cur.isEmpty then acc else .palavra (String.ofList cur.reverse) :: acc
      some acc'.reverse
    | 0, _ :: _, _, _ => none
    | _ + 1, [], cur, acc =>
      let acc' := if cur.isEmpty then acc else .palavra (String.ofList cur.reverse) :: acc
      some acc'.reverse
    | fuel + 1, c :: rest, cur, acc =>
      if ehEspaco c then
        let acc' := if cur.isEmpty then acc else .palavra (String.ofList cur.reverse) :: acc
        go fuel rest [] acc'
      else if c == '(' then
        let acc' := if cur.isEmpty then acc else .palavra (String.ofList cur.reverse) :: acc
        let rec acharFecha : List Char → Option (List Char)
          | [] => none
          | '(' :: _ => none
          | ')' :: r => some r
          | _ :: r => acharFecha r
        match acharFecha rest with
        | none => none
        | some aposFecha => go fuel aposFecha [] (.paren :: acc')
      else if c == ')' then
        none
      else if c == ',' then
        -- Vírgula seguida de dígito pertence ao número decimal; caso contrário é separador
        match rest with
        | d :: _ =>
          if ehDigitoAscii d && !cur.isEmpty then
            go fuel rest (c :: cur) acc
          else
            let acc' := if cur.isEmpty then acc else .palavra (String.ofList cur.reverse) :: acc
            go fuel rest [] (.virgula :: acc')
        | [] =>
          let acc' := if cur.isEmpty then acc else .palavra (String.ofList cur.reverse) :: acc
          go fuel rest [] (.virgula :: acc')
      else
        go fuel rest (c :: cur) acc
  let cs := stringToChars s
  go (cs.length + 1) cs [] []

private def ehPalavraProibidaMulta (tok : String) : Bool :=
  let w := normalizarTokenTexto tok
  w == "parcela" || w == "parcelas" || w == "parcelamento" ||
  w == "prestacao" || w == "prestacoes" || w == "vezes" ||
  w == "ufir" || w == "btn" || w == "salario" || w == "salarios" ||
  w == "cr$" || w == "cz$" || w == "ncz$" || w == "ncr$" ||
  (stringToChars w).contains '%'

private def consumirUnidadePosMulta (toks : List TokenMulta) : Option (UnidadeMulta × List TokenMulta) :=
  match toks with
  | .palavra t1 :: rest =>
    let w1 := normalizarTokenTexto t1
    if w1 == "ufm" || w1 == "ufms" || w1 == "ufm's" then
      some (.ufm, rest)
    else if w1 == "vr" || w1 == "vrs" || w1 == "v.r." || w1 == "v.r" || w1 == "v.r.s" then
      some (.vr, rest)
    else
      match rest with
      | .palavra t2 :: .palavra t3 :: .palavra t4 :: rest4 =>
        let w2 := normalizarTokenTexto t2
        let w3 := normalizarTokenTexto t3
        let w4 := normalizarTokenTexto t4
        if (w1 == "unidade" && w2 == "fiscal" && w3 == "do" && w4 == "municipio") ||
           (w1 == "unidades" && w2 == "fiscais" && w3 == "do" && w4 == "municipio") then
          some (.ufm, rest4)
        else if (w1 == "valor" && w2 == "de" && w3 == "referencia" && w4 == "municipal") ||
                (w1 == "valores" && w2 == "de" && w3 == "referencia" && w4 == "municipal") then
          some (.vr, rest4)
        else
          if (w1 == "unidade" && w2 == "fiscal" && w3 == "municipal") ||
             (w1 == "unidades" && w2 == "fiscais" && w3 == "municipais") then
            some (.ufm, .palavra t4 :: rest4)
          else if (w1 == "valor" && w2 == "de" && w3 == "referencia") ||
                  (w1 == "valores" && w2 == "de" && w3 == "referencia") then
            some (.vr, .palavra t4 :: rest4)
          else none
      | .palavra t2 :: .palavra t3 :: rest3 =>
        let w2 := normalizarTokenTexto t2
        let w3 := normalizarTokenTexto t3
        if (w1 == "unidade" && w2 == "fiscal" && w3 == "municipal") ||
           (w1 == "unidades" && w2 == "fiscais" && w3 == "municipais") then
          some (.ufm, rest3)
        else if (w1 == "valor" && w2 == "de" && w3 == "referencia") ||
                (w1 == "valores" && w2 == "de" && w3 == "referencia") then
          some (.vr, rest3)
        else none
      | _ => none
  | _ => none

private def decodificarLimiteMulta (toks : List TokenMulta) : Option (Nat × Option UnidadeMulta × List TokenMulta) :=
  let (preUnit, aposPre) : Option UnidadeMulta × List TokenMulta :=
    match toks with
    | .palavra t :: rest =>
      let low := normalizarTokenTexto t
      if low == "r$" then (some .brl, rest)
      else if (stringToChars low).take 2 == ['r', '$'] then
        let numRest := String.ofList ((stringToChars t).drop 2)
        (some .brl, .palavra numRest :: rest)
      else (none, toks)
    | _ => (none, toks)
  match aposPre with
  | .palavra numTok :: rest1 =>
    match decodificarValorEscalado numTok .opcional1ou2 with
    | none => none
    | some val =>
      let rest2 :=
        match rest1 with
        | .paren :: r => r
        | r => r
      match consumirUnidadePosMulta rest2 with
      | some (postUnit, rest3) =>
        if preUnit.isSome then none -- unidade mista no mesmo limite
        else some (val, some postUnit, rest3)
      | none => some (val, preUnit, rest2)
  | _ => none

private def resolverUnidadeFaixa (u1 u2 : Option UnidadeMulta) : Option UnidadeMulta :=
  match u1, u2 with
  | some a, some b => if a == b then some a else none
  | some .brl, none => some .brl
  | none, some .ufm => some .ufm
  | none, some .vr => some .vr
  | _, _ => none

private def decodificarCorpoFaixaMulta (toks : List TokenMulta) : Option (Nat × Nat × UnidadeMulta) :=
  let tentarConn : Option (Nat × Nat × UnidadeMulta) :=
    match toks with
    | .palavra prepTok :: rest =>
      let prep := normalizarTokenTexto prepTok
      if prep != "de" && prep != "entre" then none
      else
        match decodificarLimiteMulta rest with
        | none => none
        | some (v1, u1, .palavra connTok :: rest2) =>
          let conn := normalizarTokenTexto connTok
          let connOk :=
            (prep == "de" && (conn == "a" || conn == "ate")) ||
            (prep == "entre" && conn == "e")
          if !connOk then none
          else
            match decodificarLimiteMulta rest2 with
            | some (v2, u2, []) =>
              (resolverUnidadeFaixa u1 u2).map (fun u => (v1, v2, u))
            | _ => none
        | _ => none
    | _ => none
  match tentarConn with
  | some r => some r
  | none =>
    -- Forma explícita mínimo ... [,|e] máximo ...
    let r1 :=
      match toks with
      | .palavra t1 :: .palavra t2 :: rest =>
        if normalizarTokenTexto t1 == "de" && normalizarTokenTexto t2 == "no" then rest
        else if normalizarTokenTexto t1 == "com" || normalizarTokenTexto t1 == "no" then .palavra t2 :: rest
        else toks
      | .palavra t1 :: rest =>
        if normalizarTokenTexto t1 == "com" || normalizarTokenTexto t1 == "no" then rest
        else toks
      | _ => toks
    let r2 :=
      match r1 with
      | .palavra t :: rest => if normalizarTokenTexto t == "valor" then rest else r1
      | _ => r1
    match r2 with
    | .palavra minTok :: restMin =>
      let wMin := normalizarTokenTexto minTok
      if wMin != "minimo" && wMin != "minima" then none
      else
        let r3 :=
          match restMin with
          | .palavra t :: rest => if normalizarTokenTexto t == "de" then rest else restMin
          | _ => restMin
        match decodificarLimiteMulta r3 with
        | none => none
        | some (v1, u1, aposB1) =>
          let aposSep : Option (List TokenMulta) :=
            match aposB1 with
            | .virgula :: r => some r
            | .palavra t :: r => if normalizarTokenTexto t == "e" then some r else none
            | _ => none
          match aposSep with
          | none => none
          | some r4 =>
            let r5 :=
              match r4 with
              | .palavra t :: rest => if normalizarTokenTexto t == "no" then rest else r4
              | _ => r4
            let r6 :=
              match r5 with
              | .palavra t :: rest => if normalizarTokenTexto t == "valor" then rest else r5
              | _ => r5
            match r6 with
            | .palavra maxTok :: restMax =>
              let wMax := normalizarTokenTexto maxTok
              if wMax != "maximo" && wMax != "maxima" then none
              else
                let r7 :=
                  match restMax with
                  | .palavra t :: rest => if normalizarTokenTexto t == "de" then rest else restMax
                  | _ => restMax
                match decodificarLimiteMulta r7 with
                | some (v2, u2, []) =>
                  (resolverUnidadeFaixa u1 u2).map (fun u => (v1, v2, u))
                | _ => none
            | _ => none
    | _ => none

private def tokenPonteSeguro (tok : TokenMulta) : Bool :=
  match tok with
  | .paren => false
  | .virgula => true
  | .palavra raw =>
    let cs := stringToChars raw
    !(cs.any ehDigitoAscii || cs.contains '$' || cs.contains ';' || cs.contains '%')

/-- Decodifica estritamente uma faixa de multa ancorada em `multa(s)` (consumo integral). -/
def decodificarFaixaMulta (s : String) : Option (Nat × Nat × UnidadeMulta) :=
  match tokenizarMulta s with
  | none => none
  | some toks =>
    let temProibida := toks.any fun
      | .palavra raw => ehPalavraProibidaMulta raw
      | _ => false
    if temProibida then none
    else
      match toks with
      | .palavra headTok :: rest =>
        let head := normalizarTokenTexto headTok
        if head != "multa" && head != "multas" then none
        else
          let rec buscar : List TokenMulta → Option (Nat × Nat × UnidadeMulta)
            | [] => none
            | cur@(t :: ts) =>
              match decodificarCorpoFaixaMulta cur with
              | some res => some res
              | none => if tokenPonteSeguro t then buscar ts else none
          buscar rest
      | _ => none

example : dataValida 29 2 2024 = true := by decide
example : dataValida 29 2 2023 = false := by decide
example : dataValida 31 4 2022 = false := by decide
example : decodificarParPalavras "que que" = some ("que", "que") := by decide
example : decodificarParPalavras "NÃO não" = some ("não", "não") := by decide
example : decodificarParPalavras "ação AÇÃO" = some ("ação", "ação") := by decide
example : decodificarParPalavras "que  que" = none := by decide
example : decodificarParPalavras "× ×" = none := by decide
example : decodificarParPalavras "÷ ÷" = none := by decide
example : palavrasRepetidas ["conselho", "de", "de", "saude"] = [1] := by decide
example : paresRepetidos ["nos", "termos", "do", "art", "do", "art"] = [2] := by decide
example : prazoVencidoNaPublicacao 20240110 20240201 = true := by decide
example : decodificarDataExtenso "31 de abril de 2024" = some (31, 4, 2024) := by decide
example : decodificarDataExtenso "31º de abril de 2024" = some (31, 4, 2024) := by decide
example : decodificarDataExtenso "31 º de abril de 2024" = some (31, 4, 2024) := by decide
example : decodificarDataExtenso "31/04/2024" = none := by decide
example : decodificarCampoDataCatalogo "data" "\"data\":\"2025-05-28\"" = some 20250528 := by decide
example : decodificarCampoDataCatalogo "data" "\"data\":\"2025-02-29\"" = none := by decide
example : decodificarPrazoExtenso "entregue até 10 de maio de 2018" = some 20180510 := by decide
example : decodificarPrazoExtenso "vigente até 10 de maio de 2018" = none := by decide
example : decodificarParNumeral "20% (dez por cento)" none = some (.centesimosPercentuais, 2000, 1000) := by decide
example : decodificarParNumeral "R$ 2.260.000,00 (dois milhões duzentos e\nsessenta reais)" none =
    some (.centavos .brl, 226000000, 200026000) := by decide
example : decodificarParNumeral "CR$ 900.000,06 (novecentos mil cruzeiros reais)" (some 19931129) =
    some (.centavos .crReal, 90000006, 90000000) := by decide
example : decodificarParNumeral "CR$ 31600,00 (TRÊS MIL E SEISCENTOS CRUZEIROS)" (some 19720817) =
    some (.centavos .cr, 3160000, 360000) := by decide
example : decodificarFaixaMulta "multa de 80 a 30 UFM" = some (8000, 3000, .ufm) := by decide
example : decodificarFaixaMulta "multa de R$ 500,00 até 100,00" = some (50000, 10000, .brl) := by decide
example : decodificarFaixaMulta "multa mínima de 80 VR e máxima de 30 VR" = some (8000, 3000, .vr) := by decide

end BrLaw.Texto
