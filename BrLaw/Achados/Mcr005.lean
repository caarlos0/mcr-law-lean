import BrLaw.Model
import BrLaw.Texto
import BrLaw.Historico
import BrLaw.Regras

/-!
# BrLaw.Achados.Mcr005

Arquivo gerado automaticamente por `scripts/gen_lean.py`.
Cada achado possui um teorema verificado pelo kernel (`decide +kernel`).
-/
namespace BrLaw.Achados.Mcr005

-- MCR-00321 | LO 3329/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010709)
theorem rev_gen_00321 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010709 = true := by decide +kernel

-- MCR-00322 | LO 3328/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010709)
theorem rev_gen_00322 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010709 = true := by decide +kernel

-- MCR-00323 | LO 3327/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010629)
theorem rev_gen_00323 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010629 = true := by decide +kernel

-- MCR-00324 | LO 3325/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010629)
theorem rev_gen_00324 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010629 = true := by decide +kernel

-- MCR-00325 | LO 3324/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010629)
theorem rev_gen_00325 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010629 = true := by decide +kernel

-- MCR-00326 | LO 3321/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010618)
theorem rev_gen_00326 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010618 = true := by decide +kernel

-- MCR-00327 | LO 3321/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00327_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00327 : BrLaw.avaliar rem_norma_rev_00327_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00328 | LO 3320/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010618)
theorem rev_gen_00328 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010618 = true := by decide +kernel

-- MCR-00329 | LO 3319/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010618)
theorem rev_gen_00329 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010618 = true := by decide +kernel

-- MCR-00330 | LO 3318/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010607)
theorem rev_gen_00330 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010607 = true := by decide +kernel

-- MCR-00331 | LO 3317/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010607)
theorem rev_gen_00331 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010607 = true := by decide +kernel

-- MCR-00332 | LO 3316/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00332 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00333 | LO 3316/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00333_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00333 : BrLaw.avaliar rem_norma_rev_00333_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00334 | LO 3315/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00334 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00335 | LO 3315/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00335_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00335 : BrLaw.avaliar rem_norma_rev_00335_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00336 | LO 3314/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00336 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00337 | LO 3314/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00337_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00337 : BrLaw.avaliar rem_norma_rev_00337_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00338 | LO 3313/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00338 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00339 | LO 3313/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00339_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00339 : BrLaw.avaliar rem_norma_rev_00339_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00340 | LO 3312/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00340 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00341 | LO 3312/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00341_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00341 : BrLaw.avaliar rem_norma_rev_00341_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00342 | LO 3311/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00342 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00343 | LO 3310/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00343 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00344 | LO 3309/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00344 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00345 | LO 3308/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00345 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00346 | LO 3307/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00346 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00347 | LO 3305/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00347 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00348 | LO 3304/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00348 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00349 | LO 3303/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010525)
theorem rev_gen_00349 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010525 = true := by decide +kernel

-- MCR-00350 | LO 3301/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010518)
theorem rev_gen_00350 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010518 = true := by decide +kernel

-- MCR-00351 | LO 3300/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010518)
theorem rev_gen_00351 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010518 = true := by decide +kernel

-- MCR-00352 | LO 3299/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010510)
theorem rev_gen_00352 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010510 = true := by decide +kernel

-- MCR-00353 | LO 3253/2000 | Artigo duplicado: Art. 3
theorem dup_00353 : (BrLaw.duplicados [100, 200, 300, 300]).contains 300 = true := by decide +kernel

-- MCR-00354 | LO 3215/1999 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00354_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00354 : BrLaw.avaliar rem_norma_rev_00354_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00355 | LO 3197/1999 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00355_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00355 : BrLaw.avaliar rem_norma_rev_00355_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00356 | LO 3183/1998 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00356_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00356 : BrLaw.avaliar rem_norma_rev_00356_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00357 | LO 3174/1998 | Remissão à norma revogada LO 3088/1997
def rem_norma_rev_00357_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00357 : BrLaw.avaliar rem_norma_rev_00357_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00358 | LO 3174/1998 | Remissão à norma revogada LO 3088/1997
def rem_norma_rev_00358_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00358 : BrLaw.avaliar rem_norma_rev_00358_alvo ⟨1, 300, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00359 | LO 3131/1997 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00359_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00359 : BrLaw.avaliar rem_norma_rev_00359_alvo ⟨1, 200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00360 | LO 3111/1997 | Remissão à norma revogada LO 2981/1995
def rem_norma_rev_00360_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00360 : BrLaw.avaliar rem_norma_rev_00360_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00361 | LO 3101/1997 | Remissão à norma revogada LO 2463/1991
def rem_norma_rev_00361_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00361 : BrLaw.avaliar rem_norma_rev_00361_alvo ⟨1, 800, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00362 | LO 3075/1996 | Remissão à norma revogada LO 2981/1995
def rem_norma_rev_00362_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00362 : BrLaw.avaliar rem_norma_rev_00362_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00363 | LO 3063/1996 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00363_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00363 : BrLaw.avaliar rem_norma_rev_00363_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00364 | LO 3056/1996 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00364_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00364 : BrLaw.avaliar rem_norma_rev_00364_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00365 | LO 3040/1996 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00365_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00365 : BrLaw.avaliar rem_norma_rev_00365_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00366 | LO 2999/1995 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00366_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00366 : BrLaw.avaliar rem_norma_rev_00366_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00367 | LO 2939/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00367_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00367 : BrLaw.avaliar rem_norma_rev_00367_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00368 | LO 2937/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00368_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00368 : BrLaw.avaliar rem_norma_rev_00368_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00369 | LO 2934/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00369_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00369 : BrLaw.avaliar rem_norma_rev_00369_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00370 | LO 2931/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00370_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00370 : BrLaw.avaliar rem_norma_rev_00370_alvo ⟨1, 3900, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00371 | LO 2922/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00371_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00371 : BrLaw.avaliar rem_norma_rev_00371_alvo ⟨1, 3800, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00372 | LO 2921/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00372_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00372 : BrLaw.avaliar rem_norma_rev_00372_alvo ⟨1, 3900, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00373 | LO 2917/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00373_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00373 : BrLaw.avaliar rem_norma_rev_00373_alvo ⟨1, 3800, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00374 | LO 2915/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00374_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00374 : BrLaw.avaliar rem_norma_rev_00374_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00375 | LO 2907/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00375_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00375 : BrLaw.avaliar rem_norma_rev_00375_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00376 | LO 2891/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00376_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00376 : BrLaw.avaliar rem_norma_rev_00376_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00377 | LO 2882/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00377_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00377 : BrLaw.avaliar rem_norma_rev_00377_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00378 | LO 2868/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00378_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00378 : BrLaw.avaliar rem_norma_rev_00378_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00379 | LO 2859/1993 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00379_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00379 : BrLaw.avaliar rem_norma_rev_00379_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00380 | LO 2851/1993 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00380_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00380 : BrLaw.avaliar rem_norma_rev_00380_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00381 | LO 2851/1993 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00381_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00381 : BrLaw.avaliar rem_norma_rev_00381_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00382 | LO 2808/1993 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00382_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00382 : BrLaw.avaliar rem_norma_rev_00382_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00383 | LO 2796/1993 | Remissão à norma revogada LO 1358/1980
def rem_norma_rev_00383_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00383 : BrLaw.avaliar rem_norma_rev_00383_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00384 | LO 2795/1993 | Artigo duplicado: Art. 40
theorem dup_00384 : (BrLaw.duplicados [4000, 9900, 4000]).contains 4000 = true := by decide +kernel

