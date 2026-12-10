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

-- MCR-00081 | LO 5030/2018 | Artigo duplicado: Art. 2
theorem dup_00081 : (BrLaw.duplicados [100, 200, 200, 300]).contains 200 = true := by decide +kernel

-- MCR-00082 | LO 4982/2017 | Remissão à norma revogada LO 4609/2013
def rem_norma_rev_00082_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00082 : BrLaw.avaliar rem_norma_rev_00082_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00083 | LO 4972/2017 | Cláusula genérica de revogação vedada após LC 107/2001 (20170913)
theorem rev_gen_00083 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20170913 = true := by decide +kernel

-- MCR-00084 | LO 4971/2017 | Cláusula genérica de revogação vedada após LC 107/2001 (20170913)
theorem rev_gen_00084 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20170913 = true := by decide +kernel

-- MCR-00085 | LO 4938/2017 | Palavra repetida: "do do"
theorem rep_00085 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00086 | LO 4938/2017 | Remissão à norma revogada LO 3675/2006
def rem_norma_rev_00086_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00086 : BrLaw.avaliar rem_norma_rev_00086_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00087 | LO 4935/2017 | Cláusula genérica de revogação vedada após LC 107/2001 (20170606)
theorem rev_gen_00087 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20170606 = true := by decide +kernel

-- MCR-00088 | LO 4926/2017 | Remissão à norma revogada LO 4739/2015
def rem_norma_rev_00088_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00088 : BrLaw.avaliar rem_norma_rev_00088_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00089 | LO 4925/2017 | Cláusula genérica de revogação vedada após LC 107/2001 (20170504)
theorem rev_gen_00089 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20170504 = true := by decide +kernel

-- MCR-00090 | LO 4921/2017 | Cláusula genérica de revogação vedada após LC 107/2001 (20170425)
theorem rev_gen_00090 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20170425 = true := by decide +kernel

-- MCR-00091 | LO 4917/2017 | Cláusula genérica de revogação vedada após LC 107/2001 (20170322)
theorem rev_gen_00091 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20170322 = true := by decide +kernel

-- MCR-00092 | LO 4911/2016 | Remissão à norma revogada LO 4739/2015
def rem_norma_rev_00092_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00092 : BrLaw.avaliar rem_norma_rev_00092_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00093 | LO 4910/2016 | Cláusula genérica de revogação vedada após LC 107/2001 (20161226)
theorem rev_gen_00093 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20161226 = true := by decide +kernel

-- MCR-00094 | LO 4907/2016 | Cláusula genérica de revogação vedada após LC 107/2001 (20161226)
theorem rev_gen_00094 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20161226 = true := by decide +kernel

-- MCR-00095 | LO 4903/2016 | Remissão à norma revogada LO 4663/2014
def rem_norma_rev_00095_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00095 : BrLaw.avaliar rem_norma_rev_00095_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00096 | LO 4902/2016 | Palavra repetida: "do do"
theorem rep_00096 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00097 | LO 4897/2016 | Cláusula genérica de revogação vedada após LC 107/2001 (20161123)
theorem rev_gen_00097 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20161123 = true := by decide +kernel

-- MCR-00098 | LO 4879/2016 | Palavra repetida: "mento mento"
theorem rep_00098 : BrLaw.Texto.palavrasRepetidas ["mento", "mento"] = [0] := by decide +kernel

-- MCR-00099 | LO 4863/2016 | Cláusula genérica de revogação vedada após LC 107/2001 (20160708)
theorem rev_gen_00099 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20160708 = true := by decide +kernel

-- MCR-00100 | LO 4849/2016 | Cláusula genérica de revogação vedada após LC 107/2001 (20160330)
theorem rev_gen_00100 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20160330 = true := by decide +kernel

-- MCR-00101 | LO 4846/2016 | Remissão à norma revogada LO 4739/2015
def rem_norma_rev_00101_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00101 : BrLaw.avaliar rem_norma_rev_00101_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00102 | LO 4841/2016 | Cláusula genérica de revogação vedada após LC 107/2001 (20160323)
theorem rev_gen_00102 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20160323 = true := by decide +kernel

-- MCR-00103 | LO 4840/2016 | Cláusula genérica de revogação vedada após LC 107/2001 (20160315)
theorem rev_gen_00103 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20160315 = true := by decide +kernel

-- MCR-00104 | LO 4837/2016 | Cláusula genérica de revogação vedada após LC 107/2001 (20160311)
theorem rev_gen_00104 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20160311 = true := by decide +kernel

