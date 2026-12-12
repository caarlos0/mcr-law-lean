import BrLaw.Evidencia.Base
import BrLaw.Regras.Lrf

namespace BrLaw.Evidencia

/-- Reconhece estritamente fórmula de sanção ou promulgação de lei municipal no texto-fonte
    (rejeitando projetos de lei sem sanção, como `aprovou a seguinte LEI`). -/
def ehFormulaSancao (s : String) : Bool :=
  let toks := (dividirTokens s).map fun t =>
    String.ofList ((BrLaw.Texto.stringToChars t).map charAsciiMinuscula)
  match toks with
  | ["sanciono", "a", "seguinte", "lei"]
  | ["sanciono", "seguinte", "lei"]
  | ["promulgo", "a", "seguinte", "lei"]
  | ["promulgo", "seguinte", "lei"]
  | ["sanciono", "e", "promulgo", "a", "seguinte", "lei"]
  | ["sanciona", "e", "promulga", "a", "seguinte", "lei"] => true
  | _ => false

/-- Decodifica estritamente um valor monetário em reais (`R$ 26.535,60` ou `R$26.535,60`)
    para inteiro em centavos, exigindo 2 casas decimais após vírgula. -/
def decodificarValorBrl (s : String) : Option Nat :=
  match dividirTokens s with
  | ["R$", numTok] => BrLaw.Texto.decodificarValorEscalado numTok .obrigatorio2
  | [tok] =>
    match BrLaw.Texto.stringToChars tok with
    | 'R' :: '$' :: rest =>
      BrLaw.Texto.decodificarValorEscalado (String.ofList rest) .obrigatorio2
    | _ => none
  | _ => none

/-- Decodifica estritamente uma data por extenso em português válida para `Dia` (`aaaammdd`). -/
def decodificarDataExtensoDia (s : String) : Option Dia :=
  match BrLaw.Texto.decodificarDataExtenso s with
  | some (d, m, a) => BrLaw.Texto.dataParaInt d m a
  | none => none

/-- Verificador booleano para `despesa_pessoal_periodo_eleitoral_lrf`:
    verifica fórmula de sanção, data `/data` da norma e da lei-base anterior,
    valores monetários `R$` decodificados em centavos (`valorNovo > valorAnterior`),
    data opcional de eficácia por extenso e violação de `BrLaw.Regras.violaLrfArt21`. -/
def checkDespesaPessoalPeriodoEleitoralLrf
    (evFormulaSancao evDataNorma evValorNovo evValorAnterior evDataAnterior : FonteTrecho)
    (evDataEficacia : Option FonteTrecho)
    (dataSancao dataAnterior dataEficacia : Dia)
    (valorAnterior valorNovo : Nat) : Bool :=
  let okEficacia :=
    match evDataEficacia with
    | none => dataEficacia == 0
    | some evEf =>
      evEf.papel == "data_eficacia" &&
      evEf.tipoFonte == .textoExtraido &&
      evEf.ponteiroJson == "" &&
      mesmaFonteTextoCatalogo evEf evDataNorma &&
      decodificarDataExtensoDia evEf.trechoExato == some dataEficacia
  evFormulaSancao.papel == "formula_sancao" &&
  evFormulaSancao.tipoFonte == .textoExtraido &&
  evFormulaSancao.ponteiroJson == "" &&
  evDataNorma.papel == "data_norma" &&
  evDataNorma.tipoFonte == .catalogoSapl &&
  evDataNorma.ponteiroJson == "/data" &&
  mesmaFonteTextoCatalogo evFormulaSancao evDataNorma &&
  ehFormulaSancao evFormulaSancao.trechoExato &&
  decodificarDataSancao evDataNorma.trechoExato == some dataSancao &&
  evValorNovo.papel == "valor_novo" &&
  evValorNovo.tipoFonte == .textoExtraido &&
  evValorNovo.ponteiroJson == "" &&
  mesmaFonteTextoCatalogo evValorNovo evDataNorma &&
  decodificarValorBrl evValorNovo.trechoExato == some valorNovo &&
  evValorAnterior.papel == "valor_anterior" &&
  evValorAnterior.tipoFonte == .textoExtraido &&
  evValorAnterior.ponteiroJson == "" &&
  evDataAnterior.papel == "data_norma_anterior" &&
  evDataAnterior.tipoFonte == .catalogoSapl &&
  evDataAnterior.ponteiroJson == "/data" &&
  mesmaFonteTextoCatalogo evValorAnterior evDataAnterior &&
  evValorAnterior.urn != evValorNovo.urn &&
  decodificarValorBrl evValorAnterior.trechoExato == some valorAnterior &&
  decodificarDataSancao evDataAnterior.trechoExato == some dataAnterior &&
  dataAnterior < dataSancao &&
  okEficacia &&
  BrLaw.Regras.violaLrfArt21
    { dataSancao := dataSancao
      dataEficacia := dataEficacia
      valorAnteriorCentavos := valorAnterior
      valorNovoCentavos := valorNovo }

/-- Evidência verificada pelo kernel para `despesa_pessoal_periodo_eleitoral_lrf`. -/
def DespesaPessoalPeriodoEleitoralLrfConfere
    (evFormulaSancao evDataNorma evValorNovo evValorAnterior evDataAnterior : FonteTrecho)
    (evDataEficacia : Option FonteTrecho)
    (dataSancao dataAnterior dataEficacia : Dia)
    (valorAnterior valorNovo : Nat) : Prop :=
  checkDespesaPessoalPeriodoEleitoralLrf
    evFormulaSancao evDataNorma evValorNovo evValorAnterior evDataAnterior
    evDataEficacia dataSancao dataAnterior dataEficacia valorAnterior valorNovo = true

instance
    (evFormulaSancao evDataNorma evValorNovo evValorAnterior evDataAnterior : FonteTrecho)
    (evDataEficacia : Option FonteTrecho)
    (dataSancao dataAnterior dataEficacia : Dia)
    (valorAnterior valorNovo : Nat) :
    Decidable (DespesaPessoalPeriodoEleitoralLrfConfere
      evFormulaSancao evDataNorma evValorNovo evValorAnterior evDataAnterior
      evDataEficacia dataSancao dataAnterior dataEficacia valorAnterior valorNovo) :=
  inferInstanceAs (Decidable (_ = true))

end BrLaw.Evidencia
