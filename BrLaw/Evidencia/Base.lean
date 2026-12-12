import BrLaw.Historico
import BrLaw.Texto

namespace BrLaw.Evidencia

/-- Origem da evidência citada em um achado. -/
inductive TipoFonte where
  | textoExtraido
  | catalogoSapl
  | votacaoSapl
  | configQuorum
deriving Repr, DecidableEq

/-- Trecho exato da fonte com localização e hash SHA-256 do snapshot analisado.
    Para recortes extensos, `trechoPartes` pode transportar o mesmo trecho exato em
    partes UTF-8 limitadas contíguas (exigindo `trechoExato = ""` para evitar ambiguidade). -/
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
  trechoPartes : List String := []
deriving Repr, DecidableEq

/-- Retorna as partes UTF-8 canônicas de um `FonteTrecho`, falhando fechado se `trechoExato`
    e `trechoPartes` estiverem ambos preenchidos ou se houver parte vazia em `trechoPartes`. -/
def FonteTrecho.partesTexto (ev : FonteTrecho) : Option (List String) :=
  if ev.trechoPartes.isEmpty then
    some [ev.trechoExato]
  else if ev.trechoExato.isEmpty && ev.trechoPartes.all (fun p => !p.isEmpty) then
    some ev.trechoPartes
  else
    none

export BrLaw.Texto (
  ehEspaco
  ehDigitoAscii
  digitoNat
  decodificarNatDigitos
  dividirTokens
  charAsciiMinuscula
  minusculaSemAcento
  normalizarAscii
  decodificarMesPt
)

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

/-- Mesmo documento de texto extraído entre dois recortes (tipo, URN, `sourceId`, snapshot e SHA-256). -/
def mesmoTexto (ev1 ev2 : FonteTrecho) : Bool :=
  ev1.tipoFonte == .textoExtraido &&
  ev2.tipoFonte == .textoExtraido &&
  ev1.urn == ev2.urn &&
  ev1.sourceId == ev2.sourceId &&
  ev1.snapshot == ev2.snapshot &&
  ev1.sha256 == ev2.sha256

/-- Decodifica estritamente o campo canônico `"data":"YYYY-MM-DD"` do catálogo SAPL
    em `Dia` (`YYYYMMDD`), exigindo dígitos ASCII de largura fixa e data gregoriana válida. -/
def decodificarDataSancao (s : String) : Option Dia :=
  BrLaw.Texto.decodificarCampoDataCatalogo "data" s

/-- Regra verificada pelo kernel sobre dados extraídos sem prova formal da extração textual. -/
def RegraSobreDadosExtraidos (_evidencias : List FonteTrecho) (regra : Prop) : Prop :=
  regra

instance (evidencias : List FonteTrecho) (regra : Prop) [Decidable regra] :
    Decidable (RegraSobreDadosExtraidos evidencias regra) :=
  inferInstanceAs (Decidable regra)

end BrLaw.Evidencia
