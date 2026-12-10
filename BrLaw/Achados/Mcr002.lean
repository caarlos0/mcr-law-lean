import BrLaw.Model
import BrLaw.Texto
import BrLaw.Historico
import BrLaw.Regras

/-!
# BrLaw.Achados.Mcr002

Arquivo gerado automaticamente por `scripts/gen_lean.py`.
Cada achado possui um teorema verificado pelo kernel (`decide +kernel`).
-/
namespace BrLaw.Achados.Mcr002

-- MCR-00081 | LO 4570/2013 | Remissão à norma revogada LO 3406/2002
def rem_norma_rev_00081_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00081 : BrLaw.avaliar rem_norma_rev_00081_alvo ⟨1, 300, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00082 | LO 4567/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130627)
theorem rev_gen_00082 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130627 = true := by decide +kernel

-- MCR-00083 | LO 4566/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130627)
theorem rev_gen_00083 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130627 = true := by decide +kernel

-- MCR-00084 | LO 4550/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130614)
theorem rev_gen_00084 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130614 = true := by decide +kernel

-- MCR-00085 | LO 4544/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130525)
theorem rev_gen_00085 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130525 = true := by decide +kernel

-- MCR-00086 | LO 4544/2013 | Remissão à norma revogada LO 2463/1991
def rem_norma_rev_00086_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00086 : BrLaw.avaliar rem_norma_rev_00086_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00087 | LO 4543/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130525)
theorem rev_gen_00087 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130525 = true := by decide +kernel

-- MCR-00088 | LO 4537/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130511)
theorem rev_gen_00088 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130511 = true := by decide +kernel

-- MCR-00089 | LO 4535/2013 | Remissão à norma revogada LO 3671/2006
def rem_norma_rev_00089_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00089 : BrLaw.avaliar rem_norma_rev_00089_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00090 | LO 4535/2013 | Remissão à norma revogada LO 3671/2006
def rem_norma_rev_00090_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00090 : BrLaw.avaliar rem_norma_rev_00090_alvo ⟨1, 100, 200, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00091 | LO 4529/2013 | Remissão à norma revogada LO 3469/2003
def rem_norma_rev_00091_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00091 : BrLaw.avaliar rem_norma_rev_00091_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00092 | LO 4529/2013 | Remissão à norma revogada LO 3460/2002
def rem_norma_rev_00092_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00092 : BrLaw.avaliar rem_norma_rev_00092_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00093 | LO 4522/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130208)
theorem rev_gen_00093 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130208 = true := by decide +kernel

-- MCR-00094 | LO 4507/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00094_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00094 : BrLaw.avaliar rem_norma_rev_00094_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00095 | LO 4506/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00095_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00095 : BrLaw.avaliar rem_norma_rev_00095_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00096 | LO 4498/2012 | Remissão à norma revogada LO 1443/1983
def rem_norma_rev_00096_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00096 : BrLaw.avaliar rem_norma_rev_00096_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00097 | LO 4484/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00097_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00097 : BrLaw.avaliar rem_norma_rev_00097_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00098 | LO 4483/2012 | Cláusula genérica de revogação vedada após LC 107/2001 (20120727)
theorem rev_gen_00098 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20120727 = true := by decide +kernel

-- MCR-00099 | LO 4480/2012 | Cláusula genérica de revogação vedada após LC 107/2001 (20120719)
theorem rev_gen_00099 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20120719 = true := by decide +kernel

-- MCR-00100 | LO 4477/2012 | Cláusula genérica de revogação vedada após LC 107/2001 (20120710)
theorem rev_gen_00100 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20120710 = true := by decide +kernel

-- MCR-00101 | LO 4465/2012 | Cláusula genérica de revogação vedada após LC 107/2001 (20120628)
theorem rev_gen_00101 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20120628 = true := by decide +kernel

-- MCR-00102 | LO 4446/2012 | Artigo duplicado: Art. 2
theorem dup_00102 : (BrLaw.duplicados [100, 200, 200, 300, 400, 500, 600, 700, 800]).contains 200 = true := by decide +kernel

-- MCR-00103 | LO 4440/2012 | Cláusula genérica de revogação vedada após LC 107/2001 (20120426)
theorem rev_gen_00103 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20120426 = true := by decide +kernel

-- MCR-00104 | LO 4438/2012 | Cláusula genérica de revogação vedada após LC 107/2001 (20120426)
theorem rev_gen_00104 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20120426 = true := by decide +kernel

