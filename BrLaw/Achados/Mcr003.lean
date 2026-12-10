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

-- MCR-00161 | LO 3637/2005 | Remissão à norma revogada LO 3191/1999
def rem_norma_rev_00161_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00161 : BrLaw.avaliar rem_norma_rev_00161_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00162 | LO 3636/2005 | Cláusula genérica de revogação vedada após LC 107/2001 (20050908)
theorem rev_gen_00162 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20050908 = true := by decide +kernel

-- MCR-00163 | LO 3634/2005 | Cláusula genérica de revogação vedada após LC 107/2001 (20050831)
theorem rev_gen_00163 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20050831 = true := by decide +kernel

-- MCR-00164 | LO 3614/2005 | Cláusula genérica de revogação vedada após LC 107/2001 (20050524)
theorem rev_gen_00164 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20050524 = true := by decide +kernel

-- MCR-00165 | LO 3614/2005 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00165_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00165 : BrLaw.avaliar rem_norma_rev_00165_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00166 | LO 3599/2005 | Cláusula genérica de revogação vedada após LC 107/2001 (20050328)
theorem rev_gen_00166 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20050328 = true := by decide +kernel

-- MCR-00167 | LO 3593/2005 | Remissão à norma revogada LO 3395/2002
def rem_norma_rev_00167_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00167 : BrLaw.avaliar rem_norma_rev_00167_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00168 | LO 3586/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20041222)
theorem rev_gen_00168 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20041222 = true := by decide +kernel

-- MCR-00169 | LO 3585/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20041221)
theorem rev_gen_00169 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20041221 = true := by decide +kernel

-- MCR-00170 | LO 3581/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20041209)
theorem rev_gen_00170 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20041209 = true := by decide +kernel

-- MCR-00171 | LO 3575/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040827)
theorem rev_gen_00171 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040827 = true := by decide +kernel

-- MCR-00172 | LO 3569/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040812)
theorem rev_gen_00172 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040812 = true := by decide +kernel

-- MCR-00173 | LO 3566/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040730)
theorem rev_gen_00173 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040730 = true := by decide +kernel

-- MCR-00174 | LO 3565/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040730)
theorem rev_gen_00174 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040730 = true := by decide +kernel

-- MCR-00175 | LO 3559/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040701)
theorem rev_gen_00175 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040701 = true := by decide +kernel

-- MCR-00176 | LO 3554/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040617)
theorem rev_gen_00176 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040617 = true := by decide +kernel

-- MCR-00177 | LO 3552/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040617)
theorem rev_gen_00177 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040617 = true := by decide +kernel

-- MCR-00178 | LO 3545/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040507)
theorem rev_gen_00178 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040507 = true := by decide +kernel

-- MCR-00179 | LO 3544/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040506)
theorem rev_gen_00179 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040506 = true := by decide +kernel

-- MCR-00180 | LO 3544/2004 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00180_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00180 : BrLaw.avaliar rem_norma_rev_00180_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00181 | LO 3543/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040506)
theorem rev_gen_00181 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040506 = true := by decide +kernel

-- MCR-00182 | LO 3540/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040428)
theorem rev_gen_00182 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040428 = true := by decide +kernel

-- MCR-00183 | LO 3539/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040414)
theorem rev_gen_00183 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040414 = true := by decide +kernel

-- MCR-00184 | LO 3533/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040311)
theorem rev_gen_00184 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040311 = true := by decide +kernel

-- MCR-00185 | LO 3531/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040311)
theorem rev_gen_00185 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040311 = true := by decide +kernel

-- MCR-00186 | LO 3529/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040206)
theorem rev_gen_00186 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040206 = true := by decide +kernel

-- MCR-00187 | LO 3528/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040204)
theorem rev_gen_00187 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040204 = true := by decide +kernel

-- MCR-00188 | LO 3522/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20031219)
theorem rev_gen_00188 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20031219 = true := by decide +kernel

-- MCR-00189 | LO 3520/2003 | Remissão à norma revogada LO 3216/1999
def rem_norma_rev_00189_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00189 : BrLaw.avaliar rem_norma_rev_00189_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00190 | LO 3520/2003 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00190_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00190 : BrLaw.avaliar rem_norma_rev_00190_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00191 | LO 3517/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20031209)
theorem rev_gen_00191 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20031209 = true := by decide +kernel

-- MCR-00192 | LO 3516/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20031208)
theorem rev_gen_00192 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20031208 = true := by decide +kernel

-- MCR-00193 | LO 3511/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20031030)
theorem rev_gen_00193 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20031030 = true := by decide +kernel

-- MCR-00194 | LO 3509/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030926)
theorem rev_gen_00194 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030926 = true := by decide +kernel

-- MCR-00195 | LO 3506/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030905)
theorem rev_gen_00195 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030905 = true := by decide +kernel

-- MCR-00196 | LO 3504/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030905)
theorem rev_gen_00196 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030905 = true := by decide +kernel

-- MCR-00197 | LO 3503/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030902)
theorem rev_gen_00197 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030902 = true := by decide +kernel

-- MCR-00198 | LO 3502/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030902)
theorem rev_gen_00198 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030902 = true := by decide +kernel

-- MCR-00199 | LO 3501/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030902)
theorem rev_gen_00199 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030902 = true := by decide +kernel

