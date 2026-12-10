import BrLaw.Model
import BrLaw.Texto
import BrLaw.Historico
import BrLaw.Regras

/-!
# BrLaw.Achados.Mcr004

Arquivo gerado automaticamente por `scripts/gen_lean.py`.
Cada achado possui um teorema verificado pelo kernel (`decide +kernel`).
-/
namespace BrLaw.Achados.Mcr004

-- MCR-00241 | LO 3773/2007 | Palavra repetida: "do do"
theorem rep_00241 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00242 | LO 3771/2007 | Palavra repetida: "do do"
theorem rep_00242 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00243 | LO 3770/2007 | Palavra repetida: "do do"
theorem rep_00243 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00244 | LO 3769/2007 | Palavra repetida: "erre erre"
theorem rep_00244 : BrLaw.Texto.palavrasRepetidas ["erre", "erre"] = [0] := by decide +kernel

-- MCR-00245 | LO 3761/2007 | Palavra repetida: "do do"
theorem rep_00245 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00246 | LO 3758/2007 | Palavra repetida: "do do"
theorem rep_00246 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00247 | LO 3751/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20070419)
theorem rev_gen_00247 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20070419 = true := by decide +kernel

-- MCR-00248 | LO 3750/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20070419)
theorem rev_gen_00248 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20070419 = true := by decide +kernel

-- MCR-00249 | LO 3749/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20070419)
theorem rev_gen_00249 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20070419 = true := by decide +kernel

-- MCR-00250 | LO 3748/2007 | Remissão à norma revogada LO 3064/1996
def rem_norma_rev_00250_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00250 : BrLaw.avaliar rem_norma_rev_00250_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00251 | LO 3739/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20070316)
theorem rev_gen_00251 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20070316 = true := by decide +kernel

-- MCR-00252 | LO 3735/2007 | Palavra repetida: "do do"
theorem rep_00252 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00253 | LO 3847/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20070215)
theorem rev_gen_00253 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20070215 = true := by decide +kernel

-- MCR-00254 | LO 3732/2007 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00254_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00254 : BrLaw.avaliar rem_norma_rev_00254_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00255 | LO 3730/2006 | Cláusula genérica de revogação vedada após LC 107/2001 (20061228)
theorem rev_gen_00255 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20061228 = true := by decide +kernel

-- MCR-00256 | LO 3729/2006 | Palavra repetida: "do do"
theorem rep_00256 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00257 | LO 3726/2006 | Remissão à norma revogada LO 2439/1991
def rem_norma_rev_00257_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00257 : BrLaw.avaliar rem_norma_rev_00257_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00258 | LO 3706/2006 | Cláusula genérica de revogação vedada após LC 107/2001 (20061011)
theorem rev_gen_00258 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20061011 = true := by decide +kernel

-- MCR-00259 | LO 3685/2006 | Cláusula genérica de revogação vedada após LC 107/2001 (20060620)
theorem rev_gen_00259 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20060620 = true := by decide +kernel

-- MCR-00260 | LO 3681/2006 | Remissão à norma revogada LO 3577/2004
def rem_norma_rev_00260_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00260 : BrLaw.avaliar rem_norma_rev_00260_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00261 | LO 3679/2006 | Artigo duplicado: Art. 8
theorem dup_00261 : (BrLaw.duplicados [200, 300, 400, 600, 700, 800, 800]).contains 800 = true := by decide +kernel

-- MCR-00262 | LO 3675/2006 | Cláusula genérica de revogação vedada após LC 107/2001 (20060525)
theorem rev_gen_00262 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20060525 = true := by decide +kernel

-- MCR-00263 | LO 3674/2006 | Remissão à norma revogada LO 3166/1998
def rem_norma_rev_00263_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00263 : BrLaw.avaliar rem_norma_rev_00263_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00264 | LO 3672/2006 | Cláusula genérica de revogação vedada após LC 107/2001 (20060427)
theorem rev_gen_00264 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20060427 = true := by decide +kernel

-- MCR-00265 | LO 3661/2006 | Cláusula genérica de revogação vedada após LC 107/2001 (20060216)
theorem rev_gen_00265 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20060216 = true := by decide +kernel

-- MCR-00266 | LO 3658/2005 | Cláusula genérica de revogação vedada após LC 107/2001 (20051227)
theorem rev_gen_00266 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20051227 = true := by decide +kernel

