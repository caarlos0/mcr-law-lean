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

-- MCR-00241 | LO 3440/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20021003)
theorem rev_gen_00241 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20021003 = true := by decide +kernel

-- MCR-00242 | LO 3439/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20021003)
theorem rev_gen_00242 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20021003 = true := by decide +kernel

-- MCR-00243 | LO 3438/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020925)
theorem rev_gen_00243 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020925 = true := by decide +kernel

-- MCR-00244 | LO 3436/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020911)
theorem rev_gen_00244 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020911 = true := by decide +kernel

-- MCR-00245 | LO 3429/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020906)
theorem rev_gen_00245 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020906 = true := by decide +kernel

-- MCR-00246 | LO 3427/2002 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00246_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00246 : BrLaw.avaliar rem_norma_rev_00246_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00247 | LO 3425/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020822)
theorem rev_gen_00247 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020822 = true := by decide +kernel

-- MCR-00248 | LO 3424/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020716)
theorem rev_gen_00248 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020716 = true := by decide +kernel

-- MCR-00249 | LO 3423/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020716)
theorem rev_gen_00249 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020716 = true := by decide +kernel

-- MCR-00250 | LO 3421/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020716)
theorem rev_gen_00250 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020716 = true := by decide +kernel

-- MCR-00251 | LO 3419/2002 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00251_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00251 : BrLaw.avaliar rem_norma_rev_00251_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00252 | LO 3418/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020711)
theorem rev_gen_00252 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020711 = true := by decide +kernel

-- MCR-00253 | LO 3416/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020704)
theorem rev_gen_00253 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020704 = true := by decide +kernel

-- MCR-00254 | LO 3413/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020701)
theorem rev_gen_00254 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020701 = true := by decide +kernel

-- MCR-00255 | LO 3412/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020628)
theorem rev_gen_00255 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020628 = true := by decide +kernel

-- MCR-00256 | LO 3406/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020611)
theorem rev_gen_00256 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020611 = true := by decide +kernel

-- MCR-00257 | LO 3405/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020610)
theorem rev_gen_00257 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020610 = true := by decide +kernel

-- MCR-00258 | LO 3404/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020610)
theorem rev_gen_00258 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020610 = true := by decide +kernel

-- MCR-00259 | LO 3399/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020522)
theorem rev_gen_00259 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020522 = true := by decide +kernel

-- MCR-00260 | LO 3397/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020522)
theorem rev_gen_00260 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020522 = true := by decide +kernel

-- MCR-00261 | LO 3396/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020520)
theorem rev_gen_00261 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020520 = true := by decide +kernel

-- MCR-00262 | LO 3394/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020517)
theorem rev_gen_00262 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020517 = true := by decide +kernel

-- MCR-00263 | LO 3392/2002 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00263_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00263 : BrLaw.avaliar rem_norma_rev_00263_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00264 | LO 3389/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020419)
theorem rev_gen_00264 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020419 = true := by decide +kernel

-- MCR-00265 | LO 3385/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020401)
theorem rev_gen_00265 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020401 = true := by decide +kernel

-- MCR-00266 | LO 3384/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020401)
theorem rev_gen_00266 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020401 = true := by decide +kernel

-- MCR-00267 | LO 3382/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020302)
theorem rev_gen_00267 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020302 = true := by decide +kernel

-- MCR-00268 | LO 3376/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20020114)
theorem rev_gen_00268 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020114 = true := by decide +kernel

-- MCR-00269 | LO 3375/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20011221)
theorem rev_gen_00269 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20011221 = true := by decide +kernel

-- MCR-00270 | LO 3372/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20011221)
theorem rev_gen_00270 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20011221 = true := by decide +kernel

-- MCR-00271 | LO 3372/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00271_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00271 : BrLaw.avaliar rem_norma_rev_00271_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00272 | LO 3371/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20011221)
theorem rev_gen_00272 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20011221 = true := by decide +kernel

-- MCR-00273 | LO 3370/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20011220)
theorem rev_gen_00273 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20011220 = true := by decide +kernel

-- MCR-00274 | LO 3370/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00274_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00274 : BrLaw.avaliar rem_norma_rev_00274_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00275 | LO 3369/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20011220)
theorem rev_gen_00275 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20011220 = true := by decide +kernel

-- MCR-00276 | LO 3368/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20011220)
theorem rev_gen_00276 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20011220 = true := by decide +kernel

-- MCR-00277 | LO 3359/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20011213)
theorem rev_gen_00277 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20011213 = true := by decide +kernel

