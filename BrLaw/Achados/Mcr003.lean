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

-- MCR-00161 | LO 3780/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20070831)
theorem rev_gen_00161 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20070831 = true := by decide +kernel

-- MCR-00162 | LO 3769/2007 | Palavra repetida: "erre erre"
theorem rep_00162 : BrLaw.Texto.palavrasRepetidas ["erre", "erre"] = [0] := by decide +kernel

-- MCR-00163 | LO 3751/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20070419)
theorem rev_gen_00163 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20070419 = true := by decide +kernel

-- MCR-00164 | LO 3750/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20070419)
theorem rev_gen_00164 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20070419 = true := by decide +kernel

-- MCR-00165 | LO 3749/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20070419)
theorem rev_gen_00165 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20070419 = true := by decide +kernel

-- MCR-00166 | LO 3748/2007 | Remissão à norma revogada LO 3064/1996
def rem_norma_rev_00166_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00166 : BrLaw.avaliar rem_norma_rev_00166_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00167 | LO 3739/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20070316)
theorem rev_gen_00167 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20070316 = true := by decide +kernel

-- MCR-00168 | LO 3847/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20070215)
theorem rev_gen_00168 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20070215 = true := by decide +kernel

-- MCR-00169 | LO 3732/2007 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00169_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00169 : BrLaw.avaliar rem_norma_rev_00169_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00170 | LO 3730/2006 | Cláusula genérica de revogação vedada após LC 107/2001 (20061228)
theorem rev_gen_00170 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20061228 = true := by decide +kernel

-- MCR-00171 | LO 3726/2006 | Remissão à norma revogada LO 2439/1991
def rem_norma_rev_00171_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00171 : BrLaw.avaliar rem_norma_rev_00171_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00172 | LO 3706/2006 | Cláusula genérica de revogação vedada após LC 107/2001 (20061011)
theorem rev_gen_00172 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20061011 = true := by decide +kernel

-- MCR-00173 | LO 3685/2006 | Cláusula genérica de revogação vedada após LC 107/2001 (20060620)
theorem rev_gen_00173 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20060620 = true := by decide +kernel

-- MCR-00174 | LO 3679/2006 | Artigo duplicado: Art. 8
theorem dup_00174 : (BrLaw.duplicados [200, 300, 400, 600, 700, 800, 800]).contains 800 = true := by decide +kernel

-- MCR-00175 | LO 3675/2006 | Cláusula genérica de revogação vedada após LC 107/2001 (20060525)
theorem rev_gen_00175 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20060525 = true := by decide +kernel

-- MCR-00176 | LO 3674/2006 | Remissão à norma revogada LO 3166/1998
def rem_norma_rev_00176_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00176 : BrLaw.avaliar rem_norma_rev_00176_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00177 | LO 3672/2006 | Cláusula genérica de revogação vedada após LC 107/2001 (20060427)
theorem rev_gen_00177 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20060427 = true := by decide +kernel

-- MCR-00178 | LO 3661/2006 | Cláusula genérica de revogação vedada após LC 107/2001 (20060216)
theorem rev_gen_00178 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20060216 = true := by decide +kernel

-- MCR-00179 | LO 3658/2005 | Cláusula genérica de revogação vedada após LC 107/2001 (20051227)
theorem rev_gen_00179 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20051227 = true := by decide +kernel

-- MCR-00180 | LO 3657/2005 | Cláusula genérica de revogação vedada após LC 107/2001 (20051227)
theorem rev_gen_00180 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20051227 = true := by decide +kernel

-- MCR-00181 | LO 3644/2005 | Cláusula genérica de revogação vedada após LC 107/2001 (20051212)
theorem rev_gen_00181 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20051212 = true := by decide +kernel

-- MCR-00182 | LO 3638/2005 | Cláusula genérica de revogação vedada após LC 107/2001 (20050921)
theorem rev_gen_00182 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20050921 = true := by decide +kernel

-- MCR-00183 | LO 3637/2005 | Remissão à norma revogada LO 3191/1999
def rem_norma_rev_00183_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00183 : BrLaw.avaliar rem_norma_rev_00183_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00184 | LO 3636/2005 | Cláusula genérica de revogação vedada após LC 107/2001 (20050908)
theorem rev_gen_00184 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20050908 = true := by decide +kernel

