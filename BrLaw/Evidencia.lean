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

private def ehEspaco (c : Char) : Bool :=
  c == ' ' || c == '\t' || c == '\n' || c == '\r'

private def digitoNat (c : Char) : Option Nat :=
  if '0' ≤ c && c ≤ '9' then some (c.toNat - '0'.toNat) else none

private def minusculaPt (c : Char) : Char :=
  if 'A' ≤ c && c ≤ 'Z' then Char.ofNat (c.toNat + 32) else c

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
  match consumirPrefixoArtigo s.toList with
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

/-- Evidência verificada pelo kernel: bloco contíguo de crédito adicional decodifica para
    `(declarado, parcelas)` com fechamento TOTAL = declarado e `somaConfere = false`. -/
def CreditoAdicionalSomaIncorretaExtraidaConfere
    (evBloco : FonteTrecho) (declarado : Nat) (parcelas : List Nat) : Prop :=
  evBloco.papel = "bloco_credito" ∧
  evBloco.tipoFonte = .textoExtraido ∧
  evBloco.ponteiroJson = "" ∧
  BrLaw.Texto.decodificarBlocoCredito evBloco.trechoExato = some (declarado, parcelas) ∧
  BrLaw.Regras.somaConfere declarado parcelas = false

instance (evBloco : FonteTrecho) (declarado : Nat) (parcelas : List Nat) :
    Decidable (CreditoAdicionalSomaIncorretaExtraidaConfere evBloco declarado parcelas) :=
  inferInstanceAs
    (Decidable (evBloco.papel = "bloco_credito" ∧
      evBloco.tipoFonte = .textoExtraido ∧
      evBloco.ponteiroJson = "" ∧
      BrLaw.Texto.decodificarBlocoCredito evBloco.trechoExato = some (declarado, parcelas) ∧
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
