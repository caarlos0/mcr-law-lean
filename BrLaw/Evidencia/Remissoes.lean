import BrLaw.Evidencia.Estrutura
import BrLaw.Regras.Remissoes

namespace BrLaw.Evidencia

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

/-! ## Parsers estritos de citações, revogações, cabeçalhos e artigos -/

private def sufixoLetra (c : Char) : Option Nat :=
  let a := charAsciiMinuscula c
  if 'a' ≤ a && a ≤ 'z' then some (a.toNat - 'a'.toNat + 1) else none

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
  | '0' :: d :: _ => if ehDigitoAscii d then none else some (0, cs.tail)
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

end BrLaw.Evidencia