-- MCR-00105 | LO 4833/2016 | Artigo duplicado: Art. 1
theorem dup_00105 : (BrLaw.duplicados [100, 100, 200]).contains 100 = true := by decide +kernel

-- MCR-00106 | LO 4829/2016 | Cláusula genérica de revogação vedada após LC 107/2001 (20160107)
theorem rev_gen_00106 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20160107 = true := by decide +kernel

-- MCR-00107 | LO 4828/2016 | Cláusula genérica de revogação vedada após LC 107/2001 (20160106)
theorem rev_gen_00107 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20160106 = true := by decide +kernel

-- MCR-00108 | LO 4827/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20151223)
theorem rev_gen_00108 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20151223 = true := by decide +kernel

-- MCR-00109 | LO 4823/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20151223)
theorem rev_gen_00109 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20151223 = true := by decide +kernel

-- MCR-00110 | LO 4822/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20151216)
theorem rev_gen_00110 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20151216 = true := by decide +kernel

-- MCR-00111 | LO 4819/2015 | Remissão à norma revogada LO 3515/2003
def rem_norma_rev_00111_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00111 : BrLaw.avaliar rem_norma_rev_00111_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00112 | LO 4815/2015 | Palavra repetida: "do do"
theorem rep_00112 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00113 | LO 4815/2015 | Palavra repetida: "do do"
theorem rep_00113 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00114 | LO 4815/2015 | Palavra repetida: "do do"
theorem rep_00114 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00115 | LO 4815/2015 | Palavra repetida: "do do"
theorem rep_00115 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00116 | LO 4815/2015 | Palavra repetida: "do do"
theorem rep_00116 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00117 | LO 4810/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20151111)
theorem rev_gen_00117 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20151111 = true := by decide +kernel

-- MCR-00118 | LO 4804/2015 | Remissão à norma revogada LO 2505/1991
def rem_norma_rev_00118_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00118 : BrLaw.avaliar rem_norma_rev_00118_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00119 | LO 4803/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20151016)
theorem rev_gen_00119 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20151016 = true := by decide +kernel

-- MCR-00120 | LO 4803/2015 | Artigo duplicado: Art. 6-O
theorem dup_00120 : (BrLaw.duplicados [100, 200, 300, 400, 500, 615, 615, 700, 800]).contains 615 = true := by decide +kernel

-- MCR-00121 | LO 4797/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20150930)
theorem rev_gen_00121 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20150930 = true := by decide +kernel

-- MCR-00122 | LO 4796/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20150930)
theorem rev_gen_00122 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20150930 = true := by decide +kernel

-- MCR-00123 | LO 4784/2015 | Artigo duplicado: Art. 9
theorem dup_00123 : (BrLaw.duplicados [100, 900, 615, 700, 815, 900, 1000, 1100, 1215, 1315, 1400, 1500, 1600, 1800, 1915, 2101, 2300, 2400, 2500, 2600, 2700, 2800]).contains 900 = true := by decide +kernel

-- MCR-00124 | LO 4778/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20150730)
theorem rev_gen_00124 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20150730 = true := by decide +kernel

-- MCR-00125 | LO 4774/2015 | Remissão à norma revogada LO 4739/2015
def rem_norma_rev_00125_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00125 : BrLaw.avaliar rem_norma_rev_00125_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00126 | LO 4768/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20150625)
theorem rev_gen_00126 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20150625 = true := by decide +kernel

-- MCR-00127 | LO 4763/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20150624)
theorem rev_gen_00127 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20150624 = true := by decide +kernel

-- MCR-00128 | LO 4762/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20150623)
theorem rev_gen_00128 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20150623 = true := by decide +kernel

-- MCR-00129 | LO 4761/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20150608)
theorem rev_gen_00129 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20150608 = true := by decide +kernel

-- MCR-00130 | LO 4761/2015 | Remissão à norma revogada LO 3158/1998
def rem_norma_rev_00130_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00130 : BrLaw.avaliar rem_norma_rev_00130_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00131 | LO 4759/2015 | Artigo duplicado: Art. 10, Art. 17-A, Art. 18-O
theorem dup_00131 : (BrLaw.duplicados [100, 200, 1000, 201, 300, 401, 601, 700, 800, 900, 1000, 1100, 1201, 1300, 1400, 1601, 1701, 1815, 1701, 1815, 1900, 2000, 2101, 2200, 2300, 2415, 2500, 2601, 2701, 2815, 2901, 3000, 3100, 3201, 3301, 3401, 3615, 3700, 3800, 3900]).contains 1000 = true := by decide +kernel

-- MCR-00132 | LO 4757/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20150507)
theorem rev_gen_00132 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20150507 = true := by decide +kernel

