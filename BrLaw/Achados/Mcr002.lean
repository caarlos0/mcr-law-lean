import BrLaw.Model
import BrLaw.Texto
import BrLaw.Historico

/-!
# BrLaw.Achados.Mcr002

Arquivo gerado automaticamente por `scripts/gen_lean.py`.
Cada achado possui um teorema verificado pelo kernel (`decide +kernel`).
-/
namespace BrLaw.Achados.Mcr002

-- MCR-00081 | LO 4742/2015 | Palavra repetida: "ao ao"
theorem rep_00081 : BrLaw.Texto.palavrasRepetidas ["ao", "ao"] = [0] := by decide +kernel

-- MCR-00082 | LO 4742/2015 | Palavra repetida: "ao ao"
theorem rep_00082 : BrLaw.Texto.palavrasRepetidas ["ao", "ao"] = [0] := by decide +kernel

-- MCR-00083 | LO 4731/2015 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00083_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00083 : BrLaw.avaliar rem_norma_rev_00083_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00084 | LO 4730/2014 | Palavra repetida: "do do"
theorem rep_00084 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00085 | LO 4728/2014 | Palavra repetida: "do do"
theorem rep_00085 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00086 | LO 4713/2014 | Palavra repetida: "do do"
theorem rep_00086 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00087 | LO 4710/2014 | Artigo duplicado: Art. 2
theorem dup_00087 : (BrLaw.duplicados [1600, 200, 200, 200, 200, 200, 200, 200]).contains 200 = true := by decide +kernel

-- MCR-00088 | LO 4704/2014 | Palavra repetida: "da da"
theorem rep_00088 : BrLaw.Texto.palavrasRepetidas ["da", "da"] = [0] := by decide +kernel

-- MCR-00089 | LO 4699/2014 | Palavra repetida: "ienes ienes"
theorem rep_00089 : BrLaw.Texto.palavrasRepetidas ["ienes", "ienes"] = [0] := by decide +kernel

-- MCR-00090 | LO 4630/2013 | Palavra repetida: "do do"
theorem rep_00090 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00091 | LO 4593/2013 | Palavra repetida: "do do"
theorem rep_00091 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00092 | LO 4593/2013 | Palavra repetida: "na na"
theorem rep_00092 : BrLaw.Texto.palavrasRepetidas ["na", "na"] = [0] := by decide +kernel

-- MCR-00093 | LO 4570/2013 | Remissão à norma revogada LO 3406/2002
def rem_norma_rev_00093_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00093 : BrLaw.avaliar rem_norma_rev_00093_alvo ⟨1, 300, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00094 | LO 4570/2013 | Remissão à norma revogada LO 3406/2002
def rem_norma_rev_00094_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00094 : BrLaw.avaliar rem_norma_rev_00094_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00095 | LO 4556/2013 | Palavra repetida: "do do"
theorem rep_00095 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00096 | LO 4544/2013 | Remissão à norma revogada LO 2463/1991
def rem_norma_rev_00096_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00096 : BrLaw.avaliar rem_norma_rev_00096_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00097 | LO 4536/2013 | Palavra repetida: "do do"
theorem rep_00097 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00098 | LO 4535/2013 | Remissão à norma revogada LO 3671/2006
def rem_norma_rev_00098_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00098 : BrLaw.avaliar rem_norma_rev_00098_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00099 | LO 4535/2013 | Remissão à norma revogada LO 3671/2006
def rem_norma_rev_00099_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00099 : BrLaw.avaliar rem_norma_rev_00099_alvo ⟨1, 100, 200, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00100 | LO 4535/2013 | Remissão à norma revogada LO 3755/2007
def rem_norma_rev_00100_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00100 : BrLaw.avaliar rem_norma_rev_00100_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00101 | LO 4529/2013 | Remissão à norma revogada LO 3469/2003
def rem_norma_rev_00101_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00101 : BrLaw.avaliar rem_norma_rev_00101_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00102 | LO 4529/2013 | Remissão à norma revogada LO 3460/2002
def rem_norma_rev_00102_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00102 : BrLaw.avaliar rem_norma_rev_00102_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00103 | LO 4528/2013 | Remissão à norma revogada LO 3039/1996
def rem_norma_rev_00103_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00103 : BrLaw.avaliar rem_norma_rev_00103_alvo ⟨1, 100, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00104 | LO 4507/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00104_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00104 : BrLaw.avaliar rem_norma_rev_00104_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00105 | LO 4506/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00105_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00105 : BrLaw.avaliar rem_norma_rev_00105_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00106 | LO 4498/2012 | Remissão à norma revogada LO 1443/1983
def rem_norma_rev_00106_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00106 : BrLaw.avaliar rem_norma_rev_00106_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00107 | LO 4484/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00107_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00107 : BrLaw.avaliar rem_norma_rev_00107_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00108 | LO 4453/2012 | Artigo duplicado: Art. 2
theorem dup_00108 : (BrLaw.duplicados [100, 200, 200, 400]).contains 200 = true := by decide +kernel

