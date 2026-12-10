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

-- MCR-00081 | LO 4737/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20150312)
theorem rev_gen_00081 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20150312 = true := by decide +kernel

-- MCR-00082 | LO 4731/2015 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00082_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00082 : BrLaw.avaliar rem_norma_rev_00082_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00083 | LO 4727/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20141218)
theorem rev_gen_00083 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20141218 = true := by decide +kernel

-- MCR-00084 | LO 4726/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20141218)
theorem rev_gen_00084 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20141218 = true := by decide +kernel

-- MCR-00085 | LO 4718/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20141203)
theorem rev_gen_00085 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20141203 = true := by decide +kernel

-- MCR-00086 | LO 4714/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20141120)
theorem rev_gen_00086 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20141120 = true := by decide +kernel

-- MCR-00087 | LO 4677/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20140702)
theorem rev_gen_00087 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20140702 = true := by decide +kernel

-- MCR-00088 | LO 4675/2014 | Publicação (20140621) anterior à sanção (20140627)
theorem pub_ant_00088 : BrLaw.Regras.publicacaoAnteriorSancao 20140627 20140621 = true := by decide +kernel

-- MCR-00089 | LO 4674/2014 | Publicação (20140621) anterior à sanção (20140627)
theorem pub_ant_00089 : BrLaw.Regras.publicacaoAnteriorSancao 20140627 20140621 = true := by decide +kernel

-- MCR-00090 | LO 4673/2014 | Publicação (20140621) anterior à sanção (20140627)
theorem pub_ant_00090 : BrLaw.Regras.publicacaoAnteriorSancao 20140627 20140621 = true := by decide +kernel

-- MCR-00091 | LO 4671/2014 | Publicação (20140617) anterior à sanção (20140618)
theorem pub_ant_00091 : BrLaw.Regras.publicacaoAnteriorSancao 20140618 20140617 = true := by decide +kernel

-- MCR-00092 | LO 4667/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20140603)
theorem rev_gen_00092 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20140603 = true := by decide +kernel

-- MCR-00093 | LO 4663/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20140508)
theorem rev_gen_00093 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20140508 = true := by decide +kernel

-- MCR-00094 | LO 4653/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20140505)
theorem rev_gen_00094 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20140505 = true := by decide +kernel

-- MCR-00095 | LO 4624/2014 | Publicação (20131220) anterior à sanção (20140119)
theorem pub_ant_00095 : BrLaw.Regras.publicacaoAnteriorSancao 20140119 20131220 = true := by decide +kernel

-- MCR-00096 | LO 4630/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20131219)
theorem rev_gen_00096 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20131219 = true := by decide +kernel

-- MCR-00097 | LO 4623/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20131218)
theorem rev_gen_00097 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20131218 = true := by decide +kernel

-- MCR-00098 | LO 4599/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20131016)
theorem rev_gen_00098 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20131016 = true := by decide +kernel

-- MCR-00099 | LO 4570/2013 | Remissão à norma revogada LO 3406/2002
def rem_norma_rev_00099_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00099 : BrLaw.avaliar rem_norma_rev_00099_alvo ⟨1, 300, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00100 | LO 4567/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130627)
theorem rev_gen_00100 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130627 = true := by decide +kernel

-- MCR-00101 | LO 4566/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130627)
theorem rev_gen_00101 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130627 = true := by decide +kernel

-- MCR-00102 | LO 4550/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130614)
theorem rev_gen_00102 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130614 = true := by decide +kernel

-- MCR-00103 | LO 4544/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130525)
theorem rev_gen_00103 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130525 = true := by decide +kernel

-- MCR-00104 | LO 4544/2013 | Remissão à norma revogada LO 2463/1991
def rem_norma_rev_00104_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00104 : BrLaw.avaliar rem_norma_rev_00104_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00105 | LO 4543/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130525)
theorem rev_gen_00105 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130525 = true := by decide +kernel

-- MCR-00106 | LO 4537/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130511)
theorem rev_gen_00106 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130511 = true := by decide +kernel

-- MCR-00107 | LO 4535/2013 | Remissão à norma revogada LO 3671/2006
def rem_norma_rev_00107_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00107 : BrLaw.avaliar rem_norma_rev_00107_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00108 | LO 4535/2013 | Remissão à norma revogada LO 3671/2006
def rem_norma_rev_00108_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00108 : BrLaw.avaliar rem_norma_rev_00108_alvo ⟨1, 100, 200, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00109 | LO 4529/2013 | Remissão à norma revogada LO 3469/2003
def rem_norma_rev_00109_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00109 : BrLaw.avaliar rem_norma_rev_00109_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00110 | LO 4529/2013 | Remissão à norma revogada LO 3460/2002
def rem_norma_rev_00110_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00110 : BrLaw.avaliar rem_norma_rev_00110_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00111 | LO 4522/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130208)
theorem rev_gen_00111 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130208 = true := by decide +kernel

