import BrLaw.Texto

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

end BrLaw.Evidencia
