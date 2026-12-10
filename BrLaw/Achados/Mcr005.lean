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

-- MCR-00321 | LO 3309/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00321 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00322 | LO 3308/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00322 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00323 | LO 3307/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00323 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00324 | LO 3305/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00324 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00325 | LO 3304/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00325 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00326 | LO 3303/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010525)
theorem rev_gen_00326 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010525 = true := by decide +kernel

-- MCR-00327 | LO 3301/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010518)
theorem rev_gen_00327 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010518 = true := by decide +kernel

-- MCR-00328 | LO 3300/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010518)
theorem rev_gen_00328 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010518 = true := by decide +kernel

-- MCR-00329 | LO 3299/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010510)
theorem rev_gen_00329 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010510 = true := by decide +kernel

-- MCR-00330 | LO 3253/2000 | Artigo duplicado: Art. 3
theorem dup_00330 : (BrLaw.duplicados [100, 200, 300, 300]).contains 300 = true := by decide +kernel

-- MCR-00331 | LO 3215/1999 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00331_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00331 : BrLaw.avaliar rem_norma_rev_00331_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00332 | LO 3197/1999 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00332_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00332 : BrLaw.avaliar rem_norma_rev_00332_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00333 | LO 3183/1998 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00333_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00333 : BrLaw.avaliar rem_norma_rev_00333_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00334 | LO 3174/1998 | Remissão à norma revogada LO 3088/1997
def rem_norma_rev_00334_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00334 : BrLaw.avaliar rem_norma_rev_00334_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00335 | LO 3174/1998 | Remissão à norma revogada LO 3088/1997
def rem_norma_rev_00335_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00335 : BrLaw.avaliar rem_norma_rev_00335_alvo ⟨1, 300, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00336 | LO 3131/1997 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00336_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00336 : BrLaw.avaliar rem_norma_rev_00336_alvo ⟨1, 200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00337 | LO 3111/1997 | Remissão à norma revogada LO 2981/1995
def rem_norma_rev_00337_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00337 : BrLaw.avaliar rem_norma_rev_00337_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00338 | LO 3101/1997 | Remissão à norma revogada LO 2463/1991
def rem_norma_rev_00338_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00338 : BrLaw.avaliar rem_norma_rev_00338_alvo ⟨1, 800, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00339 | LO 3075/1996 | Remissão à norma revogada LO 2981/1995
def rem_norma_rev_00339_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00339 : BrLaw.avaliar rem_norma_rev_00339_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00340 | LO 3063/1996 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00340_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00340 : BrLaw.avaliar rem_norma_rev_00340_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00341 | LO 3056/1996 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00341_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00341 : BrLaw.avaliar rem_norma_rev_00341_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00342 | LO 3040/1996 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00342_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00342 : BrLaw.avaliar rem_norma_rev_00342_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00343 | LO 2999/1995 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00343_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00343 : BrLaw.avaliar rem_norma_rev_00343_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00344 | LO 2939/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00344_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00344 : BrLaw.avaliar rem_norma_rev_00344_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00345 | LO 2937/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00345_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00345 : BrLaw.avaliar rem_norma_rev_00345_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00346 | LO 2934/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00346_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00346 : BrLaw.avaliar rem_norma_rev_00346_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00347 | LO 2931/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00347_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00347 : BrLaw.avaliar rem_norma_rev_00347_alvo ⟨1, 3900, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00348 | LO 2922/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00348_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00348 : BrLaw.avaliar rem_norma_rev_00348_alvo ⟨1, 3800, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00349 | LO 2921/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00349_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00349 : BrLaw.avaliar rem_norma_rev_00349_alvo ⟨1, 3900, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00350 | LO 2917/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00350_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00350 : BrLaw.avaliar rem_norma_rev_00350_alvo ⟨1, 3800, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00351 | LO 2915/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00351_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00351 : BrLaw.avaliar rem_norma_rev_00351_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00352 | LO 2907/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00352_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00352 : BrLaw.avaliar rem_norma_rev_00352_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00353 | LO 2891/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00353_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00353 : BrLaw.avaliar rem_norma_rev_00353_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00354 | LO 2882/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00354_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00354 : BrLaw.avaliar rem_norma_rev_00354_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00355 | LO 2868/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00355_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00355 : BrLaw.avaliar rem_norma_rev_00355_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00356 | LO 2859/1993 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00356_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00356 : BrLaw.avaliar rem_norma_rev_00356_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00357 | LO 2851/1993 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00357_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00357 : BrLaw.avaliar rem_norma_rev_00357_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00358 | LO 2851/1993 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00358_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00358 : BrLaw.avaliar rem_norma_rev_00358_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00359 | LO 2808/1993 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00359_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00359 : BrLaw.avaliar rem_norma_rev_00359_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00360 | LO 2796/1993 | Remissão à norma revogada LO 1358/1980
def rem_norma_rev_00360_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00360 : BrLaw.avaliar rem_norma_rev_00360_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00361 | LO 2730/1992 | Artigo duplicado: Art. 48
theorem dup_00361 : (BrLaw.duplicados [4800, 4800]).contains 4800 = true := by decide +kernel