-- MCR-00385 | LO 2730/1992 | Artigo duplicado: Art. 48
theorem dup_00385 : (BrLaw.duplicados [4800, 4800]).contains 4800 = true := by decide +kernel

-- MCR-00386 | LO 2698/1992 | Palavra repetida: "de de"
theorem rep_00386 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00387 | LO 2671/1992 | Palavra repetida: "de de"
theorem rep_00387 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00388 | LO 2667/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00388_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00388 : BrLaw.avaliar rem_norma_rev_00388_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00389 | LO 2661/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00389_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00389 : BrLaw.avaliar rem_norma_rev_00389_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00390 | LO 2655/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00390_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00390 : BrLaw.avaliar rem_norma_rev_00390_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00391 | LO 2635/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00391_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00391 : BrLaw.avaliar rem_norma_rev_00391_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00392 | LO 2628/1992 | Art. 128 declara Parágrafo único e parágrafo numerado (LC 95/1998, art. 10, II)
theorem par_conf_00392 : BrLaw.Regras.conflitoParagrafoUnico [1, 100, 200] = true := by decide +kernel

-- MCR-00393 | LO 2628/1992 | Artigo duplicado: Art. 68, Art. 128, Art. 135, Art. 145
theorem dup_00393 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2600, 2700, 2800, 2900, 3000, 3100, 3200, 3300, 3400, 3500, 3600, 3700, 3800, 3900, 4000, 4100, 4200, 4300, 4400, 4500, 4600, 4700, 4800, 4900, 5000, 5100, 5200, 5300, 5400, 5500, 5600, 5700, 5800, 5900, 6000, 6100, 6200, 6300, 6400, 6500, 6800, 6700, 6800, 6900, 7000, 7100, 7200, 7300, 7400, 7500, 7700, 7800, 7900, 8000, 8100, 8200, 8300, 8400, 8500, 8600, 8700, 8800, 8900, 9000, 9100, 9200, 9300, 9400, 9500, 9600, 9700, 9800, 9900, 10000, 10100, 10200, 10300, 10400, 10500, 10600, 10700, 10800, 10900, 11000, 11100, 11200, 11300, 11400, 11500, 11600, 11700, 11800, 11900, 12000, 12100, 12200, 12300, 12400, 12500, 12800, 12700, 12800, 12900, 13000, 13100, 13500, 13300, 13400, 13500, 13600, 13700, 13800, 13900, 14000, 14100, 14500, 14300, 14400, 14500, 14600, 14700, 14800, 14900, 15000, 15100, 15200, 15300, 15400, 15500, 15600, 15700, 15800, 15900, 16000, 16100, 16200, 16300, 16400, 16500, 16600, 16700, 16800]).contains 6800 = true := by decide +kernel

-- MCR-00394 | LO 2625/1992 | Art. 5 declara Parágrafo único e parágrafo numerado (LC 95/1998, art. 10, II)
theorem par_conf_00394 : BrLaw.Regras.conflitoParagrafoUnico [1, 100, 200, 300] = true := by decide +kernel

-- MCR-00395 | LO 2609/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00395_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00395 : BrLaw.avaliar rem_norma_rev_00395_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00396 | LO 2601/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00396_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00396 : BrLaw.avaliar rem_norma_rev_00396_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00397 | LO 2599/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00397_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00397 : BrLaw.avaliar rem_norma_rev_00397_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00398 | LO 2593/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00398_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00398 : BrLaw.avaliar rem_norma_rev_00398_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00399 | LO 2588/1992 | Artigo duplicado: Art. 48
theorem dup_00399 : (BrLaw.duplicados [4800, 3900, 4800]).contains 4800 = true := by decide +kernel

-- MCR-00400 | LO 2585/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00400_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00400 : BrLaw.avaliar rem_norma_rev_00400_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

end BrLaw.Achados.Mcr005
