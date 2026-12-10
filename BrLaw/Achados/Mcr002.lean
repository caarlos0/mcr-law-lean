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

-- MCR-00081 | LO 4761/2015 | Remissão à norma revogada LO 3158/1998
def rem_norma_rev_00081_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00081 : BrLaw.avaliar rem_norma_rev_00081_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00082 | LO 4757/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20150507)
theorem rev_gen_00082 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20150507 = true := by decide +kernel

-- MCR-00083 | LO 4751/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20150424)
theorem rev_gen_00083 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20150424 = true := by decide +kernel

-- MCR-00084 | LO 4746/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20150325)
theorem rev_gen_00084 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20150325 = true := by decide +kernel

-- MCR-00085 | LO 4744/2015 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00085_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00085 : BrLaw.avaliar rem_norma_rev_00085_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00086 | LO 4737/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20150312)
theorem rev_gen_00086 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20150312 = true := by decide +kernel

-- MCR-00087 | LO 4731/2015 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00087_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00087 : BrLaw.avaliar rem_norma_rev_00087_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00088 | LO 4727/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20141218)
theorem rev_gen_00088 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20141218 = true := by decide +kernel

-- MCR-00089 | LO 4726/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20141218)
theorem rev_gen_00089 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20141218 = true := by decide +kernel

-- MCR-00090 | LO 4718/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20141203)
theorem rev_gen_00090 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20141203 = true := by decide +kernel

-- MCR-00091 | LO 4714/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20141120)
theorem rev_gen_00091 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20141120 = true := by decide +kernel

-- MCR-00092 | LO 4677/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20140702)
theorem rev_gen_00092 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20140702 = true := by decide +kernel

-- MCR-00093 | LO 4675/2014 | Publicação (20140621) anterior à sanção (20140627)
theorem pub_ant_00093 : BrLaw.Regras.publicacaoAnteriorSancao 20140627 20140621 = true := by decide +kernel

-- MCR-00094 | LO 4674/2014 | Publicação (20140621) anterior à sanção (20140627)
theorem pub_ant_00094 : BrLaw.Regras.publicacaoAnteriorSancao 20140627 20140621 = true := by decide +kernel

-- MCR-00095 | LO 4673/2014 | Publicação (20140621) anterior à sanção (20140627)
theorem pub_ant_00095 : BrLaw.Regras.publicacaoAnteriorSancao 20140627 20140621 = true := by decide +kernel

-- MCR-00096 | LO 4671/2014 | Publicação (20140617) anterior à sanção (20140618)
theorem pub_ant_00096 : BrLaw.Regras.publicacaoAnteriorSancao 20140618 20140617 = true := by decide +kernel

-- MCR-00097 | LO 4667/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20140603)
theorem rev_gen_00097 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20140603 = true := by decide +kernel

-- MCR-00098 | LO 4663/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20140508)
theorem rev_gen_00098 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20140508 = true := by decide +kernel

-- MCR-00099 | LO 4653/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20140505)
theorem rev_gen_00099 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20140505 = true := by decide +kernel

-- MCR-00100 | LO 4624/2014 | Publicação (20131220) anterior à sanção (20140119)
theorem pub_ant_00100 : BrLaw.Regras.publicacaoAnteriorSancao 20140119 20131220 = true := by decide +kernel

-- MCR-00101 | LO 4630/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20131219)
theorem rev_gen_00101 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20131219 = true := by decide +kernel

-- MCR-00102 | LO 4623/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20131218)
theorem rev_gen_00102 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20131218 = true := by decide +kernel

-- MCR-00103 | LO 4599/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20131016)
theorem rev_gen_00103 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20131016 = true := by decide +kernel

-- MCR-00104 | LO 4570/2013 | Remissão à norma revogada LO 3406/2002
def rem_norma_rev_00104_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00104 : BrLaw.avaliar rem_norma_rev_00104_alvo ⟨1, 300, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00105 | LO 4567/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130627)
theorem rev_gen_00105 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130627 = true := by decide +kernel

-- MCR-00106 | LO 4566/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130627)
theorem rev_gen_00106 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130627 = true := by decide +kernel

-- MCR-00107 | LO 4550/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130614)
theorem rev_gen_00107 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130614 = true := by decide +kernel

-- MCR-00108 | LO 4544/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130525)
theorem rev_gen_00108 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130525 = true := by decide +kernel

-- MCR-00109 | LO 4544/2013 | Remissão à norma revogada LO 2463/1991
def rem_norma_rev_00109_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00109 : BrLaw.avaliar rem_norma_rev_00109_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00110 | LO 4543/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130525)
theorem rev_gen_00110 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130525 = true := by decide +kernel

-- MCR-00111 | LO 4537/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130511)
theorem rev_gen_00111 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130511 = true := by decide +kernel

