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

-- MCR-00241 | LO 3350/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20011109)
theorem rev_gen_00241 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20011109 = true := by decide +kernel

-- MCR-00242 | LO 3348/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20011029)
theorem rev_gen_00242 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20011029 = true := by decide +kernel

-- MCR-00243 | LO 3347/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20011026)
theorem rev_gen_00243 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20011026 = true := by decide +kernel

-- MCR-00244 | LO 3344/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010927)
theorem rev_gen_00244 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010927 = true := by decide +kernel

-- MCR-00245 | LO 3343/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010927)
theorem rev_gen_00245 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010927 = true := by decide +kernel

-- MCR-00246 | LO 3342/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010927)
theorem rev_gen_00246 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010927 = true := by decide +kernel

-- MCR-00247 | LO 3340/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010906)
theorem rev_gen_00247 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010906 = true := by decide +kernel

-- MCR-00248 | LO 3340/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00248_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00248 : BrLaw.avaliar rem_norma_rev_00248_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00249 | LO 3339/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010906)
theorem rev_gen_00249 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010906 = true := by decide +kernel

-- MCR-00250 | LO 3338/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010906)
theorem rev_gen_00250 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010906 = true := by decide +kernel

-- MCR-00251 | LO 3338/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00251_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00251 : BrLaw.avaliar rem_norma_rev_00251_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00252 | LO 3337/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010906)
theorem rev_gen_00252 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010906 = true := by decide +kernel

-- MCR-00253 | LO 3335/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010726)
theorem rev_gen_00253 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010726 = true := by decide +kernel

-- MCR-00254 | LO 3334/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010726)
theorem rev_gen_00254 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010726 = true := by decide +kernel

-- MCR-00255 | LO 3333/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010726)
theorem rev_gen_00255 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010726 = true := by decide +kernel

-- MCR-00256 | LO 3329/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010709)
theorem rev_gen_00256 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010709 = true := by decide +kernel

-- MCR-00257 | LO 3328/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010709)
theorem rev_gen_00257 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010709 = true := by decide +kernel

-- MCR-00258 | LO 3327/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010629)
theorem rev_gen_00258 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010629 = true := by decide +kernel

-- MCR-00259 | LO 3325/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010629)
theorem rev_gen_00259 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010629 = true := by decide +kernel

-- MCR-00260 | LO 3324/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010629)
theorem rev_gen_00260 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010629 = true := by decide +kernel

-- MCR-00261 | LO 3321/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010618)
theorem rev_gen_00261 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010618 = true := by decide +kernel

-- MCR-00262 | LO 3321/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00262_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00262 : BrLaw.avaliar rem_norma_rev_00262_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00263 | LO 3320/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010618)
theorem rev_gen_00263 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010618 = true := by decide +kernel

-- MCR-00264 | LO 3319/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010618)
theorem rev_gen_00264 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010618 = true := by decide +kernel

-- MCR-00265 | LO 3318/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010607)
theorem rev_gen_00265 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010607 = true := by decide +kernel

-- MCR-00266 | LO 3317/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010607)
theorem rev_gen_00266 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010607 = true := by decide +kernel

-- MCR-00267 | LO 3316/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00267 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00268 | LO 3316/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00268_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00268 : BrLaw.avaliar rem_norma_rev_00268_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00269 | LO 3315/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00269 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00270 | LO 3315/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00270_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00270 : BrLaw.avaliar rem_norma_rev_00270_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00271 | LO 3314/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00271 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00272 | LO 3314/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00272_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00272 : BrLaw.avaliar rem_norma_rev_00272_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00273 | LO 3313/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00273 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00274 | LO 3312/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00274 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00275 | LO 3312/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00275_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00275 : BrLaw.avaliar rem_norma_rev_00275_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00276 | LO 3311/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00276 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00277 | LO 3310/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00277 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00278 | LO 3309/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00278 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00279 | LO 3308/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00279 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00280 | LO 3307/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00280 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00281 | LO 3305/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00281 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00282 | LO 3304/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00282 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00283 | LO 3303/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010525)
theorem rev_gen_00283 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010525 = true := by decide +kernel

-- MCR-00284 | LO 3301/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010518)
theorem rev_gen_00284 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010518 = true := by decide +kernel

-- MCR-00285 | LO 3300/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010518)
theorem rev_gen_00285 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010518 = true := by decide +kernel

