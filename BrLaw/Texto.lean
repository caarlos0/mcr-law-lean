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

/-- Decodifica estritamente um par de palavras latinas não vazias separadas por um único espaço ASCII,
    com limite de comprimento e conversão determinística para minúsculas. -/
def decodificarParPalavras (s : String) : Option (String × String) :=
  match separarEmUnicoEspaco s.toList with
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

end BrLaw.Texto
