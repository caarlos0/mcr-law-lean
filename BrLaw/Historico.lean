import BrLaw.Model
import BrLaw.Texto

/-!
# BrLaw.Historico: modelo temporal de vigência

Datas são números `aaaammdd` (ex.: `20251216`); `0` significa "não revogado".
Permite verificar se uma remissão já nasceu quebrada ou quebrou após a publicação,
com base temporal explícita (`BaseData`) e data de corte registrada (`dataCorte`).
-/
namespace BrLaw

/-- Data como `aaaammdd`. -/
abbrev Dia := Nat

/-- Base jurídica/documental usada para datar um evento temporal. -/
inductive BaseData where
  | sancaoCatalogo
  | publicacaoEvidenciada
  | vigenciaExpressa
  | desconhecida
deriving Repr, DecidableEq

/-- Tipo de evento histórico sobre uma norma ou dispositivo. -/
inductive TipoEventoHistorico where
  | revogacaoIntegral
  | revogacaoArtigo
  | emendaPreservaArtigo
deriving Repr, DecidableEq

/-- Evento datado emitido por uma norma sobre uma norma-alvo (integral ou artigo). -/
structure EventoDatado where
  emissorUrn : String
  alvoUrn : String
  artigo : Desig
  tipo : TipoEventoHistorico
  data : Dia
  baseData : BaseData
deriving Repr, DecidableEq

/-- Classificação temporal explícita de uma remissão até uma data de corte fixa. -/
inductive ResultadoTemporal where
  | vigente
  | jaQuebradaNaOrigem
  | quebrouEmVida
  | revogadaAposCorte
  | dataDesconhecida
  | semEvidenciaRevogacao
deriving Repr, DecidableEq

/-- Verifica se um `Dia` (`aaaammdd`) é positivo e existe no calendário gregoriano. -/
def dataValidaDia (d : Dia) : Bool :=
  if d < 10000101 then false
  else
    let ano := d / 10000
    let mes := (d / 100) % 100
    let dia := d % 100
    BrLaw.Texto.dataValida dia mes ano

structure ArtigoD where
  num : Desig
  revogadoEm : Dia
  paragrafosRevogados : List (Desig × Dia)
deriving Repr

structure NormaD where
  revogadaEm : Dia
  artigos : List ArtigoD
deriving Repr

structure RemissaoD where
  id : Nat
  artigo : Desig
  paragrafo : Desig
  dia : Dia
deriving Repr

inductive ResultadoD where
  | ok
  | normaJaRevogada
  | artigoJaRevogado
  | paragrafoJaRevogado
  | naoVerificavel
deriving Repr, DecidableEq

/-- Revogado até o dia `d` (inclusive). -/
def revogadoAte (revogacao dia : Dia) : Bool :=
  revogacao != 0 && revogacao ≤ dia

def buscarArtigoD : List ArtigoD → Desig → Option ArtigoD
  | [], _ => none
  | a :: t, x => if a.num == x then some a else buscarArtigoD t x

def buscarParagrafoD : List (Desig × Dia) → Desig → Dia
  | [], _ => 0
  | (p, d) :: t, x => if p == x then d else buscarParagrafoD t x

def avaliarEm (n : NormaD) (r : RemissaoD) : ResultadoD :=
  if revogadoAte n.revogadaEm r.dia then .normaJaRevogada else
  if r.artigo == 0 then .ok else
  match buscarArtigoD n.artigos r.artigo with
  | none => .naoVerificavel
  | some a =>
    if revogadoAte a.revogadoEm r.dia then .artigoJaRevogado
    else if r.paragrafo != 0 && revogadoAte (buscarParagrafoD a.paragrafosRevogados r.paragrafo) r.dia then
      .paragrafoJaRevogado
    else .ok

def nasceuQuebrada (n : NormaD) (r : RemissaoD) : Bool :=
  avaliarEm n r != .ok && avaliarEm n r != .naoVerificavel

def quebrouEmVida (n : NormaD) (r : RemissaoD) (fim : Dia) : Bool :=
  avaliarEm n r == .ok && nasceuQuebrada n { r with dia := fim }

private def menorDia : List Dia → Option Dia
  | [] => none
  | d :: rest =>
    match menorDia rest with
    | none => some d
    | some m => some (if d ≤ m then d else m)