-- MCR-00109 | LO 4446/2012 | Artigo duplicado: Art. 2
theorem dup_00109 : (BrLaw.duplicados [100, 200, 200, 300, 400, 500, 600, 700, 800]).contains 200 = true := by decide +kernel

-- MCR-00110 | LO 4446/2012 | Remissão à norma revogada LO 4260/2010
def rem_norma_rev_00110_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00110 : BrLaw.avaliar rem_norma_rev_00110_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00111 | LO 4437/2012 | Remissão à norma revogada LC 57/2008
def rem_norma_rev_00111_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00111 : BrLaw.avaliar rem_norma_rev_00111_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00112 | LO 4433/2012 | Palavra repetida: "de de"
theorem rep_00112 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00113 | LO 4431/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00113_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00113 : BrLaw.avaliar rem_norma_rev_00113_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00114 | LO 4421/2012 | Artigo duplicado: Art. 2
theorem dup_00114 : (BrLaw.duplicados [100, 200, 200]).contains 200 = true := by decide +kernel

-- MCR-00115 | LO 4417/2012 | Artigo duplicado: Art. 5
theorem dup_00115 : (BrLaw.duplicados [100, 200, 300, 400, 500, 500, 600]).contains 500 = true := by decide +kernel

-- MCR-00116 | LO 4413/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00116_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00116 : BrLaw.avaliar rem_norma_rev_00116_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00117 | LO 4410/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00117_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00117 : BrLaw.avaliar rem_norma_rev_00117_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00118 | LO 4409/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00118_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00118 : BrLaw.avaliar rem_norma_rev_00118_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00119 | LO 4402/2012 | Artigo duplicado: Art. 2
theorem dup_00119 : (BrLaw.duplicados [100, 200, 300, 200]).contains 200 = true := by decide +kernel

-- MCR-00120 | LO 4397/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00120_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00120 : BrLaw.avaliar rem_norma_rev_00120_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00121 | LO 4385/2011 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00121_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00121 : BrLaw.avaliar rem_norma_rev_00121_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00122 | LO 4366/2011 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00122_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00122 : BrLaw.avaliar rem_norma_rev_00122_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00123 | LO 4363/2011 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00123_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00123 : BrLaw.avaliar rem_norma_rev_00123_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00124 | LO 4349/2011 | Remissão à norma revogada LO 3877/2008
def rem_norma_rev_00124_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00124 : BrLaw.avaliar rem_norma_rev_00124_alvo ⟨1, 200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00125 | LO 4330/2011 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00125_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00125 : BrLaw.avaliar rem_norma_rev_00125_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00126 | LO 3927/2008 | Artigo duplicado: Art. 8
theorem dup_00126 : (BrLaw.duplicados [115, 200, 300, 400, 601, 800, 9200, 1100, 1400, 1500, 1600, 1700, 800, 1800, 1900, 2000, 2200, 2300, 2400, 2500, 2700, 2800, 2900, 3100, 3200, 3300, 3400, 3500, 3700, 3900, 4000, 4100, 4200]).contains 800 = true := by decide +kernel

-- MCR-00127 | LO 3900/2008 | Remissão à norma revogada LO 4260/2010
def rem_norma_rev_00127_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00127 : BrLaw.avaliar rem_norma_rev_00127_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00128 | LO 3852/2008 | Palavra repetida: "da da"
theorem rep_00128 : BrLaw.Texto.palavrasRepetidas ["da", "da"] = [0] := by decide +kernel

-- MCR-00129 | LO 3826/2007 | Artigo duplicado: Art. 1
theorem dup_00129 : (BrLaw.duplicados [100, 100]).contains 100 = true := by decide +kernel

-- MCR-00130 | LO 3815/2007 | Palavra repetida: "rena rena"
theorem rep_00130 : BrLaw.Texto.palavrasRepetidas ["rena", "rena"] = [0] := by decide +kernel

-- MCR-00131 | LO 3809/2007 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00131_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00131 : BrLaw.avaliar rem_norma_rev_00131_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00132 | LO 3805/2007 | Remissão à norma revogada LO 3428/2002
def rem_norma_rev_00132_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00132 : BrLaw.avaliar rem_norma_rev_00132_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00133 | LO 3793/2007 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00133_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00133 : BrLaw.avaliar rem_norma_rev_00133_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00134 | LO 3777/2007 | Palavra repetida: "do do"
theorem rep_00134 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00135 | LO 3775/2007 | Palavra repetida: "do do"
theorem rep_00135 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00136 | LO 3773/2007 | Palavra repetida: "do do"
theorem rep_00136 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00137 | LO 3771/2007 | Palavra repetida: "do do"
theorem rep_00137 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00138 | LO 3770/2007 | Palavra repetida: "do do"
theorem rep_00138 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00139 | LO 3769/2007 | Palavra repetida: "erre erre"
theorem rep_00139 : BrLaw.Texto.palavrasRepetidas ["erre", "erre"] = [0] := by decide +kernel