-- MCR-00278 | LO 3359/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00278_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00278 : BrLaw.avaliar rem_norma_rev_00278_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00279 | LO 3358/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20011213)
theorem rev_gen_00279 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20011213 = true := by decide +kernel

-- MCR-00280 | LO 3358/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00280_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00280 : BrLaw.avaliar rem_norma_rev_00280_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00281 | LO 3352/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20011122)
theorem rev_gen_00281 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20011122 = true := by decide +kernel

-- MCR-00282 | LO 3351/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20011109)
theorem rev_gen_00282 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20011109 = true := by decide +kernel

-- MCR-00283 | LO 3350/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20011109)
theorem rev_gen_00283 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20011109 = true := by decide +kernel

-- MCR-00284 | LO 3348/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20011029)
theorem rev_gen_00284 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20011029 = true := by decide +kernel

-- MCR-00285 | LO 3347/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20011026)
theorem rev_gen_00285 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20011026 = true := by decide +kernel

-- MCR-00286 | LO 3344/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010927)
theorem rev_gen_00286 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010927 = true := by decide +kernel

-- MCR-00287 | LO 3343/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010927)
theorem rev_gen_00287 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010927 = true := by decide +kernel

-- MCR-00288 | LO 3342/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010927)
theorem rev_gen_00288 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010927 = true := by decide +kernel

-- MCR-00289 | LO 3340/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010906)
theorem rev_gen_00289 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010906 = true := by decide +kernel

-- MCR-00290 | LO 3340/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00290_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00290 : BrLaw.avaliar rem_norma_rev_00290_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00291 | LO 3339/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010906)
theorem rev_gen_00291 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010906 = true := by decide +kernel

-- MCR-00292 | LO 3338/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010906)
theorem rev_gen_00292 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010906 = true := by decide +kernel

-- MCR-00293 | LO 3338/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00293_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00293 : BrLaw.avaliar rem_norma_rev_00293_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00294 | LO 3337/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010906)
theorem rev_gen_00294 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010906 = true := by decide +kernel

-- MCR-00295 | LO 3335/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010726)
theorem rev_gen_00295 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010726 = true := by decide +kernel

-- MCR-00296 | LO 3334/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010726)
theorem rev_gen_00296 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010726 = true := by decide +kernel

-- MCR-00297 | LO 3333/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010726)
theorem rev_gen_00297 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010726 = true := by decide +kernel

-- MCR-00298 | LO 3329/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010709)
theorem rev_gen_00298 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010709 = true := by decide +kernel

-- MCR-00299 | LO 3328/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010709)
theorem rev_gen_00299 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010709 = true := by decide +kernel

-- MCR-00300 | LO 3327/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010629)
theorem rev_gen_00300 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010629 = true := by decide +kernel

-- MCR-00301 | LO 3325/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010629)
theorem rev_gen_00301 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010629 = true := by decide +kernel

-- MCR-00302 | LO 3324/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010629)
theorem rev_gen_00302 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010629 = true := by decide +kernel

-- MCR-00303 | LO 3321/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010618)
theorem rev_gen_00303 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010618 = true := by decide +kernel

-- MCR-00304 | LO 3321/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00304_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00304 : BrLaw.avaliar rem_norma_rev_00304_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00305 | LO 3320/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010618)
theorem rev_gen_00305 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010618 = true := by decide +kernel

-- MCR-00306 | LO 3319/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010618)
theorem rev_gen_00306 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010618 = true := by decide +kernel

-- MCR-00307 | LO 3318/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010607)
theorem rev_gen_00307 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010607 = true := by decide +kernel

-- MCR-00308 | LO 3317/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010607)
theorem rev_gen_00308 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010607 = true := by decide +kernel

-- MCR-00309 | LO 3316/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00309 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00310 | LO 3316/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00310_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00310 : BrLaw.avaliar rem_norma_rev_00310_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00311 | LO 3315/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00311 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00312 | LO 3315/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00312_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00312 : BrLaw.avaliar rem_norma_rev_00312_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00313 | LO 3314/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00313 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00314 | LO 3314/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00314_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00314 : BrLaw.avaliar rem_norma_rev_00314_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00315 | LO 3313/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00315 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00316 | LO 3313/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00316_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00316 : BrLaw.avaliar rem_norma_rev_00316_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00317 | LO 3312/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00317 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00318 | LO 3312/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00318_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00318 : BrLaw.avaliar rem_norma_rev_00318_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00319 | LO 3311/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00319 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00320 | LO 3310/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00320 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

end BrLaw.Achados.Mcr004