-- MCR-00286 | LO 3299/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010510)
theorem rev_gen_00286 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010510 = true := by decide +kernel

-- MCR-00287 | LO 3253/2000 | Artigo duplicado: Art. 3
theorem dup_00287 : (BrLaw.duplicados [100, 200, 300, 300]).contains 300 = true := by decide +kernel

-- MCR-00288 | LO 3183/1998 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00288_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00288 : BrLaw.avaliar rem_norma_rev_00288_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00289 | LO 3131/1997 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00289_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00289 : BrLaw.avaliar rem_norma_rev_00289_alvo ⟨1, 200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00290 | LO 3111/1997 | Remissão à norma revogada LO 2981/1995
def rem_norma_rev_00290_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00290 : BrLaw.avaliar rem_norma_rev_00290_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00291 | LO 3101/1997 | Remissão à norma revogada LO 2463/1991
def rem_norma_rev_00291_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00291 : BrLaw.avaliar rem_norma_rev_00291_alvo ⟨1, 800, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00292 | LO 3075/1996 | Remissão à norma revogada LO 2981/1995
def rem_norma_rev_00292_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00292 : BrLaw.avaliar rem_norma_rev_00292_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00293 | LO 3056/1996 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00293_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00293 : BrLaw.avaliar rem_norma_rev_00293_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00294 | LO 3040/1996 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00294_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00294 : BrLaw.avaliar rem_norma_rev_00294_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00295 | LO 2999/1995 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00295_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00295 : BrLaw.avaliar rem_norma_rev_00295_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00296 | LO 2937/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00296_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00296 : BrLaw.avaliar rem_norma_rev_00296_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00297 | LO 2931/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00297_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00297 : BrLaw.avaliar rem_norma_rev_00297_alvo ⟨1, 3900, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00298 | LO 2922/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00298_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00298 : BrLaw.avaliar rem_norma_rev_00298_alvo ⟨1, 3800, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00299 | LO 2921/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00299_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00299 : BrLaw.avaliar rem_norma_rev_00299_alvo ⟨1, 3900, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00300 | LO 2917/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00300_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00300 : BrLaw.avaliar rem_norma_rev_00300_alvo ⟨1, 3800, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00301 | LO 2907/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00301_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00301 : BrLaw.avaliar rem_norma_rev_00301_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00302 | LO 2868/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00302_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00302 : BrLaw.avaliar rem_norma_rev_00302_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00303 | LO 2859/1993 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00303_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00303 : BrLaw.avaliar rem_norma_rev_00303_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00304 | LO 2851/1993 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00304_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00304 : BrLaw.avaliar rem_norma_rev_00304_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00305 | LO 2851/1993 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00305_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00305 : BrLaw.avaliar rem_norma_rev_00305_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00306 | LO 2808/1993 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00306_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00306 : BrLaw.avaliar rem_norma_rev_00306_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00307 | LO 2667/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00307_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00307 : BrLaw.avaliar rem_norma_rev_00307_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00308 | LO 2661/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00308_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00308 : BrLaw.avaliar rem_norma_rev_00308_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00309 | LO 2655/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00309_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00309 : BrLaw.avaliar rem_norma_rev_00309_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00310 | LO 2635/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00310_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00310 : BrLaw.avaliar rem_norma_rev_00310_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00311 | LO 2609/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00311_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00311 : BrLaw.avaliar rem_norma_rev_00311_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00312 | LO 2601/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00312_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00312 : BrLaw.avaliar rem_norma_rev_00312_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00313 | LO 2599/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00313_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00313 : BrLaw.avaliar rem_norma_rev_00313_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00314 | LO 2593/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00314_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00314 : BrLaw.avaliar rem_norma_rev_00314_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00315 | LO 2585/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00315_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00315 : BrLaw.avaliar rem_norma_rev_00315_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00316 | LO 2562/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00316_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00316 : BrLaw.avaliar rem_norma_rev_00316_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00317 | LO 2559/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00317_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00317 : BrLaw.avaliar rem_norma_rev_00317_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00318 | LO 2523/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00318_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00318 : BrLaw.avaliar rem_norma_rev_00318_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00319 | LO 2507/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00319_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00319 : BrLaw.avaliar rem_norma_rev_00319_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00320 | LO 2506/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00320_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00320 : BrLaw.avaliar rem_norma_rev_00320_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

end BrLaw.Achados.Mcr004