-- MCR-00267 | LO 3657/2005 | Cláusula genérica de revogação vedada após LC 107/2001 (20051227)
theorem rev_gen_00267 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20051227 = true := by decide +kernel

-- MCR-00268 | LO 3644/2005 | Cláusula genérica de revogação vedada após LC 107/2001 (20051212)
theorem rev_gen_00268 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20051212 = true := by decide +kernel

-- MCR-00269 | LO 3638/2005 | Cláusula genérica de revogação vedada após LC 107/2001 (20050921)
theorem rev_gen_00269 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20050921 = true := by decide +kernel

-- MCR-00270 | LO 3637/2005 | Remissão à norma revogada LO 3191/1999
def rem_norma_rev_00270_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00270 : BrLaw.avaliar rem_norma_rev_00270_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00271 | LO 3636/2005 | Cláusula genérica de revogação vedada após LC 107/2001 (20050908)
theorem rev_gen_00271 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20050908 = true := by decide +kernel

-- MCR-00272 | LO 3634/2005 | Cláusula genérica de revogação vedada após LC 107/2001 (20050831)
theorem rev_gen_00272 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20050831 = true := by decide +kernel

-- MCR-00273 | LO 3631/2005 | Remissão à norma revogada LO 3528/2004
def rem_norma_rev_00273_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00273 : BrLaw.avaliar rem_norma_rev_00273_alvo ⟨1, 100, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00274 | LO 3630/2005 | Artigo duplicado: Art. 8
theorem dup_00274 : (BrLaw.duplicados [115, 200, 300, 400, 601, 800, 900, 1000, 1200, 1300, 1400, 1500, 800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2700, 2800, 2900, 3001, 3200, 3515, 3600, 3800, 4000, 4100, 4300]).contains 800 = true := by decide +kernel

-- MCR-00275 | LO 3628/2005 | Remissão à norma revogada LO 3304/2001
def rem_norma_rev_00275_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00275 : BrLaw.avaliar rem_norma_rev_00275_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00276 | LO 3622/2005 | Art. 5 não encontrado em LO 3259/2000
def rem_art_inex_00276_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node .leaf { num := 200, revogado := false, paragrafosEnumerados := true, paragrafos := (.node .leaf 1 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00276 : BrLaw.avaliar rem_art_inex_00276_alvo ⟨1, 500, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00277 | LO 3614/2005 | Cláusula genérica de revogação vedada após LC 107/2001 (20050524)
theorem rev_gen_00277 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20050524 = true := by decide +kernel

-- MCR-00278 | LO 3614/2005 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00278_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00278 : BrLaw.avaliar rem_norma_rev_00278_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00279 | LO 3599/2005 | Cláusula genérica de revogação vedada após LC 107/2001 (20050328)
theorem rev_gen_00279 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20050328 = true := by decide +kernel

-- MCR-00280 | LO 3593/2005 | Remissão à norma revogada LO 3395/2002
def rem_norma_rev_00280_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00280 : BrLaw.avaliar rem_norma_rev_00280_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00281 | LO 3588/2005 | Artigo duplicado: Art. 4
theorem dup_00281 : (BrLaw.duplicados [100, 200, 400, 400]).contains 400 = true := by decide +kernel

-- MCR-00282 | LO 3586/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20041222)
theorem rev_gen_00282 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20041222 = true := by decide +kernel

-- MCR-00283 | LO 3585/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20041221)
theorem rev_gen_00283 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20041221 = true := by decide +kernel

-- MCR-00284 | LO 3582/2004 | Palavra repetida: "de de"
theorem rep_00284 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00285 | LO 3581/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20041209)
theorem rev_gen_00285 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20041209 = true := by decide +kernel

-- MCR-00286 | LO 3576/2004 | Remissão à norma revogada LO 3528/2004
def rem_norma_rev_00286_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00286 : BrLaw.avaliar rem_norma_rev_00286_alvo ⟨1, 100, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00287 | LO 3575/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040827)
theorem rev_gen_00287 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040827 = true := by decide +kernel

-- MCR-00288 | LO 3569/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040812)
theorem rev_gen_00288 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040812 = true := by decide +kernel

-- MCR-00289 | LO 3566/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040730)
theorem rev_gen_00289 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040730 = true := by decide +kernel

-- MCR-00290 | LO 3565/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040730)
theorem rev_gen_00290 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040730 = true := by decide +kernel