-- MCR-00105 | LO 4437/2012 | Remissão à norma revogada LC 57/2008
def rem_norma_rev_00105_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00105 : BrLaw.avaliar rem_norma_rev_00105_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00106 | LO 4431/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00106_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00106 : BrLaw.avaliar rem_norma_rev_00106_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00107 | LO 4417/2012 | Artigo duplicado: Art. 5
theorem dup_00107 : (BrLaw.duplicados [100, 200, 300, 400, 500, 500, 600]).contains 500 = true := by decide +kernel

-- MCR-00108 | LO 4413/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00108_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00108 : BrLaw.avaliar rem_norma_rev_00108_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00109 | LO 4410/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00109_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00109 : BrLaw.avaliar rem_norma_rev_00109_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00110 | LO 4409/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00110_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00110 : BrLaw.avaliar rem_norma_rev_00110_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00111 | LO 4407/2012 | Cláusula genérica de revogação vedada após LC 107/2001 (20120302)
theorem rev_gen_00111 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20120302 = true := by decide +kernel

-- MCR-00112 | LO 4397/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00112_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00112 : BrLaw.avaliar rem_norma_rev_00112_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00113 | LO 4385/2011 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00113_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00113 : BrLaw.avaliar rem_norma_rev_00113_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00114 | LO 4368/2011 | Cláusula genérica de revogação vedada após LC 107/2001 (20111124)
theorem rev_gen_00114 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20111124 = true := by decide +kernel

-- MCR-00115 | LO 4366/2011 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00115_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00115 : BrLaw.avaliar rem_norma_rev_00115_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00116 | LO 4365/2011 | Cláusula genérica de revogação vedada após LC 107/2001 (20111020)
theorem rev_gen_00116 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20111020 = true := by decide +kernel

-- MCR-00117 | LO 4363/2011 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00117_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00117 : BrLaw.avaliar rem_norma_rev_00117_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00118 | LO 4351/2011 | Art. 22 declara Parágrafo único e parágrafo numerado (LC 95/1998, art. 10, II)
theorem par_conf_00118 : BrLaw.Regras.conflitoParagrafoUnico [1, 100, 200, 300, 400] = true := by decide +kernel

-- MCR-00119 | LO 4349/2011 | Remissão à norma revogada LO 3877/2008
def rem_norma_rev_00119_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00119 : BrLaw.avaliar rem_norma_rev_00119_alvo ⟨1, 200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00120 | LO 4344/2011 | Cláusula genérica de revogação vedada após LC 107/2001 (20110804)
theorem rev_gen_00120 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20110804 = true := by decide +kernel

-- MCR-00121 | LO 4341/2011 | Cláusula genérica de revogação vedada após LC 107/2001 (20110727)
theorem rev_gen_00121 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20110727 = true := by decide +kernel

-- MCR-00122 | LO 4336/2011 | Cláusula genérica de revogação vedada após LC 107/2001 (20110715)
theorem rev_gen_00122 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20110715 = true := by decide +kernel

-- MCR-00123 | LO 4330/2011 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00123_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00123 : BrLaw.avaliar rem_norma_rev_00123_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00124 | LO 4328/2011 | Cláusula genérica de revogação vedada após LC 107/2001 (20110614)
theorem rev_gen_00124 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20110614 = true := by decide +kernel

-- MCR-00125 | LO 4315/2011 | Cláusula genérica de revogação vedada após LC 107/2001 (20110517)
theorem rev_gen_00125 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20110517 = true := by decide +kernel

-- MCR-00126 | LO 4311/2011 | Art. 3 declara Parágrafo único e parágrafo numerado (LC 95/1998, art. 10, II)
theorem par_conf_00126 : BrLaw.Regras.conflitoParagrafoUnico [1, 100, 200, 300] = true := by decide +kernel

-- MCR-00127 | LO 3900/2008 | Cláusula genérica de revogação vedada após LC 107/2001 (20080529)
theorem rev_gen_00127 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20080529 = true := by decide +kernel

-- MCR-00128 | LO 3900/2008 | Remissão à norma revogada LO 4260/2010
def rem_norma_rev_00128_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00128 : BrLaw.avaliar rem_norma_rev_00128_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00129 | LO 3858/2008 | Cláusula genérica de revogação vedada após LC 107/2001 (20080228)
theorem rev_gen_00129 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20080228 = true := by decide +kernel

-- MCR-00130 | LO 3826/2007 | Remissão à norma revogada LO 4260/2010
def rem_norma_rev_00130_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00130 : BrLaw.avaliar rem_norma_rev_00130_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00131 | LO 3820/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20071123)
theorem rev_gen_00131 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20071123 = true := by decide +kernel

-- MCR-00132 | LO 3809/2007 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00132_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00132 : BrLaw.avaliar rem_norma_rev_00132_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00133 | LO 3805/2007 | Remissão à norma revogada LO 3428/2002
def rem_norma_rev_00133_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00133 : BrLaw.avaliar rem_norma_rev_00133_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00134 | LO 3798/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20071003)
theorem rev_gen_00134 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20071003 = true := by decide +kernel

