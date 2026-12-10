import BrLaw.Model
import BrLaw.Texto
import BrLaw.Historico

/-!
# BrLaw.Achados.Mcr002

Arquivo gerado automaticamente por `scripts/gen_lean.py`.
Cada achado possui um teorema verificado pelo kernel (`decide +kernel`).
-/
namespace BrLaw.Achados.Mcr002

-- MCR-00081 | LO 3805/2007 | Remissão à norma revogada LO 3428/2002
def rem_norma_rev_00081_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00081 : BrLaw.avaliar rem_norma_rev_00081_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00082 | LO 3793/2007 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00082_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00082 : BrLaw.avaliar rem_norma_rev_00082_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00083 | LO 3748/2007 | Remissão à norma revogada LO 3064/1996
def rem_norma_rev_00083_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00083 : BrLaw.avaliar rem_norma_rev_00083_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00084 | LO 3732/2007 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00084_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00084 : BrLaw.avaliar rem_norma_rev_00084_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00085 | LO 3726/2006 | Remissão à norma revogada LO 2439/1991
def rem_norma_rev_00085_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00085 : BrLaw.avaliar rem_norma_rev_00085_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00086 | LO 3720/2006 | Art. 3 não encontrado em LO 3586/2004
def rem_art_inex_00086_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node .leaf { num := 100, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node .leaf { num := 500, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00086 : BrLaw.avaliar rem_art_inex_00086_alvo ⟨1, 300, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00087 | LO 3681/2006 | Remissão à norma revogada LO 3577/2004
def rem_norma_rev_00087_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00087 : BrLaw.avaliar rem_norma_rev_00087_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00088 | LO 3674/2006 | Remissão à norma revogada LO 3166/1998
def rem_norma_rev_00088_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00088 : BrLaw.avaliar rem_norma_rev_00088_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00089 | LO 3671/2006 | Remissão à norma revogada LO 3755/2007
def rem_norma_rev_00089_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00089 : BrLaw.avaliar rem_norma_rev_00089_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00090 | LO 3637/2005 | Remissão à norma revogada LO 3191/1999
def rem_norma_rev_00090_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00090 : BrLaw.avaliar rem_norma_rev_00090_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00091 | LO 3631/2005 | Remissão à norma revogada LO 3528/2004
def rem_norma_rev_00091_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00091 : BrLaw.avaliar rem_norma_rev_00091_alvo ⟨1, 100, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00092 | LO 3628/2005 | Remissão à norma revogada LO 3304/2001
def rem_norma_rev_00092_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00092 : BrLaw.avaliar rem_norma_rev_00092_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00093 | LO 3614/2005 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00093_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00093 : BrLaw.avaliar rem_norma_rev_00093_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00094 | LO 3576/2004 | Remissão à norma revogada LO 3528/2004
def rem_norma_rev_00094_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00094 : BrLaw.avaliar rem_norma_rev_00094_alvo ⟨1, 100, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00095 | LO 3544/2004 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00095_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00095 : BrLaw.avaliar rem_norma_rev_00095_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00096 | LO 3520/2003 | Remissão à norma revogada LO 3216/1999
def rem_norma_rev_00096_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00096 : BrLaw.avaliar rem_norma_rev_00096_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00097 | LO 3520/2003 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00097_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00097 : BrLaw.avaliar rem_norma_rev_00097_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00098 | LO 3461/2002 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00098_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00098 : BrLaw.avaliar rem_norma_rev_00098_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00099 | LO 3427/2002 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00099_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00099 : BrLaw.avaliar rem_norma_rev_00099_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00100 | LO 3419/2002 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00100_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00100 : BrLaw.avaliar rem_norma_rev_00100_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00101 | LO 3382/2002 | Art. 3 não encontrado em LO 3375/2001
def rem_art_inex_00101_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node (.node .leaf { num := 100, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 200, revogado := false, paragrafosEnumerados := true, paragrafos := (.node .leaf 1 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node .leaf { num := 500, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00101 : BrLaw.avaliar rem_art_inex_00101_alvo ⟨1, 300, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00102 | LO 3372/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00102_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00102 : BrLaw.avaliar rem_norma_rev_00102_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00103 | LO 3370/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00103_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00103 : BrLaw.avaliar rem_norma_rev_00103_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00104 | LO 3359/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00104_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00104 : BrLaw.avaliar rem_norma_rev_00104_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00105 | LO 3358/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00105_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00105 : BrLaw.avaliar rem_norma_rev_00105_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00106 | LO 3340/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00106_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00106 : BrLaw.avaliar rem_norma_rev_00106_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00107 | LO 3338/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00107_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00107 : BrLaw.avaliar rem_norma_rev_00107_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00108 | LO 3321/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00108_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00108 : BrLaw.avaliar rem_norma_rev_00108_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00109 | LO 3316/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00109_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00109 : BrLaw.avaliar rem_norma_rev_00109_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00110 | LO 3315/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00110_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00110 : BrLaw.avaliar rem_norma_rev_00110_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00111 | LO 3314/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00111_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00111 : BrLaw.avaliar rem_norma_rev_00111_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00112 | LO 3313/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00112_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00112 : BrLaw.avaliar rem_norma_rev_00112_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00113 | LO 3312/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00113_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00113 : BrLaw.avaliar rem_norma_rev_00113_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00114 | LO 3223/1999 | Remissão à norma revogada LO 3577/2004
def rem_norma_rev_00114_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00114 : BrLaw.avaliar rem_norma_rev_00114_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00115 | LO 3215/1999 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00115_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00115 : BrLaw.avaliar rem_norma_rev_00115_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00116 | LO 3197/1999 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00116_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00116 : BrLaw.avaliar rem_norma_rev_00116_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00117 | LO 3124/1997 | Art. 3 não encontrado em LO 2939/1994
def rem_art_inex_00117_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node (.node .leaf { num := 200, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 500, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node .leaf { num := 600, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 700, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00117 : BrLaw.avaliar rem_art_inex_00117_alvo ⟨1, 300, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00118 | LO 3063/1996 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00118_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00118 : BrLaw.avaliar rem_norma_rev_00118_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00119 | LO 3056/1996 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00119_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00119 : BrLaw.avaliar rem_norma_rev_00119_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00120 | LO 3051/1996 | Remissão à norma revogada LO 2621/1992
def rem_norma_rev_00120_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00120 : BrLaw.avaliar rem_norma_rev_00120_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00121 | LO 3040/1996 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00121_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00121 : BrLaw.avaliar rem_norma_rev_00121_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00122 | LO 3025/1996 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00122_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00122 : BrLaw.avaliar rem_norma_rev_00122_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00123 | LO 3010/1995 | Art. 1 não encontrado em LO 2980/1995
def rem_art_inex_00123_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node (.node .leaf { num := 300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 500, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node .leaf { num := 600, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 700, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00123 : BrLaw.avaliar rem_art_inex_00123_alvo ⟨1, 100, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00124 | LO 2999/1995 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00124_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00124 : BrLaw.avaliar rem_norma_rev_00124_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00125 | LO 2981/1995 | Artigo duplicado: Art. 24, Art. 25
theorem dup_00125 : (BrLaw.duplicados [300, 500, 600, 800, 900, 1000, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2400, 2400, 2500, 2500, 2600, 2700, 2800, 2900, 3000, 3100, 3200, 3300, 3500, 3700, 3800, 3900]).contains 2400 = true := by decide +kernel

-- MCR-00126 | LO 2939/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00126_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00126 : BrLaw.avaliar rem_norma_rev_00126_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00127 | LO 2937/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00127_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00127 : BrLaw.avaliar rem_norma_rev_00127_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00128 | LO 2934/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00128_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00128 : BrLaw.avaliar rem_norma_rev_00128_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00129 | LO 2931/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00129_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00129 : BrLaw.avaliar rem_norma_rev_00129_alvo ⟨1, 3900, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00130 | LO 2922/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00130_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00130 : BrLaw.avaliar rem_norma_rev_00130_alvo ⟨1, 3800, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00131 | LO 2921/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00131_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00131 : BrLaw.avaliar rem_norma_rev_00131_alvo ⟨1, 3900, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00132 | LO 2917/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00132_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00132 : BrLaw.avaliar rem_norma_rev_00132_alvo ⟨1, 3800, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00133 | LO 2915/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00133_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00133 : BrLaw.avaliar rem_norma_rev_00133_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00134 | LO 2907/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00134_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00134 : BrLaw.avaliar rem_norma_rev_00134_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00135 | LO 2891/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00135_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00135 : BrLaw.avaliar rem_norma_rev_00135_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00136 | LO 2882/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00136_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00136 : BrLaw.avaliar rem_norma_rev_00136_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00137 | LO 2868/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00137_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00137 : BrLaw.avaliar rem_norma_rev_00137_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00138 | LO 2859/1993 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00138_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00138 : BrLaw.avaliar rem_norma_rev_00138_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00139 | LO 2808/1993 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00139_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00139 : BrLaw.avaliar rem_norma_rev_00139_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00140 | LO 2667/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00140_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00140 : BrLaw.avaliar rem_norma_rev_00140_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00141 | LO 2661/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00141_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00141 : BrLaw.avaliar rem_norma_rev_00141_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00142 | LO 2655/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00142_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00142 : BrLaw.avaliar rem_norma_rev_00142_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00143 | LO 2635/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00143_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00143 : BrLaw.avaliar rem_norma_rev_00143_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00144 | LO 2628/1992 | Artigo duplicado: Art. 68, Art. 128, Art. 135, Art. 145
theorem dup_00144 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2600, 2700, 2800, 2900, 3000, 3100, 3200, 3300, 3400, 3500, 3600, 3700, 3800, 3900, 4000, 4100, 4200, 4300, 4400, 4500, 4600, 4700, 4800, 4900, 5000, 5100, 5200, 5300, 5400, 5500, 5600, 5700, 5800, 5900, 6000, 6100, 6200, 6300, 6400, 6500, 6800, 6700, 6800, 6900, 7000, 7100, 7200, 7300, 7400, 7500, 7700, 7800, 7900, 8000, 8100, 8200, 8300, 8400, 8500, 8600, 8700, 8800, 8900, 9000, 9100, 9200, 9300, 9400, 9500, 9600, 9700, 9800, 9900, 10000, 10100, 10200, 10300, 10400, 10500, 10600, 10700, 10800, 10900, 11000, 11100, 11200, 11300, 11400, 11500, 11600, 11700, 11800, 11900, 12000, 12100, 12200, 12300, 12400, 12500, 12800, 12700, 12800, 12900, 13000, 13100, 13500, 13300, 13400, 13500, 13600, 13700, 13800, 13900, 14000, 14100, 14500, 14300, 14400, 14500, 14600, 14700, 14800, 14900, 15000, 15100, 15200, 15300, 15400, 15500, 15600, 15700, 15800, 15900, 16000, 16100, 16200, 16300, 16400, 16500, 16600, 16700, 16800]).contains 6800 = true := by decide +kernel

-- MCR-00145 | LO 2609/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00145_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00145 : BrLaw.avaliar rem_norma_rev_00145_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00146 | LO 2601/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00146_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00146 : BrLaw.avaliar rem_norma_rev_00146_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00147 | LO 2599/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00147_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00147 : BrLaw.avaliar rem_norma_rev_00147_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00148 | LO 2593/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00148_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00148 : BrLaw.avaliar rem_norma_rev_00148_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00149 | LO 2585/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00149_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00149 : BrLaw.avaliar rem_norma_rev_00149_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00150 | LO 2562/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00150_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00150 : BrLaw.avaliar rem_norma_rev_00150_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00151 | LO 2559/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00151_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00151 : BrLaw.avaliar rem_norma_rev_00151_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00152 | LO 2523/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00152_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00152 : BrLaw.avaliar rem_norma_rev_00152_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00153 | LO 2507/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00153_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00153 : BrLaw.avaliar rem_norma_rev_00153_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00154 | LO 2506/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00154_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00154 : BrLaw.avaliar rem_norma_rev_00154_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00155 | LO 2497/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00155_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00155 : BrLaw.avaliar rem_norma_rev_00155_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00156 | LO 2415/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00156_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00156 : BrLaw.avaliar rem_norma_rev_00156_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00157 | LO 2391/1990 | Artigo duplicado: Art. 7, Art. 8, Art. 9
theorem dup_00157 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 700, 700, 800, 800, 900, 900, 1000]).contains 700 = true := by decide +kernel

-- MCR-00158 | LO 2314/1990 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00158_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00158 : BrLaw.avaliar rem_norma_rev_00158_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00159 | LO 2217/1989 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00159_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00159 : BrLaw.avaliar rem_norma_rev_00159_alvo ⟨1, 6200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00160 | LO 2206/1990 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00160_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00160 : BrLaw.avaliar rem_norma_rev_00160_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

end BrLaw.Achados.Mcr002