-- MCR-00112 | LO 4507/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00112_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00112 : BrLaw.avaliar rem_norma_rev_00112_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00113 | LO 4506/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00113_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00113 : BrLaw.avaliar rem_norma_rev_00113_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00114 | LO 4498/2012 | Remissão à norma revogada LO 1443/1983
def rem_norma_rev_00114_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00114 : BrLaw.avaliar rem_norma_rev_00114_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00115 | LO 4484/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00115_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00115 : BrLaw.avaliar rem_norma_rev_00115_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00116 | LO 4483/2012 | Cláusula genérica de revogação vedada após LC 107/2001 (20120727)
theorem rev_gen_00116 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20120727 = true := by decide +kernel

-- MCR-00117 | LO 4480/2012 | Cláusula genérica de revogação vedada após LC 107/2001 (20120719)
theorem rev_gen_00117 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20120719 = true := by decide +kernel

-- MCR-00118 | LO 4477/2012 | Cláusula genérica de revogação vedada após LC 107/2001 (20120710)
theorem rev_gen_00118 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20120710 = true := by decide +kernel

-- MCR-00119 | LO 4468/2012 | Artigo duplicado: Art. 1
theorem dup_00119 : (BrLaw.duplicados [100, 200, 300, 500, 700, 800, 100, 1200, 1300, 1400, 1500, 1600, 1700, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 3000, 3100, 3200, 3300, 3400, 3600, 3700, 3800, 3900, 4000, 4100, 4200, 4300, 4400, 4500, 4600, 4800, 4900, 5200, 5300, 5400, 5500, 5600, 5700, 5800, 6000, 6300, 6400, 6600, 6800, 6900, 7100, 7200, 7300, 7400, 7500, 7700]).contains 100 = true := by decide +kernel

-- MCR-00120 | LO 4465/2012 | Cláusula genérica de revogação vedada após LC 107/2001 (20120628)
theorem rev_gen_00120 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20120628 = true := by decide +kernel

-- MCR-00121 | LO 4446/2012 | Artigo duplicado: Art. 2
theorem dup_00121 : (BrLaw.duplicados [100, 200, 200, 300, 400, 500, 600, 700, 800]).contains 200 = true := by decide +kernel

-- MCR-00122 | LO 4440/2012 | Cláusula genérica de revogação vedada após LC 107/2001 (20120426)
theorem rev_gen_00122 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20120426 = true := by decide +kernel

-- MCR-00123 | LO 4438/2012 | Cláusula genérica de revogação vedada após LC 107/2001 (20120426)
theorem rev_gen_00123 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20120426 = true := by decide +kernel

-- MCR-00124 | LO 4437/2012 | Remissão à norma revogada LC 57/2008
def rem_norma_rev_00124_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00124 : BrLaw.avaliar rem_norma_rev_00124_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00125 | LO 4431/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00125_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00125 : BrLaw.avaliar rem_norma_rev_00125_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00126 | LO 4421/2012 | Artigo duplicado: Art. 2
theorem dup_00126 : (BrLaw.duplicados [100, 200, 200]).contains 200 = true := by decide +kernel

-- MCR-00127 | LO 4417/2012 | Artigo duplicado: Art. 5
theorem dup_00127 : (BrLaw.duplicados [100, 200, 300, 400, 500, 500, 600]).contains 500 = true := by decide +kernel

-- MCR-00128 | LO 4413/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00128_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00128 : BrLaw.avaliar rem_norma_rev_00128_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00129 | LO 4410/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00129_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00129 : BrLaw.avaliar rem_norma_rev_00129_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00130 | LO 4409/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00130_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00130 : BrLaw.avaliar rem_norma_rev_00130_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00131 | LO 4407/2012 | Cláusula genérica de revogação vedada após LC 107/2001 (20120302)
theorem rev_gen_00131 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20120302 = true := by decide +kernel

-- MCR-00132 | LO 4402/2012 | Artigo duplicado: Art. 2
theorem dup_00132 : (BrLaw.duplicados [100, 200, 300, 200]).contains 200 = true := by decide +kernel

-- MCR-00133 | LO 4397/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00133_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00133 : BrLaw.avaliar rem_norma_rev_00133_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00134 | LO 4385/2011 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00134_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00134 : BrLaw.avaliar rem_norma_rev_00134_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00135 | LO 4368/2011 | Cláusula genérica de revogação vedada após LC 107/2001 (20111124)
theorem rev_gen_00135 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20111124 = true := by decide +kernel

