import BrLaw.Evidencia.Base
import BrLaw.Regras.Valores

namespace BrLaw.Evidencia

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

end BrLaw.Evidencia