-- MCR-00185 | LO 3634/2005 | Cláusula genérica de revogação vedada após LC 107/2001 (20050831)
theorem rev_gen_00185 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20050831 = true := by decide +kernel

-- MCR-00186 | LO 3630/2005 | Artigo duplicado: Art. 8
theorem dup_00186 : (BrLaw.duplicados [100, 200, 300, 400, 600, 800, 900, 1000, 1200, 1300, 1400, 1500, 800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2700, 2800, 2900, 3000, 3200, 3500, 3600, 3800, 4000, 4100, 4300]).contains 800 = true := by decide +kernel

-- MCR-00187 | LO 3614/2005 | Cláusula genérica de revogação vedada após LC 107/2001 (20050524)
theorem rev_gen_00187 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20050524 = true := by decide +kernel

-- MCR-00188 | LO 3614/2005 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00188_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00188 : BrLaw.avaliar rem_norma_rev_00188_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00189 | LO 3599/2005 | Cláusula genérica de revogação vedada após LC 107/2001 (20050328)
theorem rev_gen_00189 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20050328 = true := by decide +kernel

-- MCR-00190 | LO 3593/2005 | Remissão à norma revogada LO 3395/2002
def rem_norma_rev_00190_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00190 : BrLaw.avaliar rem_norma_rev_00190_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00191 | LO 3586/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20041222)
theorem rev_gen_00191 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20041222 = true := by decide +kernel

-- MCR-00192 | LO 3585/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20041221)
theorem rev_gen_00192 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20041221 = true := by decide +kernel

-- MCR-00193 | LO 3581/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20041209)
theorem rev_gen_00193 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20041209 = true := by decide +kernel

-- MCR-00194 | LO 3575/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040827)
theorem rev_gen_00194 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040827 = true := by decide +kernel

-- MCR-00195 | LO 3569/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040812)
theorem rev_gen_00195 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040812 = true := by decide +kernel

-- MCR-00196 | LO 3566/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040730)
theorem rev_gen_00196 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040730 = true := by decide +kernel

-- MCR-00197 | LO 3565/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040730)
theorem rev_gen_00197 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040730 = true := by decide +kernel

-- MCR-00198 | LO 3562/2004 | Artigo duplicado: Art. 2
theorem dup_00198 : (BrLaw.duplicados [100, 200, 300, 400, 200, 500, 600, 700, 800, 900, 1000, 1200, 1300, 1400, 1500, 1600, 1700, 1900, 2000, 2100, 2200, 2300, 2400, 2600, 2700, 2800, 2900, 3000, 3100, 3200, 3300, 3400, 3500, 3600, 3700, 3800, 3900, 4000, 4200, 4400]).contains 200 = true := by decide +kernel

-- MCR-00199 | LO 3559/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040701)
theorem rev_gen_00199 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040701 = true := by decide +kernel

-- MCR-00200 | LO 3554/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040617)
theorem rev_gen_00200 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040617 = true := by decide +kernel

-- MCR-00201 | LO 3552/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040617)
theorem rev_gen_00201 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040617 = true := by decide +kernel

-- MCR-00202 | LO 3545/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040507)
theorem rev_gen_00202 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040507 = true := by decide +kernel

-- MCR-00203 | LO 3544/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040506)
theorem rev_gen_00203 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040506 = true := by decide +kernel

-- MCR-00204 | LO 3544/2004 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00204_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00204 : BrLaw.avaliar rem_norma_rev_00204_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00205 | LO 3543/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040506)
theorem rev_gen_00205 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040506 = true := by decide +kernel

-- MCR-00206 | LO 3540/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040428)
theorem rev_gen_00206 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040428 = true := by decide +kernel

-- MCR-00207 | LO 3539/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040414)
theorem rev_gen_00207 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040414 = true := by decide +kernel

-- MCR-00208 | LO 3533/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040311)
theorem rev_gen_00208 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040311 = true := by decide +kernel

-- MCR-00209 | LO 3531/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040311)
theorem rev_gen_00209 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040311 = true := by decide +kernel

-- MCR-00210 | LO 3529/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040206)
theorem rev_gen_00210 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040206 = true := by decide +kernel

