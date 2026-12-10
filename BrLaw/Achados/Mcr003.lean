import BrLaw.Model
import BrLaw.Texto
import BrLaw.Historico
import BrLaw.Regras

/-!
# BrLaw.Achados.Mcr003

Arquivo gerado automaticamente por `scripts/gen_lean.py`.
Cada achado possui um teorema verificado pelo kernel (`decide +kernel`).
-/
namespace BrLaw.Achados.Mcr003

-- MCR-00161 | LO 4630/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20131219)
theorem rev_gen_00161 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20131219 = true := by decide +kernel

-- MCR-00162 | LO 4630/2013 | Palavra repetida: "do do"
theorem rep_00162 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00163 | LO 4623/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20131218)
theorem rev_gen_00163 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20131218 = true := by decide +kernel

-- MCR-00164 | LO 4599/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20131016)
theorem rev_gen_00164 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20131016 = true := by decide +kernel

-- MCR-00165 | LO 4593/2013 | Palavra repetida: "do do"
theorem rep_00165 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00166 | LO 4593/2013 | Palavra repetida: "na na"
theorem rep_00166 : BrLaw.Texto.palavrasRepetidas ["na", "na"] = [0] := by decide +kernel

-- MCR-00167 | LO 4570/2013 | Remissão à norma revogada LO 3406/2002
def rem_norma_rev_00167_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00167 : BrLaw.avaliar rem_norma_rev_00167_alvo ⟨1, 300, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00168 | LO 4570/2013 | Remissão à norma revogada LO 3406/2002
def rem_norma_rev_00168_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00168 : BrLaw.avaliar rem_norma_rev_00168_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00169 | LO 4567/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130627)
theorem rev_gen_00169 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130627 = true := by decide +kernel

-- MCR-00170 | LO 4566/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130627)
theorem rev_gen_00170 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130627 = true := by decide +kernel

-- MCR-00171 | LO 4556/2013 | Palavra repetida: "do do"
theorem rep_00171 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00172 | LO 4550/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130614)
theorem rev_gen_00172 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130614 = true := by decide +kernel

-- MCR-00173 | LO 4544/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130525)
theorem rev_gen_00173 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130525 = true := by decide +kernel

-- MCR-00174 | LO 4544/2013 | Remissão à norma revogada LO 2463/1991
def rem_norma_rev_00174_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00174 : BrLaw.avaliar rem_norma_rev_00174_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00175 | LO 4543/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130525)
theorem rev_gen_00175 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130525 = true := by decide +kernel

-- MCR-00176 | LO 4537/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130511)
theorem rev_gen_00176 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130511 = true := by decide +kernel

-- MCR-00177 | LO 4536/2013 | Palavra repetida: "do do"
theorem rep_00177 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00178 | LO 4535/2013 | Remissão à norma revogada LO 3671/2006
def rem_norma_rev_00178_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00178 : BrLaw.avaliar rem_norma_rev_00178_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00179 | LO 4535/2013 | Remissão à norma revogada LO 3671/2006
def rem_norma_rev_00179_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00179 : BrLaw.avaliar rem_norma_rev_00179_alvo ⟨1, 100, 200, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00180 | LO 4535/2013 | Remissão à norma revogada LO 3755/2007
def rem_norma_rev_00180_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00180 : BrLaw.avaliar rem_norma_rev_00180_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00181 | LO 4529/2013 | Remissão à norma revogada LO 3469/2003
def rem_norma_rev_00181_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00181 : BrLaw.avaliar rem_norma_rev_00181_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00182 | LO 4529/2013 | Remissão à norma revogada LO 3460/2002
def rem_norma_rev_00182_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00182 : BrLaw.avaliar rem_norma_rev_00182_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00183 | LO 4528/2013 | Remissão à norma revogada LO 3039/1996
def rem_norma_rev_00183_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00183 : BrLaw.avaliar rem_norma_rev_00183_alvo ⟨1, 100, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00184 | LO 4522/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130208)
theorem rev_gen_00184 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130208 = true := by decide +kernel

-- MCR-00185 | LO 4507/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00185_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00185 : BrLaw.avaliar rem_norma_rev_00185_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00186 | LO 4506/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00186_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00186 : BrLaw.avaliar rem_norma_rev_00186_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00187 | LO 4498/2012 | Remissão à norma revogada LO 1443/1983
def rem_norma_rev_00187_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00187 : BrLaw.avaliar rem_norma_rev_00187_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00188 | LO 4484/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00188_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00188 : BrLaw.avaliar rem_norma_rev_00188_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00189 | LO 4482/2012 | Art. 8 declara Parágrafo único e parágrafo numerado (LC 95/1998, art. 10, II)
theorem par_conf_00189 : BrLaw.Regras.conflitoParagrafoUnico [1, 100, 101, 115, 200, 201, 300, 315, 400, 515, 600, 700, 800] = true := by decide +kernel

