import BrLaw.Evidencia.Base
import BrLaw.Regras.Delegacao

namespace BrLaw.Evidencia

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

end BrLaw.Evidencia