-- MCR-00136 | LO 4366/2011 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00136_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00136 : BrLaw.avaliar rem_norma_rev_00136_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00137 | LO 4365/2011 | Cláusula genérica de revogação vedada após LC 107/2001 (20111020)
theorem rev_gen_00137 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20111020 = true := by decide +kernel

-- MCR-00138 | LO 4363/2011 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00138_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00138 : BrLaw.avaliar rem_norma_rev_00138_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00139 | LO 4351/2011 | Art. 22 declara Parágrafo único e parágrafo numerado (LC 95/1998, art. 10, II)
theorem par_conf_00139 : BrLaw.Regras.conflitoParagrafoUnico [1, 100, 200, 300, 400] = true := by decide +kernel

-- MCR-00140 | LO 4349/2011 | Artigo duplicado: Art. 2
theorem dup_00140 : (BrLaw.duplicados [100, 200, 200]).contains 200 = true := by decide +kernel

-- MCR-00141 | LO 4349/2011 | Remissão à norma revogada LO 3877/2008
def rem_norma_rev_00141_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00141 : BrLaw.avaliar rem_norma_rev_00141_alvo ⟨1, 200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00142 | LO 4344/2011 | Cláusula genérica de revogação vedada após LC 107/2001 (20110804)
theorem rev_gen_00142 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20110804 = true := by decide +kernel

-- MCR-00143 | LO 4341/2011 | Cláusula genérica de revogação vedada após LC 107/2001 (20110727)
theorem rev_gen_00143 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20110727 = true := by decide +kernel

-- MCR-00144 | LO 4336/2011 | Cláusula genérica de revogação vedada após LC 107/2001 (20110715)
theorem rev_gen_00144 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20110715 = true := by decide +kernel

-- MCR-00145 | LO 4330/2011 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00145_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00145 : BrLaw.avaliar rem_norma_rev_00145_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00146 | LO 4328/2011 | Cláusula genérica de revogação vedada após LC 107/2001 (20110614)
theorem rev_gen_00146 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20110614 = true := by decide +kernel

-- MCR-00147 | LO 4315/2011 | Cláusula genérica de revogação vedada após LC 107/2001 (20110517)
theorem rev_gen_00147 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20110517 = true := by decide +kernel

-- MCR-00148 | LO 4311/2011 | Art. 3 declara Parágrafo único e parágrafo numerado (LC 95/1998, art. 10, II)
theorem par_conf_00148 : BrLaw.Regras.conflitoParagrafoUnico [1, 100, 200, 300] = true := by decide +kernel

-- MCR-00149 | LO 3927/2008 | Artigo duplicado: Art. 8
theorem dup_00149 : (BrLaw.duplicados [100, 200, 300, 400, 600, 800, 1100, 1400, 1500, 1600, 1700, 800, 1800, 1900, 2000, 2200, 2300, 2400, 2500, 2700, 2800, 2900, 3100, 3200, 3300, 3400, 3500, 3700, 3900, 4000, 4100, 4200]).contains 800 = true := by decide +kernel

-- MCR-00150 | LO 3900/2008 | Cláusula genérica de revogação vedada após LC 107/2001 (20080529)
theorem rev_gen_00150 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20080529 = true := by decide +kernel

-- MCR-00151 | LO 3900/2008 | Remissão à norma revogada LO 4260/2010
def rem_norma_rev_00151_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00151 : BrLaw.avaliar rem_norma_rev_00151_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00152 | LO 3858/2008 | Cláusula genérica de revogação vedada após LC 107/2001 (20080228)
theorem rev_gen_00152 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20080228 = true := by decide +kernel

-- MCR-00153 | LO 3826/2007 | Artigo duplicado: Art. 1
theorem dup_00153 : (BrLaw.duplicados [100, 100]).contains 100 = true := by decide +kernel

-- MCR-00154 | LO 3820/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20071123)
theorem rev_gen_00154 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20071123 = true := by decide +kernel

-- MCR-00155 | LO 3815/2007 | Palavra repetida: "rena rena"
theorem rep_00155 : BrLaw.Texto.palavrasRepetidas ["rena", "rena"] = [0] := by decide +kernel

-- MCR-00156 | LO 3809/2007 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00156_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00156 : BrLaw.avaliar rem_norma_rev_00156_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00157 | LO 3805/2007 | Remissão à norma revogada LO 3428/2002
def rem_norma_rev_00157_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00157 : BrLaw.avaliar rem_norma_rev_00157_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00158 | LO 3798/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20071003)
theorem rev_gen_00158 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20071003 = true := by decide +kernel

-- MCR-00159 | LO 3793/2007 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00159_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00159 : BrLaw.avaliar rem_norma_rev_00159_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00160 | LO 3788/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20070921)
theorem rev_gen_00160 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20070921 = true := by decide +kernel

end BrLaw.Achados.Mcr002