-- MCR-00190 | LO 4483/2012 | Cláusula genérica de revogação vedada após LC 107/2001 (20120727)
theorem rev_gen_00190 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20120727 = true := by decide +kernel

-- MCR-00191 | LO 4480/2012 | Cláusula genérica de revogação vedada após LC 107/2001 (20120719)
theorem rev_gen_00191 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20120719 = true := by decide +kernel

-- MCR-00192 | LO 4477/2012 | Cláusula genérica de revogação vedada após LC 107/2001 (20120710)
theorem rev_gen_00192 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20120710 = true := by decide +kernel

-- MCR-00193 | LO 4475/2012 | Art. 5 declara Parágrafo único e parágrafo numerado (LC 95/1998, art. 10, II)
theorem par_conf_00193 : BrLaw.Regras.conflitoParagrafoUnico [1, 100, 101, 115, 200, 201, 300, 315, 400, 515, 600, 700, 800] = true := by decide +kernel

-- MCR-00194 | LO 4465/2012 | Cláusula genérica de revogação vedada após LC 107/2001 (20120628)
theorem rev_gen_00194 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20120628 = true := by decide +kernel

-- MCR-00195 | LO 4453/2012 | Artigo duplicado: Art. 2
theorem dup_00195 : (BrLaw.duplicados [100, 200, 200, 400]).contains 200 = true := by decide +kernel

-- MCR-00196 | LO 4446/2012 | Artigo duplicado: Art. 2
theorem dup_00196 : (BrLaw.duplicados [100, 200, 200, 300, 400, 500, 600, 700, 800]).contains 200 = true := by decide +kernel

-- MCR-00197 | LO 4446/2012 | Remissão à norma revogada LO 4260/2010
def rem_norma_rev_00197_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00197 : BrLaw.avaliar rem_norma_rev_00197_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00198 | LO 4440/2012 | Cláusula genérica de revogação vedada após LC 107/2001 (20120426)
theorem rev_gen_00198 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20120426 = true := by decide +kernel

-- MCR-00199 | LO 4438/2012 | Cláusula genérica de revogação vedada após LC 107/2001 (20120426)
theorem rev_gen_00199 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20120426 = true := by decide +kernel

-- MCR-00200 | LO 4437/2012 | Remissão à norma revogada LC 57/2008
def rem_norma_rev_00200_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00200 : BrLaw.avaliar rem_norma_rev_00200_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00201 | LO 4433/2012 | Palavra repetida: "de de"
theorem rep_00201 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00202 | LO 4431/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00202_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00202 : BrLaw.avaliar rem_norma_rev_00202_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00203 | LO 4421/2012 | Artigo duplicado: Art. 2
theorem dup_00203 : (BrLaw.duplicados [100, 200, 200]).contains 200 = true := by decide +kernel

-- MCR-00204 | LO 4417/2012 | Artigo duplicado: Art. 5
theorem dup_00204 : (BrLaw.duplicados [100, 200, 300, 400, 500, 500, 600]).contains 500 = true := by decide +kernel

-- MCR-00205 | LO 4413/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00205_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00205 : BrLaw.avaliar rem_norma_rev_00205_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00206 | LO 4410/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00206_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00206 : BrLaw.avaliar rem_norma_rev_00206_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00207 | LO 4409/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00207_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00207 : BrLaw.avaliar rem_norma_rev_00207_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00208 | LO 4407/2012 | Cláusula genérica de revogação vedada após LC 107/2001 (20120302)
theorem rev_gen_00208 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20120302 = true := by decide +kernel

-- MCR-00209 | LO 4402/2012 | Artigo duplicado: Art. 2
theorem dup_00209 : (BrLaw.duplicados [100, 200, 300, 200]).contains 200 = true := by decide +kernel

-- MCR-00210 | LO 4397/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00210_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00210 : BrLaw.avaliar rem_norma_rev_00210_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00211 | LO 4385/2011 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00211_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00211 : BrLaw.avaliar rem_norma_rev_00211_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00212 | LO 4368/2011 | Cláusula genérica de revogação vedada após LC 107/2001 (20111124)
theorem rev_gen_00212 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20111124 = true := by decide +kernel

-- MCR-00213 | LO 4366/2011 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00213_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00213 : BrLaw.avaliar rem_norma_rev_00213_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00214 | LO 4365/2011 | Cláusula genérica de revogação vedada após LC 107/2001 (20111020)
theorem rev_gen_00214 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20111020 = true := by decide +kernel