-- MCR-00291 | LO 3562/2004 | Artigo duplicado: Art. 2
theorem dup_00291 : (BrLaw.duplicados [115, 200, 300, 400, 200, 500, 601, 701, 800, 900, 1000, 1200, 1300, 1400, 1500, 1600, 1700, 1900, 2000, 2100, 2200, 2300, 2400, 2600, 2700, 2800, 2900, 3000, 3100, 3200, 3300, 3400, 3500, 3600, 3700, 3800, 3900, 4000, 4200, 4400]).contains 200 = true := by decide +kernel

-- MCR-00292 | LO 3559/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040701)
theorem rev_gen_00292 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040701 = true := by decide +kernel

-- MCR-00293 | LO 3554/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040617)
theorem rev_gen_00293 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040617 = true := by decide +kernel

-- MCR-00294 | LO 3552/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040617)
theorem rev_gen_00294 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040617 = true := by decide +kernel

-- MCR-00295 | LO 3545/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040507)
theorem rev_gen_00295 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040507 = true := by decide +kernel

-- MCR-00296 | LO 3544/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040506)
theorem rev_gen_00296 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040506 = true := by decide +kernel

-- MCR-00297 | LO 3544/2004 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00297_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00297 : BrLaw.avaliar rem_norma_rev_00297_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00298 | LO 3543/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040506)
theorem rev_gen_00298 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040506 = true := by decide +kernel

-- MCR-00299 | LO 3540/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040428)
theorem rev_gen_00299 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040428 = true := by decide +kernel

-- MCR-00300 | LO 3539/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040414)
theorem rev_gen_00300 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040414 = true := by decide +kernel

-- MCR-00301 | LO 3533/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040311)
theorem rev_gen_00301 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040311 = true := by decide +kernel

-- MCR-00302 | LO 3531/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040311)
theorem rev_gen_00302 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040311 = true := by decide +kernel

-- MCR-00303 | LO 3530/2004 | Palavra repetida: "do do"
theorem rep_00303 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00304 | LO 3529/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040206)
theorem rev_gen_00304 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040206 = true := by decide +kernel

-- MCR-00305 | LO 3528/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040204)
theorem rev_gen_00305 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040204 = true := by decide +kernel

-- MCR-00306 | LO 3522/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20031219)
theorem rev_gen_00306 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20031219 = true := by decide +kernel

-- MCR-00307 | LO 3520/2003 | Remissão à norma revogada LO 3216/1999
def rem_norma_rev_00307_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00307 : BrLaw.avaliar rem_norma_rev_00307_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00308 | LO 3520/2003 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00308_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00308 : BrLaw.avaliar rem_norma_rev_00308_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00309 | LO 3517/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20031209)
theorem rev_gen_00309 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20031209 = true := by decide +kernel

-- MCR-00310 | LO 3516/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20031208)
theorem rev_gen_00310 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20031208 = true := by decide +kernel

-- MCR-00311 | LO 3511/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20031030)
theorem rev_gen_00311 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20031030 = true := by decide +kernel

-- MCR-00312 | LO 3509/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030926)
theorem rev_gen_00312 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030926 = true := by decide +kernel

-- MCR-00313 | LO 3506/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030905)
theorem rev_gen_00313 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030905 = true := by decide +kernel

-- MCR-00314 | LO 3504/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030905)
theorem rev_gen_00314 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030905 = true := by decide +kernel

-- MCR-00315 | LO 3503/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030902)
theorem rev_gen_00315 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030902 = true := by decide +kernel

-- MCR-00316 | LO 3502/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030902)
theorem rev_gen_00316 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030902 = true := by decide +kernel

-- MCR-00317 | LO 3501/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030902)
theorem rev_gen_00317 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030902 = true := by decide +kernel

-- MCR-00318 | LO 3499/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030820)
theorem rev_gen_00318 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030820 = true := by decide +kernel

-- MCR-00319 | LO 3497/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030724)
theorem rev_gen_00319 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030724 = true := by decide +kernel

-- MCR-00320 | LO 3494/2003 | Artigo duplicado: Art. 12
theorem dup_00320 : (BrLaw.duplicados [300, 515, 1200, 615, 701, 815, 900, 1000, 1100, 1200, 1200, 1400, 1600, 1700, 1800, 1900, 2100, 2300, 2500, 3015, 3100, 3200, 3300, 3400, 3900, 4100, 4300, 4400, 4500]).contains 1200 = true := by decide +kernel

end BrLaw.Achados.Mcr004
