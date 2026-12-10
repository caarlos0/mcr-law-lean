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
example : palavrasRepetidas ["conselho", "de", "de", "saude"] = [1] := by decide
example : paresRepetidos ["nos", "termos", "do", "art", "do", "art"] = [2] := by decide
example : prazoVencidoNaPublicacao 20240110 20240201 = true := by decide

end BrLaw.Texto
