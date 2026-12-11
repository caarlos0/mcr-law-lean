/-!
# BrLaw: modelo formal da legislação brasileira (LC 95/1998)

Cada norma jurídica torna-se um valor Lean verificável pelo kernel (`decide +kernel`).

* Uma *designação* (`Desig`) é um `Nat`:
  - Artigos: `numero * 100 + sufixo`, onde `sufixo = 0` sem letra, `1` para `-A`, `2` para `-B`, ..., `26` para `-Z`.
    Exemplo: `Art. 14-A` = `1401`.
  - Parágrafos: `0` = não especificado (caput), `1` = `parágrafo único`, `numero * 100 + sufixo` para `§ nº`
    (exemplo: `§ 1º` = `100`, `§ 1º-A` = `101`).
  - Incisos: `0` = não especificado, `numero * 100 + sufixo` para algarismos romanos
    (exemplo: `I` = `100`, `II-A` = `201`).
  - Alíneas: `0` = não especificado, `letra * 100 + sufixo` para `a`..`z`
    (exemplo: `a)` = `100`, `b)` = `200`, `z)` = `2600`).
* Os artigos ficam em árvore binária de busca ordenada para consulta rápida no kernel.
-/
namespace BrLaw

/-- Designação codificada conforme LC 95/1998. -/
abbrev Desig := Nat

/-- Conjunto ordenado de designações em árvore binária de busca. -/
inductive DTree where
  | leaf
  | node (l : DTree) (k : Desig) (r : DTree)
deriving Repr

/-- Pertinência estruturalmente recursiva, computável pelo kernel. -/
def DTree.mem : DTree → Desig → Bool
  | .leaf, _ => false
  | .node l k r, x => if x < k then l.mem x else if k < x then r.mem x else true

/-- Um artigo de uma norma jurídica. -/
structure Artigo where
  num : Desig
  /-- `true` se o artigo foi expressamente revogado ou vetado/suprimido. -/
  revogado : Bool
  /-- `true` se os parágrafos foram extraídos com confiança suficiente para checagem. -/
  paragrafosEnumerados : Bool
  paragrafos : DTree
  paragrafosRevogados : DTree
  /-- `true` se os incisos foram extraídos com confiança suficiente para checagem. -/
  incisosEnumerados : Bool
  incisos : DTree
  incisosRevogados : DTree
deriving Repr

/-- Árvore binária de artigos ordenada por `Artigo.num`. -/
inductive ATree where
  | leaf
  | node (l : ATree) (a : Artigo) (r : ATree)
deriving Repr

def ATree.find : ATree → Desig → Option Artigo
  | .leaf, _ => none
  | .node l a r, x => if x < a.num then l.find x else if a.num < x then r.find x else some a

/-- Uma norma jurídica alvo de remissões (municipal, estadual ou federal). -/
structure Norma where
  /-- `true` se a norma foi integralmente revogada. -/
  revogada : Bool
  artigos : ATree
  /-- Artigos presentes apenas no texto original (renumerados ou removidos depois). -/
  somenteOriginal : DTree
  /-- Artigos presentes em anexos da norma. -/
  anexos : DTree
  /-- `false` se o texto oficial não pôde ser lido ou não possui estrutura articulada. -/
  verificavel : Bool
  /-- `true` se a norma possui anexos não analisados. -/
  anexosOpacos : Bool
deriving Repr

/-- Uma remissão a outra norma ou dispositivo (`0` = não especificado). -/
structure Remissao where
  id : Nat
  artigo : Desig
  paragrafo : Desig
  inciso : Desig
deriving Repr

/-- Resultado da verificação de uma remissão. -/
inductive Resultado where
  | ok
  | normaRevogada
  | artigoInexistente
  | artigoRevogado
  | paragrafoInexistente
  | paragrafoRevogado
  | incisoInexistente
  | incisoRevogado
  | naoVerificavel
deriving Repr, DecidableEq

/-- Regra central: toda remissão deve apontar para dispositivo existente e vigente. -/
def avaliar (n : Norma) (r : Remissao) : Resultado :=
  if n.revogada then .normaRevogada else
  if r.artigo == 0 then .ok else
  if !n.verificavel then .naoVerificavel else
  match n.artigos.find r.artigo with
  | none =>
    if n.somenteOriginal.mem r.artigo || n.anexos.mem r.artigo then .ok
    else if n.anexosOpacos then .naoVerificavel
    else .artigoInexistente
  | some a =>
    if a.revogado then .artigoRevogado
    else if r.paragrafo != 0 && a.paragrafosEnumerados then
      if a.paragrafosRevogados.mem r.paragrafo then .paragrafoRevogado
      else if !a.paragrafos.mem r.paragrafo then .paragrafoInexistente
      else if r.inciso != 0 && a.incisosEnumerados then
        if a.incisosRevogados.mem r.inciso then .incisoRevogado
        else if a.incisos.mem r.inciso then .ok
        else .incisoInexistente
      else .ok
    else if r.inciso != 0 && a.incisosEnumerados then
      if a.incisosRevogados.mem r.inciso then .incisoRevogado
      else if a.incisos.mem r.inciso then .ok
      else .incisoInexistente
    else .ok

/-- Remissões com falha. Lista vazia significa todas válidas. -/
def falhas (n : Norma) (rs : List Remissao) : List (Nat × Resultado) :=
  rs.filterMap fun r => match avaliar n r with
    | .ok => none
    | e => some (r.id, e)

/-! ## Numeração de artigos: duplicatas e saltos -/

/-- Designações que aparecem mais de uma vez na mesma norma. -/
def duplicados : List Desig → List Desig
  | [] => []
  | a :: t => if t.contains a then a :: duplicados t else duplicados t

/-- Salto de numeração: após `n`, aparece número base maior que `n + 1` (sufixos `-A`, `-B` não contam). -/
def saltos : List Desig → List (Desig × Desig)
  | a :: b :: t =>
    let na := a / 100
    let nb := b / 100
    if nb > na + 1 then (a, b) :: saltos (b :: t) else saltos (b :: t)
  | _ => []

/-- `true` se `dups` é não vazia e toda designação em `dups` ocorre mais de uma vez em `seq`. -/
def todosDuplicados (seq dups : List Desig) : Bool :=
  let rec apareceDuasVezes (alvo : Desig) (viuUm : Bool) : List Desig → Bool
    | [] => false
    | x :: xs =>
      if x == alvo then
        if viuUm then true else apareceDuasVezes alvo true xs
      else
        apareceDuasVezes alvo viuUm xs
  !dups.isEmpty && dups.all (fun d => apareceDuasVezes d false seq)

/-- `true` se `(anterior, posterior)` ocorre como salto consecutivo em `seq`. -/
def temSalto (seq : List Desig) (anterior posterior : Desig) : Bool :=
  (saltos seq).contains (anterior, posterior)

end BrLaw