-- MCR-00362 | LO 2667/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00362_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00362 : BrLaw.avaliar rem_norma_rev_00362_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00363 | LO 2661/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00363_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00363 : BrLaw.avaliar rem_norma_rev_00363_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00364 | LO 2655/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00364_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00364 : BrLaw.avaliar rem_norma_rev_00364_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00365 | LO 2635/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00365_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00365 : BrLaw.avaliar rem_norma_rev_00365_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00366 | LO 2609/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00366_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00366 : BrLaw.avaliar rem_norma_rev_00366_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00367 | LO 2601/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00367_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00367 : BrLaw.avaliar rem_norma_rev_00367_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00368 | LO 2599/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00368_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00368 : BrLaw.avaliar rem_norma_rev_00368_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00369 | LO 2593/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00369_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00369 : BrLaw.avaliar rem_norma_rev_00369_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00370 | LO 2585/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00370_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00370 : BrLaw.avaliar rem_norma_rev_00370_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00371 | LO 2562/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00371_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00371 : BrLaw.avaliar rem_norma_rev_00371_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00372 | LO 2559/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00372_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00372 : BrLaw.avaliar rem_norma_rev_00372_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00373 | LO 2523/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00373_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00373 : BrLaw.avaliar rem_norma_rev_00373_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00374 | LO 2507/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00374_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00374 : BrLaw.avaliar rem_norma_rev_00374_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00375 | LO 2506/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00375_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00375 : BrLaw.avaliar rem_norma_rev_00375_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00376 | LO 2497/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00376_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00376 : BrLaw.avaliar rem_norma_rev_00376_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00377 | LO 2477/1991 | Artigo duplicado: Art. 38
theorem dup_00377 : (BrLaw.duplicados [1200, 3200, 1300, 1500, 1600, 1700, 1800, 1900, 2100, 2300, 2400, 2500, 2700, 2800, 3000, 3100, 3800, 3800]).contains 3800 = true := by decide +kernel

-- MCR-00378 | LO 2445/1991 | Artigo duplicado: Art. 49
theorem dup_00378 : (BrLaw.duplicados [4900, 4900]).contains 4900 = true := by decide +kernel

-- MCR-00379 | LO 2415/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00379_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00379 : BrLaw.avaliar rem_norma_rev_00379_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00380 | LO 2314/1990 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00380_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00380 : BrLaw.avaliar rem_norma_rev_00380_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00381 | LO 2217/1989 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00381_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00381 : BrLaw.avaliar rem_norma_rev_00381_alvo ⟨1, 6200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00382 | LO 2206/1990 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00382_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00382 : BrLaw.avaliar rem_norma_rev_00382_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00383 | LO 2204/1990 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00383_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00383 : BrLaw.avaliar rem_norma_rev_00383_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00384 | LO 2189/1990 | Palavra repetida: "cera cera"
theorem rep_00384 : BrLaw.Texto.palavrasRepetidas ["cera", "cera"] = [0] := by decide +kernel

-- MCR-00385 | LO 2157/1989 | Data inexistente: 31/11/1989
theorem data_imp_00385 : BrLaw.Texto.dataValida 31 11 1989 = false := by decide +kernel

-- MCR-00386 | LO 2152/1989 | Artigo duplicado: Art. 3
theorem dup_00386 : (BrLaw.duplicados [100, 200, 300, 300]).contains 300 = true := by decide +kernel

-- MCR-00387 | LO 2166/1989 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00387_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00387 : BrLaw.avaliar rem_norma_rev_00387_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00388 | LO 2091/1989 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00388_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00388 : BrLaw.avaliar rem_norma_rev_00388_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00389 | LO 2058/1989 | Artigo duplicado: Art. 2
theorem dup_00389 : (BrLaw.duplicados [100, 200, 200, 400]).contains 200 = true := by decide +kernel

-- MCR-00390 | LO 2057/1989 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00390_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00390 : BrLaw.avaliar rem_norma_rev_00390_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00391 | LO 2002/1989 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00391_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00391 : BrLaw.avaliar rem_norma_rev_00391_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00392 | LO 1901/1989 | Artigo duplicado: Art. 39
theorem dup_00392 : (BrLaw.duplicados [3900, 3900]).contains 3900 = true := by decide +kernel

-- MCR-00393 | LO 1799/1988 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00393_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00393 : BrLaw.avaliar rem_norma_rev_00393_alvo ⟨1, 1500, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00394 | LO 1723/1987 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00394_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00394 : BrLaw.avaliar rem_norma_rev_00394_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00395 | LO 1661/1986 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00395_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00395 : BrLaw.avaliar rem_norma_rev_00395_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00396 | LO 1651/1986 | Remissão à norma revogada LO 1657/1986
def rem_norma_rev_00396_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00396 : BrLaw.avaliar rem_norma_rev_00396_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00397 | LO 1651/1986 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00397_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00397 : BrLaw.avaliar rem_norma_rev_00397_alvo ⟨1, 1500, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00398 | LO 1651/1986 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00398_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00398 : BrLaw.avaliar rem_norma_rev_00398_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00399 | LO 1622/1986 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00399_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00399 : BrLaw.avaliar rem_norma_rev_00399_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00400 | LO 1562/1985 | Remissão à norma revogada LO 1510/1985
def rem_norma_rev_00400_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00400 : BrLaw.avaliar rem_norma_rev_00400_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

end BrLaw.Achados.Mcr005