-- MCR-00112 | LO 4536/2013 | Palavra repetida: "do do"
theorem rep_00112 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00113 | LO 4535/2013 | Remissão à norma revogada LO 3671/2006
def rem_norma_rev_00113_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00113 : BrLaw.avaliar rem_norma_rev_00113_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00114 | LO 4535/2013 | Remissão à norma revogada LO 3671/2006
def rem_norma_rev_00114_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00114 : BrLaw.avaliar rem_norma_rev_00114_alvo ⟨1, 100, 200, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00115 | LO 4529/2013 | Remissão à norma revogada LO 3469/2003
def rem_norma_rev_00115_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00115 : BrLaw.avaliar rem_norma_rev_00115_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00116 | LO 4529/2013 | Remissão à norma revogada LO 3460/2002
def rem_norma_rev_00116_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00116 : BrLaw.avaliar rem_norma_rev_00116_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00117 | LO 4522/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130208)
theorem rev_gen_00117 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130208 = true := by decide +kernel

-- MCR-00118 | LO 4507/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00118_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00118 : BrLaw.avaliar rem_norma_rev_00118_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00119 | LO 4506/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00119_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00119 : BrLaw.avaliar rem_norma_rev_00119_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00120 | LO 4498/2012 | Remissão à norma revogada LO 1443/1983
def rem_norma_rev_00120_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00120 : BrLaw.avaliar rem_norma_rev_00120_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00121 | LO 4484/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00121_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00121 : BrLaw.avaliar rem_norma_rev_00121_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00122 | LO 4483/2012 | Cláusula genérica de revogação vedada após LC 107/2001 (20120727)
theorem rev_gen_00122 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20120727 = true := by decide +kernel

-- MCR-00123 | LO 4480/2012 | Cláusula genérica de revogação vedada após LC 107/2001 (20120719)
theorem rev_gen_00123 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20120719 = true := by decide +kernel

-- MCR-00124 | LO 4477/2012 | Cláusula genérica de revogação vedada após LC 107/2001 (20120710)
theorem rev_gen_00124 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20120710 = true := by decide +kernel

-- MCR-00125 | LO 4468/2012 | Artigo duplicado: Art. 1
theorem dup_00125 : (BrLaw.duplicados [100, 200, 300, 500, 700, 800, 100, 1200, 1300, 1400, 1500, 1600, 1700, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 3000, 3100, 3200, 3300, 3400, 3600, 3700, 3800, 3900, 4000, 4100, 4200, 4300, 4400, 4500, 4600, 4800, 4900, 5200, 5300, 5400, 5500, 5600, 5700, 5800, 6000, 6300, 6400, 6600, 6800, 6900, 7100, 7200, 7300, 7400, 7500, 7700]).contains 100 = true := by decide +kernel

-- MCR-00126 | LO 4465/2012 | Cláusula genérica de revogação vedada após LC 107/2001 (20120628)
theorem rev_gen_00126 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20120628 = true := by decide +kernel

-- MCR-00127 | LO 4446/2012 | Artigo duplicado: Art. 2
theorem dup_00127 : (BrLaw.duplicados [100, 200, 200, 300, 400, 500, 600, 700, 800]).contains 200 = true := by decide +kernel

-- MCR-00128 | LO 4440/2012 | Cláusula genérica de revogação vedada após LC 107/2001 (20120426)
theorem rev_gen_00128 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20120426 = true := by decide +kernel

-- MCR-00129 | LO 4438/2012 | Cláusula genérica de revogação vedada após LC 107/2001 (20120426)
theorem rev_gen_00129 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20120426 = true := by decide +kernel

-- MCR-00130 | LO 4437/2012 | Remissão à norma revogada LC 57/2008
def rem_norma_rev_00130_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00130 : BrLaw.avaliar rem_norma_rev_00130_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00131 | LO 4433/2012 | Palavra repetida: "de de"
theorem rep_00131 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00132 | LO 4431/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00132_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00132 : BrLaw.avaliar rem_norma_rev_00132_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00133 | LO 4421/2012 | Artigo duplicado: Art. 2
theorem dup_00133 : (BrLaw.duplicados [100, 200, 200]).contains 200 = true := by decide +kernel

-- MCR-00134 | LO 4417/2012 | Artigo duplicado: Art. 5
theorem dup_00134 : (BrLaw.duplicados [100, 200, 300, 400, 500, 500, 600]).contains 500 = true := by decide +kernel

-- MCR-00135 | LO 4413/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00135_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00135 : BrLaw.avaliar rem_norma_rev_00135_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00136 | LO 4410/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00136_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00136 : BrLaw.avaliar rem_norma_rev_00136_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00137 | LO 4409/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00137_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00137 : BrLaw.avaliar rem_norma_rev_00137_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00138 | LO 4407/2012 | Cláusula genérica de revogação vedada após LC 107/2001 (20120302)
theorem rev_gen_00138 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20120302 = true := by decide +kernel