-- MCR-00133 | LO 4751/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20150424)
theorem rev_gen_00133 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20150424 = true := by decide +kernel

-- MCR-00134 | LO 4751/2015 | Palavra repetida: "do do"
theorem rep_00134 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00135 | LO 4746/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20150325)
theorem rev_gen_00135 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20150325 = true := by decide +kernel

-- MCR-00136 | LO 4744/2015 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00136_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00136 : BrLaw.avaliar rem_norma_rev_00136_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00137 | LO 4742/2015 | Palavra repetida: "ao ao"
theorem rep_00137 : BrLaw.Texto.palavrasRepetidas ["ao", "ao"] = [0] := by decide +kernel

-- MCR-00138 | LO 4742/2015 | Palavra repetida: "ao ao"
theorem rep_00138 : BrLaw.Texto.palavrasRepetidas ["ao", "ao"] = [0] := by decide +kernel

-- MCR-00139 | LO 4742/2015 | Palavra repetida: "ao ao"
theorem rep_00139 : BrLaw.Texto.palavrasRepetidas ["ao", "ao"] = [0] := by decide +kernel

-- MCR-00140 | LO 4737/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20150312)
theorem rev_gen_00140 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20150312 = true := by decide +kernel

-- MCR-00141 | LO 4731/2015 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00141_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00141 : BrLaw.avaliar rem_norma_rev_00141_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00142 | LO 4730/2014 | Palavra repetida: "do do"
theorem rep_00142 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00143 | LO 4728/2014 | Palavra repetida: "do do"
theorem rep_00143 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00144 | LO 4727/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20141218)
theorem rev_gen_00144 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20141218 = true := by decide +kernel

-- MCR-00145 | LO 4726/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20141218)
theorem rev_gen_00145 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20141218 = true := by decide +kernel

-- MCR-00146 | LO 4718/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20141203)
theorem rev_gen_00146 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20141203 = true := by decide +kernel

-- MCR-00147 | LO 4714/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20141120)
theorem rev_gen_00147 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20141120 = true := by decide +kernel

-- MCR-00148 | LO 4713/2014 | Palavra repetida: "do do"
theorem rep_00148 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00149 | LO 4710/2014 | Artigo duplicado: Art. 2
theorem dup_00149 : (BrLaw.duplicados [1600, 200, 200, 200, 200, 200, 200, 200]).contains 200 = true := by decide +kernel

-- MCR-00150 | LO 4704/2014 | Palavra repetida: "da da"
theorem rep_00150 : BrLaw.Texto.palavrasRepetidas ["da", "da"] = [0] := by decide +kernel

-- MCR-00151 | LO 4699/2014 | Palavra repetida: "ienes ienes"
theorem rep_00151 : BrLaw.Texto.palavrasRepetidas ["ienes", "ienes"] = [0] := by decide +kernel

-- MCR-00152 | LO 4677/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20140702)
theorem rev_gen_00152 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20140702 = true := by decide +kernel

-- MCR-00153 | LO 4675/2014 | Publicação (20140621) anterior à sanção (20140627)
theorem pub_ant_00153 : BrLaw.Regras.publicacaoAnteriorSancao 20140627 20140621 = true := by decide +kernel

-- MCR-00154 | LO 4674/2014 | Publicação (20140621) anterior à sanção (20140627)
theorem pub_ant_00154 : BrLaw.Regras.publicacaoAnteriorSancao 20140627 20140621 = true := by decide +kernel

-- MCR-00155 | LO 4673/2014 | Publicação (20140621) anterior à sanção (20140627)
theorem pub_ant_00155 : BrLaw.Regras.publicacaoAnteriorSancao 20140627 20140621 = true := by decide +kernel

-- MCR-00156 | LO 4671/2014 | Publicação (20140617) anterior à sanção (20140618)
theorem pub_ant_00156 : BrLaw.Regras.publicacaoAnteriorSancao 20140618 20140617 = true := by decide +kernel

-- MCR-00157 | LO 4667/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20140603)
theorem rev_gen_00157 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20140603 = true := by decide +kernel

-- MCR-00158 | LO 4663/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20140508)
theorem rev_gen_00158 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20140508 = true := by decide +kernel

-- MCR-00159 | LO 4653/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20140505)
theorem rev_gen_00159 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20140505 = true := by decide +kernel

-- MCR-00160 | LO 4624/2014 | Publicação (20131220) anterior à sanção (20140119)
theorem pub_ant_00160 : BrLaw.Regras.publicacaoAnteriorSancao 20140119 20131220 = true := by decide +kernel

end BrLaw.Achados.Mcr002