-- MCR-00200 | LO 3499/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030820)
theorem rev_gen_00200 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030820 = true := by decide +kernel

-- MCR-00201 | LO 3497/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030724)
theorem rev_gen_00201 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030724 = true := by decide +kernel

-- MCR-00202 | LO 3493/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030709)
theorem rev_gen_00202 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030709 = true := by decide +kernel

-- MCR-00203 | LO 3491/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030709)
theorem rev_gen_00203 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030709 = true := by decide +kernel

-- MCR-00204 | LO 3482/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030515)
theorem rev_gen_00204 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030515 = true := by decide +kernel

-- MCR-00205 | LO 3479/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030429)
theorem rev_gen_00205 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030429 = true := by decide +kernel

-- MCR-00206 | LO 3476/2003 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00206_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00206 : BrLaw.avaliar rem_norma_rev_00206_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00207 | LO 3473/2003 | Remissão à norma revogada LO 3439/2002
def rem_norma_rev_00207_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00207 : BrLaw.avaliar rem_norma_rev_00207_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00208 | LO 3473/2003 | Remissão à norma revogada LO 3439/2002
def rem_norma_rev_00208_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00208 : BrLaw.avaliar rem_norma_rev_00208_alvo ⟨1, 200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00209 | LO 3470/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030314)
theorem rev_gen_00209 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030314 = true := by decide +kernel

-- MCR-00210 | LO 3469/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030314)
theorem rev_gen_00210 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030314 = true := by decide +kernel

-- MCR-00211 | LO 3466/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030217)
theorem rev_gen_00211 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030217 = true := by decide +kernel

-- MCR-00212 | LO 3464/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20030203)
theorem rev_gen_00212 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030203 = true := by decide +kernel

-- MCR-00213 | LO 3463/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20030203)
theorem rev_gen_00213 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030203 = true := by decide +kernel

-- MCR-00214 | LO 3462/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20021224)
theorem rev_gen_00214 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20021224 = true := by decide +kernel

-- MCR-00215 | LO 3460/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20021220)
theorem rev_gen_00215 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20021220 = true := by decide +kernel

-- MCR-00216 | LO 3455/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20021220)
theorem rev_gen_00216 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20021220 = true := by decide +kernel

-- MCR-00217 | LO 3452/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20021218)
theorem rev_gen_00217 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20021218 = true := by decide +kernel

-- MCR-00218 | LO 3452/2002 | Remissão à norma revogada LO 2463/1991
def rem_norma_rev_00218_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00218 : BrLaw.avaliar rem_norma_rev_00218_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00219 | LO 3461/2002 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00219_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00219 : BrLaw.avaliar rem_norma_rev_00219_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00220 | LO 3447/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20021213)
theorem rev_gen_00220 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20021213 = true := by decide +kernel

-- MCR-00221 | LO 3445/2002 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00221_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00221 : BrLaw.avaliar rem_norma_rev_00221_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00222 | LO 3443/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20021017)
theorem rev_gen_00222 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20021017 = true := by decide +kernel

-- MCR-00223 | LO 3441/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20021003)
theorem rev_gen_00223 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20021003 = true := by decide +kernel

-- MCR-00224 | LO 3440/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20021003)
theorem rev_gen_00224 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20021003 = true := by decide +kernel

-- MCR-00225 | LO 3439/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20021003)
theorem rev_gen_00225 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20021003 = true := by decide +kernel

-- MCR-00226 | LO 3438/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020925)
theorem rev_gen_00226 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020925 = true := by decide +kernel

-- MCR-00227 | LO 3436/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020911)
theorem rev_gen_00227 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020911 = true := by decide +kernel

-- MCR-00228 | LO 3429/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020906)
theorem rev_gen_00228 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020906 = true := by decide +kernel

-- MCR-00229 | LO 3427/2002 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00229_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00229 : BrLaw.avaliar rem_norma_rev_00229_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00230 | LO 3425/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020822)
theorem rev_gen_00230 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020822 = true := by decide +kernel

-- MCR-00231 | LO 3424/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020716)
theorem rev_gen_00231 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020716 = true := by decide +kernel

-- MCR-00232 | LO 3423/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020716)
theorem rev_gen_00232 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020716 = true := by decide +kernel

-- MCR-00233 | LO 3421/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020716)
theorem rev_gen_00233 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020716 = true := by decide +kernel

-- MCR-00234 | LO 3419/2002 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00234_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00234 : BrLaw.avaliar rem_norma_rev_00234_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00235 | LO 3418/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020711)
theorem rev_gen_00235 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020711 = true := by decide +kernel

-- MCR-00236 | LO 3416/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020704)
theorem rev_gen_00236 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020704 = true := by decide +kernel

-- MCR-00237 | LO 3413/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020701)
theorem rev_gen_00237 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020701 = true := by decide +kernel

-- MCR-00238 | LO 3412/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020628)
theorem rev_gen_00238 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020628 = true := by decide +kernel

-- MCR-00239 | LO 3406/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020611)
theorem rev_gen_00239 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020611 = true := by decide +kernel

-- MCR-00240 | LO 3405/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020610)
theorem rev_gen_00240 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020610 = true := by decide +kernel

end BrLaw.Achados.Mcr003
