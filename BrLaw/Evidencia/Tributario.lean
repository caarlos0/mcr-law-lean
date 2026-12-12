import BrLaw.Evidencia.Base
import BrLaw.Regras.Tributario

namespace BrLaw.Evidencia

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

private def mencionaIptu (toks : List String) : Bool :=
  toks.contains "iptu" ||
  contemSequenciaTokens toks ["imposto", "predial"] ||
  contemSequenciaTokens toks ["imposto", "sobre", "a", "propriedade", "predial", "e", "territorial", "urbana"]

/-- Verifica se o trecho da cláusula tributária corresponde à espécie tributária declarada. -/
def clausulaTributariaConfereEspecie (trecho : String) (especie : BrLaw.Regras.EspecieTributo) : Bool :=
  let toks := tokenizarPalavrasAscii trecho
  match especie with
  | .iptuBaseCalculo =>
    contemSequenciaTokens toks ["planta", "generica", "de", "valores"] ||
    contemSequenciaTokens toks ["planta", "genenca", "de", "valores"] ||
    contemSequenciaTokens toks ["planta", "de", "valores"] ||
    contemSequenciaTokens toks ["valor", "venal"] ||
    (mencionaIptu toks && contemSequenciaTokens toks ["base", "de", "calculo"])
  | .iptuAliquota =>
    mencionaIptu toks && clausulaIndicaOneracaoAliquota toks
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