-- MCR-00135 | LO 3793/2007 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00135_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00135 : BrLaw.avaliar rem_norma_rev_00135_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00136 | LO 3788/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20070921)
theorem rev_gen_00136 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20070921 = true := by decide +kernel

-- MCR-00137 | LO 3780/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20070831)
theorem rev_gen_00137 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20070831 = true := by decide +kernel

-- MCR-00138 | LO 3751/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20070419)
theorem rev_gen_00138 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20070419 = true := by decide +kernel

-- MCR-00139 | LO 3750/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20070419)
theorem rev_gen_00139 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20070419 = true := by decide +kernel

-- MCR-00140 | LO 3749/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20070419)
theorem rev_gen_00140 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20070419 = true := by decide +kernel

-- MCR-00141 | LO 3748/2007 | Remissão à norma revogada LO 3064/1996
def rem_norma_rev_00141_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00141 : BrLaw.avaliar rem_norma_rev_00141_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00142 | LO 3739/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20070316)
theorem rev_gen_00142 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20070316 = true := by decide +kernel

-- MCR-00143 | LO 3847/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20070215)
theorem rev_gen_00143 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20070215 = true := by decide +kernel

-- MCR-00144 | LO 3732/2007 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00144_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00144 : BrLaw.avaliar rem_norma_rev_00144_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00145 | LO 3730/2006 | Cláusula genérica de revogação vedada após LC 107/2001 (20061228)
theorem rev_gen_00145 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20061228 = true := by decide +kernel

-- MCR-00146 | LO 3726/2006 | Remissão à norma revogada LO 2439/1991
def rem_norma_rev_00146_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00146 : BrLaw.avaliar rem_norma_rev_00146_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00147 | LO 3706/2006 | Cláusula genérica de revogação vedada após LC 107/2001 (20061011)
theorem rev_gen_00147 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20061011 = true := by decide +kernel

-- MCR-00148 | LO 3685/2006 | Cláusula genérica de revogação vedada após LC 107/2001 (20060620)
theorem rev_gen_00148 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20060620 = true := by decide +kernel

-- MCR-00149 | LO 3679/2006 | Artigo duplicado: Art. 8
theorem dup_00149 : (BrLaw.duplicados [200, 300, 400, 600, 700, 800, 800]).contains 800 = true := by decide +kernel

-- MCR-00150 | LO 3675/2006 | Cláusula genérica de revogação vedada após LC 107/2001 (20060525)
theorem rev_gen_00150 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20060525 = true := by decide +kernel

-- MCR-00151 | LO 3674/2006 | Remissão à norma revogada LO 3166/1998
def rem_norma_rev_00151_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00151 : BrLaw.avaliar rem_norma_rev_00151_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00152 | LO 3672/2006 | Cláusula genérica de revogação vedada após LC 107/2001 (20060427)
theorem rev_gen_00152 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20060427 = true := by decide +kernel

-- MCR-00153 | LO 3661/2006 | Cláusula genérica de revogação vedada após LC 107/2001 (20060216)
theorem rev_gen_00153 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20060216 = true := by decide +kernel

-- MCR-00154 | LO 3658/2005 | Cláusula genérica de revogação vedada após LC 107/2001 (20051227)
theorem rev_gen_00154 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20051227 = true := by decide +kernel

-- MCR-00155 | LO 3657/2005 | Cláusula genérica de revogação vedada após LC 107/2001 (20051227)
theorem rev_gen_00155 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20051227 = true := by decide +kernel

-- MCR-00156 | LO 3644/2005 | Cláusula genérica de revogação vedada após LC 107/2001 (20051212)
theorem rev_gen_00156 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20051212 = true := by decide +kernel

-- MCR-00157 | LO 3638/2005 | Cláusula genérica de revogação vedada após LC 107/2001 (20050921)
theorem rev_gen_00157 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20050921 = true := by decide +kernel

-- MCR-00158 | LO 3637/2005 | Remissão à norma revogada LO 3191/1999
def rem_norma_rev_00158_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00158 : BrLaw.avaliar rem_norma_rev_00158_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00159 | LO 3636/2005 | Cláusula genérica de revogação vedada após LC 107/2001 (20050908)
theorem rev_gen_00159 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20050908 = true := by decide +kernel

-- MCR-00160 | LO 3634/2005 | Cláusula genérica de revogação vedada após LC 107/2001 (20050831)
theorem rev_gen_00160 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20050831 = true := by decide +kernel

end BrLaw.Achados.Mcr002