-- MCR-00215 | LO 4363/2011 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00215_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00215 : BrLaw.avaliar rem_norma_rev_00215_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00216 | LO 4351/2011 | Art. 22 declara Parágrafo único e parágrafo numerado (LC 95/1998, art. 10, II)
theorem par_conf_00216 : BrLaw.Regras.conflitoParagrafoUnico [1, 100, 200, 300, 400] = true := by decide +kernel

-- MCR-00217 | LO 4349/2011 | Remissão à norma revogada LO 3877/2008
def rem_norma_rev_00217_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00217 : BrLaw.avaliar rem_norma_rev_00217_alvo ⟨1, 200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00218 | LO 4344/2011 | Cláusula genérica de revogação vedada após LC 107/2001 (20110804)
theorem rev_gen_00218 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20110804 = true := by decide +kernel

-- MCR-00219 | LO 4341/2011 | Cláusula genérica de revogação vedada após LC 107/2001 (20110727)
theorem rev_gen_00219 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20110727 = true := by decide +kernel

-- MCR-00220 | LO 4336/2011 | Cláusula genérica de revogação vedada após LC 107/2001 (20110715)
theorem rev_gen_00220 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20110715 = true := by decide +kernel

-- MCR-00221 | LO 4330/2011 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00221_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00221 : BrLaw.avaliar rem_norma_rev_00221_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00222 | LO 4328/2011 | Cláusula genérica de revogação vedada após LC 107/2001 (20110614)
theorem rev_gen_00222 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20110614 = true := by decide +kernel

-- MCR-00223 | LO 4315/2011 | Cláusula genérica de revogação vedada após LC 107/2001 (20110517)
theorem rev_gen_00223 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20110517 = true := by decide +kernel

-- MCR-00224 | LO 4311/2011 | Art. 3 declara Parágrafo único e parágrafo numerado (LC 95/1998, art. 10, II)
theorem par_conf_00224 : BrLaw.Regras.conflitoParagrafoUnico [1, 100, 200, 300] = true := by decide +kernel

-- MCR-00225 | LO 3927/2008 | Artigo duplicado: Art. 8
theorem dup_00225 : (BrLaw.duplicados [115, 200, 300, 400, 601, 800, 9200, 1100, 1400, 1500, 1600, 1700, 800, 1800, 1900, 2000, 2200, 2300, 2400, 2500, 2700, 2800, 2900, 3100, 3200, 3300, 3400, 3500, 3700, 3900, 4000, 4100, 4200]).contains 800 = true := by decide +kernel

-- MCR-00226 | LO 3900/2008 | Cláusula genérica de revogação vedada após LC 107/2001 (20080529)
theorem rev_gen_00226 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20080529 = true := by decide +kernel

-- MCR-00227 | LO 3900/2008 | Remissão à norma revogada LO 4260/2010
def rem_norma_rev_00227_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00227 : BrLaw.avaliar rem_norma_rev_00227_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00228 | LO 3858/2008 | Cláusula genérica de revogação vedada após LC 107/2001 (20080228)
theorem rev_gen_00228 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20080228 = true := by decide +kernel

-- MCR-00229 | LO 3852/2008 | Palavra repetida: "da da"
theorem rep_00229 : BrLaw.Texto.palavrasRepetidas ["da", "da"] = [0] := by decide +kernel

-- MCR-00230 | LO 3826/2007 | Artigo duplicado: Art. 1
theorem dup_00230 : (BrLaw.duplicados [100, 100]).contains 100 = true := by decide +kernel

-- MCR-00231 | LO 3820/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20071123)
theorem rev_gen_00231 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20071123 = true := by decide +kernel

-- MCR-00232 | LO 3815/2007 | Palavra repetida: "rena rena"
theorem rep_00232 : BrLaw.Texto.palavrasRepetidas ["rena", "rena"] = [0] := by decide +kernel

-- MCR-00233 | LO 3809/2007 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00233_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00233 : BrLaw.avaliar rem_norma_rev_00233_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00234 | LO 3805/2007 | Remissão à norma revogada LO 3428/2002
def rem_norma_rev_00234_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00234 : BrLaw.avaliar rem_norma_rev_00234_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00235 | LO 3798/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20071003)
theorem rev_gen_00235 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20071003 = true := by decide +kernel

-- MCR-00236 | LO 3793/2007 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00236_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00236 : BrLaw.avaliar rem_norma_rev_00236_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00237 | LO 3788/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20070921)
theorem rev_gen_00237 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20070921 = true := by decide +kernel

-- MCR-00238 | LO 3780/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20070831)
theorem rev_gen_00238 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20070831 = true := by decide +kernel

-- MCR-00239 | LO 3777/2007 | Palavra repetida: "do do"
theorem rep_00239 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00240 | LO 3775/2007 | Palavra repetida: "do do"
theorem rep_00240 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

end BrLaw.Achados.Mcr003
