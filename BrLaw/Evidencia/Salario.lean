import BrLaw.Evidencia.Base
import BrLaw.Regras.Salario

namespace BrLaw.Evidencia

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

end BrLaw.Evidencia