-- MCR-00211 | LO 3528/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040204)
theorem rev_gen_00211 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040204 = true := by decide +kernel

-- MCR-00212 | LO 3522/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20031219)
theorem rev_gen_00212 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20031219 = true := by decide +kernel

-- MCR-00213 | LO 3520/2003 | Remissão à norma revogada LO 3216/1999
def rem_norma_rev_00213_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00213 : BrLaw.avaliar rem_norma_rev_00213_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00214 | LO 3520/2003 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00214_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00214 : BrLaw.avaliar rem_norma_rev_00214_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00215 | LO 3517/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20031209)
theorem rev_gen_00215 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20031209 = true := by decide +kernel

-- MCR-00216 | LO 3516/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20031208)
theorem rev_gen_00216 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20031208 = true := by decide +kernel

-- MCR-00217 | LO 3511/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20031030)
theorem rev_gen_00217 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20031030 = true := by decide +kernel

-- MCR-00218 | LO 3509/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030926)
theorem rev_gen_00218 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030926 = true := by decide +kernel

-- MCR-00219 | LO 3506/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030905)
theorem rev_gen_00219 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030905 = true := by decide +kernel

-- MCR-00220 | LO 3504/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030905)
theorem rev_gen_00220 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030905 = true := by decide +kernel

-- MCR-00221 | LO 3503/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030902)
theorem rev_gen_00221 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030902 = true := by decide +kernel

-- MCR-00222 | LO 3502/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030902)
theorem rev_gen_00222 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030902 = true := by decide +kernel

-- MCR-00223 | LO 3501/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030902)
theorem rev_gen_00223 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030902 = true := by decide +kernel

-- MCR-00224 | LO 3499/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030820)
theorem rev_gen_00224 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030820 = true := by decide +kernel

-- MCR-00225 | LO 3497/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030724)
theorem rev_gen_00225 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030724 = true := by decide +kernel

-- MCR-00226 | LO 3494/2003 | Artigo duplicado: Art. 12
theorem dup_00226 : (BrLaw.duplicados [300, 500, 1200, 600, 700, 800, 900, 1000, 1100, 1200, 1400, 1600, 1700, 1800, 1900, 2100, 2300, 2500, 3000, 3100, 3200, 3300, 3400, 3900, 4100, 4300, 4400, 4500]).contains 1200 = true := by decide +kernel

-- MCR-00227 | LO 3493/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030709)
theorem rev_gen_00227 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030709 = true := by decide +kernel

-- MCR-00228 | LO 3491/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030709)
theorem rev_gen_00228 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030709 = true := by decide +kernel

-- MCR-00229 | LO 3482/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030515)
theorem rev_gen_00229 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030515 = true := by decide +kernel

-- MCR-00230 | LO 3479/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030429)
theorem rev_gen_00230 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030429 = true := by decide +kernel

-- MCR-00231 | LO 3476/2003 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00231_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00231 : BrLaw.avaliar rem_norma_rev_00231_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00232 | LO 3473/2003 | Remissão à norma revogada LO 3439/2002
def rem_norma_rev_00232_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00232 : BrLaw.avaliar rem_norma_rev_00232_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00233 | LO 3473/2003 | Remissão à norma revogada LO 3439/2002
def rem_norma_rev_00233_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00233 : BrLaw.avaliar rem_norma_rev_00233_alvo ⟨1, 200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00234 | LO 3470/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030314)
theorem rev_gen_00234 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030314 = true := by decide +kernel

-- MCR-00235 | LO 3469/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030314)
theorem rev_gen_00235 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030314 = true := by decide +kernel

-- MCR-00236 | LO 3466/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030217)
theorem rev_gen_00236 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030217 = true := by decide +kernel

-- MCR-00237 | LO 3464/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20030203)
theorem rev_gen_00237 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030203 = true := by decide +kernel

-- MCR-00238 | LO 3463/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20030203)
theorem rev_gen_00238 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030203 = true := by decide +kernel

-- MCR-00239 | LO 3462/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20021224)
theorem rev_gen_00239 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20021224 = true := by decide +kernel

-- MCR-00240 | LO 3460/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20021220)
theorem rev_gen_00240 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20021220 = true := by decide +kernel

end BrLaw.Achados.Mcr003
