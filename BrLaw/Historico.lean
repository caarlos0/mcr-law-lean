import BrLaw.Model

/-!
# BrLaw.Historico: modelo temporal de vigência

Datas são números `aaaammdd` (ex.: `20251216`); `0` significa "não revogado".
Permite verificar se uma remissão já nasceu quebrada ou quebrou após a publicação.
-/
namespace BrLaw

/-- Data como `aaaammdd`. -/
abbrev Dia := Nat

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

end BrLaw