-- MCR-00140 | LO 3761/2007 | Palavra repetida: "do do"
theorem rep_00140 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00141 | LO 3758/2007 | Palavra repetida: "do do"
theorem rep_00141 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00142 | LO 3748/2007 | Remissão à norma revogada LO 3064/1996
def rem_norma_rev_00142_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00142 : BrLaw.avaliar rem_norma_rev_00142_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00143 | LO 3735/2007 | Palavra repetida: "do do"
theorem rep_00143 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00144 | LO 3732/2007 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00144_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00144 : BrLaw.avaliar rem_norma_rev_00144_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00145 | LO 3729/2006 | Palavra repetida: "do do"
theorem rep_00145 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00146 | LO 3726/2006 | Remissão à norma revogada LO 2439/1991
def rem_norma_rev_00146_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00146 : BrLaw.avaliar rem_norma_rev_00146_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00147 | LO 3681/2006 | Remissão à norma revogada LO 3577/2004
def rem_norma_rev_00147_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00147 : BrLaw.avaliar rem_norma_rev_00147_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00148 | LO 3679/2006 | Artigo duplicado: Art. 8
theorem dup_00148 : (BrLaw.duplicados [200, 300, 400, 600, 700, 800, 800]).contains 800 = true := by decide +kernel

-- MCR-00149 | LO 3674/2006 | Remissão à norma revogada LO 3166/1998
def rem_norma_rev_00149_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00149 : BrLaw.avaliar rem_norma_rev_00149_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00150 | LO 3637/2005 | Remissão à norma revogada LO 3191/1999
def rem_norma_rev_00150_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00150 : BrLaw.avaliar rem_norma_rev_00150_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00151 | LO 3631/2005 | Remissão à norma revogada LO 3528/2004
def rem_norma_rev_00151_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00151 : BrLaw.avaliar rem_norma_rev_00151_alvo ⟨1, 100, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00152 | LO 3630/2005 | Artigo duplicado: Art. 8
theorem dup_00152 : (BrLaw.duplicados [115, 200, 300, 400, 601, 800, 900, 1000, 1200, 1300, 1400, 1500, 800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2700, 2800, 2900, 3001, 3200, 3515, 3600, 3800, 4000, 4100, 4300]).contains 800 = true := by decide +kernel

-- MCR-00153 | LO 3628/2005 | Remissão à norma revogada LO 3304/2001
def rem_norma_rev_00153_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00153 : BrLaw.avaliar rem_norma_rev_00153_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00154 | LO 3622/2005 | Art. 5 não encontrado em LO 3259/2000
def rem_art_inex_00154_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node .leaf { num := 200, revogado := false, paragrafosEnumerados := true, paragrafos := (.node .leaf 1 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00154 : BrLaw.avaliar rem_art_inex_00154_alvo ⟨1, 500, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00155 | LO 3614/2005 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00155_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00155 : BrLaw.avaliar rem_norma_rev_00155_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00156 | LO 3593/2005 | Remissão à norma revogada LO 3395/2002
def rem_norma_rev_00156_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00156 : BrLaw.avaliar rem_norma_rev_00156_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00157 | LO 3588/2005 | Artigo duplicado: Art. 4
theorem dup_00157 : (BrLaw.duplicados [100, 200, 400, 400]).contains 400 = true := by decide +kernel

-- MCR-00158 | LO 3582/2004 | Palavra repetida: "de de"
theorem rep_00158 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00159 | LO 3576/2004 | Remissão à norma revogada LO 3528/2004
def rem_norma_rev_00159_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00159 : BrLaw.avaliar rem_norma_rev_00159_alvo ⟨1, 100, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00160 | LO 3562/2004 | Artigo duplicado: Art. 2
theorem dup_00160 : (BrLaw.duplicados [115, 200, 300, 400, 200, 500, 601, 701, 800, 900, 1000, 1200, 1300, 1400, 1500, 1600, 1700, 1900, 2000, 2100, 2200, 2300, 2400, 2600, 2700, 2800, 2900, 3000, 3100, 3200, 3300, 3400, 3500, 3600, 3700, 3800, 3900, 4000, 4200, 4400]).contains 200 = true := by decide +kernel

end BrLaw.Achados.Mcr002