-- MCR-00139 | LO 4402/2012 | Artigo duplicado: Art. 2
theorem dup_00139 : (BrLaw.duplicados [100, 200, 300, 200]).contains 200 = true := by decide +kernel

-- MCR-00140 | LO 4397/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00140_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00140 : BrLaw.avaliar rem_norma_rev_00140_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00141 | LO 4385/2011 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00141_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00141 : BrLaw.avaliar rem_norma_rev_00141_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00142 | LO 4368/2011 | Cláusula genérica de revogação vedada após LC 107/2001 (20111124)
theorem rev_gen_00142 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20111124 = true := by decide +kernel

-- MCR-00143 | LO 4366/2011 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00143_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00143 : BrLaw.avaliar rem_norma_rev_00143_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00144 | LO 4365/2011 | Cláusula genérica de revogação vedada após LC 107/2001 (20111020)
theorem rev_gen_00144 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20111020 = true := by decide +kernel

-- MCR-00145 | LO 4363/2011 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00145_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00145 : BrLaw.avaliar rem_norma_rev_00145_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00146 | LO 4351/2011 | Art. 22 declara Parágrafo único e parágrafo numerado (LC 95/1998, art. 10, II)
theorem par_conf_00146 : BrLaw.Regras.conflitoParagrafoUnico [1, 100, 200, 300, 400] = true := by decide +kernel

-- MCR-00147 | LO 4349/2011 | Artigo duplicado: Art. 2
theorem dup_00147 : (BrLaw.duplicados [100, 200, 200]).contains 200 = true := by decide +kernel

-- MCR-00148 | LO 4349/2011 | Remissão à norma revogada LO 3877/2008
def rem_norma_rev_00148_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00148 : BrLaw.avaliar rem_norma_rev_00148_alvo ⟨1, 200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00149 | LO 4344/2011 | Cláusula genérica de revogação vedada após LC 107/2001 (20110804)
theorem rev_gen_00149 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20110804 = true := by decide +kernel

-- MCR-00150 | LO 4341/2011 | Cláusula genérica de revogação vedada após LC 107/2001 (20110727)
theorem rev_gen_00150 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20110727 = true := by decide +kernel

-- MCR-00151 | LO 4336/2011 | Cláusula genérica de revogação vedada após LC 107/2001 (20110715)
theorem rev_gen_00151 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20110715 = true := by decide +kernel

-- MCR-00152 | LO 4312/2011 | Artigo duplicado: Art. 1
theorem dup_00152 : (BrLaw.duplicados [100, 100, 200]).contains 100 = true := by decide +kernel

-- MCR-00153 | LO 4330/2011 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00153_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00153 : BrLaw.avaliar rem_norma_rev_00153_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00154 | LO 4328/2011 | Cláusula genérica de revogação vedada após LC 107/2001 (20110614)
theorem rev_gen_00154 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20110614 = true := by decide +kernel

-- MCR-00155 | LO 4315/2011 | Cláusula genérica de revogação vedada após LC 107/2001 (20110517)
theorem rev_gen_00155 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20110517 = true := by decide +kernel

-- MCR-00156 | LO 4311/2011 | Art. 3 declara Parágrafo único e parágrafo numerado (LC 95/1998, art. 10, II)
theorem par_conf_00156 : BrLaw.Regras.conflitoParagrafoUnico [1, 100, 200, 300] = true := by decide +kernel

-- MCR-00157 | LO 3927/2008 | Artigo duplicado: Art. 8
theorem dup_00157 : (BrLaw.duplicados [100, 200, 300, 400, 600, 800, 1100, 1400, 1500, 1600, 1700, 800, 1800, 1900, 2000, 2200, 2300, 2400, 2500, 2700, 2800, 2900, 3100, 3200, 3300, 3400, 3500, 3700, 3900, 4000, 4100, 4200]).contains 800 = true := by decide +kernel

-- MCR-00158 | LO 3900/2008 | Cláusula genérica de revogação vedada após LC 107/2001 (20080529)
theorem rev_gen_00158 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20080529 = true := by decide +kernel

-- MCR-00159 | LO 3900/2008 | Remissão à norma revogada LO 4260/2010
def rem_norma_rev_00159_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00159 : BrLaw.avaliar rem_norma_rev_00159_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00160 | LO 3858/2008 | Cláusula genérica de revogação vedada após LC 107/2001 (20080228)
theorem rev_gen_00160 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20080228 = true := by decide +kernel

end BrLaw.Achados.Mcr002