private def eventoRevogacaoIntegralAplicavel (origemUrn alvoUrn : String) (e : EventoDatado) : Bool :=
  e.tipo == .revogacaoIntegral &&
  e.artigo == 0 &&
  e.alvoUrn == alvoUrn &&
  e.emissorUrn != origemUrn &&
  e.emissorUrn != alvoUrn

private def eventoRevogacaoArtigoAplicavel (origemUrn alvoUrn : String) (art : Desig) (e : EventoDatado) : Bool :=
  e.tipo == .revogacaoArtigo &&
  e.artigo == art &&
  art != 0 &&
  e.alvoUrn == alvoUrn &&
  e.emissorUrn != origemUrn &&
  e.emissorUrn != alvoUrn

/-- Avalia linha do tempo de revogação integral de `alvoUrn` para uma remissão de `origemUrn`
    datada de `dataOrigem`, sob data de corte fixa `dataCorte`.
    Independe de o artigo citado ter sido enumerado no texto do alvo. -/
def avaliarNormaIntegralEm
    (origemUrn alvoUrn : String)
    (dataOrigem dataCorte : Dia)
    (eventos : List EventoDatado) : ResultadoTemporal :=
  if origemUrn == alvoUrn then .vigente
  else if !dataValidaDia dataOrigem || !dataValidaDia dataCorte then .dataDesconhecida
  else
    let aplicaveis := eventos.filter (eventoRevogacaoIntegralAplicavel origemUrn alvoUrn)
    let datasValidas := aplicaveis.filterMap fun e =>
      if e.baseData != .desconhecida && dataValidaDia e.data then some e.data else none
    match menorDia datasValidas with
    | none =>
      if aplicaveis.isEmpty then .semEvidenciaRevogacao else .dataDesconhecida
    | some minRev =>
      if minRev > dataCorte then .revogadaAposCorte
      else if revogadoAte minRev dataOrigem then .jaQuebradaNaOrigem
      else .quebrouEmVida

/-- Avalia linha do tempo de revogação de artigo específico (`art`) em `alvoUrn`,
    exigindo baseline comprovado (`artigoExistiaNoAlvo = true`).
    Eventos `.emendaPreservaArtigo` preservam o artigo vigente. -/
def avaliarArtigoEm
    (origemUrn alvoUrn : String)
    (art : Desig)
    (artigoExistiaNoAlvo : Bool)
    (dataOrigem dataCorte : Dia)
    (eventos : List EventoDatado) : ResultadoTemporal :=
  if origemUrn == alvoUrn || art == 0 then .vigente
  else if !artigoExistiaNoAlvo then .semEvidenciaRevogacao
  else if !dataValidaDia dataOrigem || !dataValidaDia dataCorte then .dataDesconhecida
  else
    let aplicaveis := eventos.filter (eventoRevogacaoArtigoAplicavel origemUrn alvoUrn art)
    let datasValidas := aplicaveis.filterMap fun e =>
      if e.baseData != .desconhecida && dataValidaDia e.data then some e.data else none
    match menorDia datasValidas with
    | none =>
      if aplicaveis.isEmpty then .vigente else .dataDesconhecida
    | some minRev =>
      if minRev > dataCorte then .revogadaAposCorte
      else if revogadoAte minRev dataOrigem then .jaQuebradaNaOrigem
      else .quebrouEmVida

/-- Verifica revogação integral duplicada por dois emissores distintos em datas estritamente ordenadas.
    Rejeita mesmo emissor, mesmo dia, auto-revogação e datas desconhecidas/inválidas. -/
def revogacaoDuplicadaEventos (e1 e2 : EventoDatado) : Bool :=
  e1.tipo == .revogacaoIntegral &&
  e2.tipo == .revogacaoIntegral &&
  e1.artigo == 0 &&
  e2.artigo == 0 &&
  e1.alvoUrn == e2.alvoUrn &&
  e1.emissorUrn != e2.emissorUrn &&
  e1.emissorUrn != e1.alvoUrn &&
  e2.emissorUrn != e2.alvoUrn &&
  e1.baseData != .desconhecida &&
  e2.baseData != .desconhecida &&
  dataValidaDia e1.data &&
  dataValidaDia e2.data &&
  e1.data < e2.data

end BrLaw
