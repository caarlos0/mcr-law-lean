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

-- MCR-00321 | LO 3321/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00321_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00321 : BrLaw.avaliar rem_norma_rev_00321_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00322 | LO 3320/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010618)
theorem rev_gen_00322 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010618 = true := by decide +kernel

-- MCR-00323 | LO 3319/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010618)
theorem rev_gen_00323 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010618 = true := by decide +kernel

-- MCR-00324 | LO 3318/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010607)
theorem rev_gen_00324 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010607 = true := by decide +kernel

-- MCR-00325 | LO 3317/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010607)
theorem rev_gen_00325 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010607 = true := by decide +kernel

-- MCR-00326 | LO 3316/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00326 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00327 | LO 3316/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00327_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00327 : BrLaw.avaliar rem_norma_rev_00327_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00328 | LO 3315/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00328 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00329 | LO 3315/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00329_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00329 : BrLaw.avaliar rem_norma_rev_00329_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00330 | LO 3314/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00330 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00331 | LO 3314/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00331_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00331 : BrLaw.avaliar rem_norma_rev_00331_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00332 | LO 3313/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00332 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00333 | LO 3313/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00333_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00333 : BrLaw.avaliar rem_norma_rev_00333_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00334 | LO 3312/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00334 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00335 | LO 3312/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00335_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00335 : BrLaw.avaliar rem_norma_rev_00335_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00336 | LO 3311/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00336 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00337 | LO 3310/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00337 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00338 | LO 3309/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00338 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00339 | LO 3308/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00339 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00340 | LO 3307/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00340 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00341 | LO 3305/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00341 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00342 | LO 3304/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00342 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00343 | LO 3303/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010525)
theorem rev_gen_00343 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010525 = true := by decide +kernel

-- MCR-00344 | LO 3301/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010518)
theorem rev_gen_00344 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010518 = true := by decide +kernel

-- MCR-00345 | LO 3300/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010518)
theorem rev_gen_00345 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010518 = true := by decide +kernel

-- MCR-00346 | LO 3299/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010510)
theorem rev_gen_00346 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010510 = true := by decide +kernel

-- MCR-00347 | LO 3253/2000 | Artigo duplicado: Art. 3
theorem dup_00347 : (BrLaw.duplicados [100, 200, 300, 300]).contains 300 = true := by decide +kernel

-- MCR-00348 | LO 3215/1999 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00348_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00348 : BrLaw.avaliar rem_norma_rev_00348_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00349 | LO 3197/1999 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00349_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00349 : BrLaw.avaliar rem_norma_rev_00349_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00350 | LO 3183/1998 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00350_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00350 : BrLaw.avaliar rem_norma_rev_00350_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00351 | LO 3174/1998 | Remissão à norma revogada LO 3088/1997
def rem_norma_rev_00351_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00351 : BrLaw.avaliar rem_norma_rev_00351_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00352 | LO 3174/1998 | Remissão à norma revogada LO 3088/1997
def rem_norma_rev_00352_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00352 : BrLaw.avaliar rem_norma_rev_00352_alvo ⟨1, 300, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00353 | LO 3131/1997 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00353_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00353 : BrLaw.avaliar rem_norma_rev_00353_alvo ⟨1, 200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00354 | LO 3111/1997 | Remissão à norma revogada LO 2981/1995
def rem_norma_rev_00354_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00354 : BrLaw.avaliar rem_norma_rev_00354_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00355 | LO 3101/1997 | Remissão à norma revogada LO 2463/1991
def rem_norma_rev_00355_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00355 : BrLaw.avaliar rem_norma_rev_00355_alvo ⟨1, 800, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00356 | LO 3075/1996 | Remissão à norma revogada LO 2981/1995
def rem_norma_rev_00356_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00356 : BrLaw.avaliar rem_norma_rev_00356_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00357 | LO 3063/1996 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00357_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00357 : BrLaw.avaliar rem_norma_rev_00357_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00358 | LO 3056/1996 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00358_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00358 : BrLaw.avaliar rem_norma_rev_00358_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00359 | LO 3040/1996 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00359_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00359 : BrLaw.avaliar rem_norma_rev_00359_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00360 | LO 2999/1995 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00360_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00360 : BrLaw.avaliar rem_norma_rev_00360_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00361 | LO 2939/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00361_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00361 : BrLaw.avaliar rem_norma_rev_00361_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00362 | LO 2937/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00362_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00362 : BrLaw.avaliar rem_norma_rev_00362_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00363 | LO 2934/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00363_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00363 : BrLaw.avaliar rem_norma_rev_00363_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00364 | LO 2931/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00364_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00364 : BrLaw.avaliar rem_norma_rev_00364_alvo ⟨1, 3900, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00365 | LO 2922/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00365_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00365 : BrLaw.avaliar rem_norma_rev_00365_alvo ⟨1, 3800, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00366 | LO 2921/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00366_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00366 : BrLaw.avaliar rem_norma_rev_00366_alvo ⟨1, 3900, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00367 | LO 2917/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00367_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00367 : BrLaw.avaliar rem_norma_rev_00367_alvo ⟨1, 3800, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00368 | LO 2915/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00368_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00368 : BrLaw.avaliar rem_norma_rev_00368_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00369 | LO 2907/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00369_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00369 : BrLaw.avaliar rem_norma_rev_00369_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00370 | LO 2891/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00370_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00370 : BrLaw.avaliar rem_norma_rev_00370_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00371 | LO 2882/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00371_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00371 : BrLaw.avaliar rem_norma_rev_00371_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00372 | LO 2868/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00372_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00372 : BrLaw.avaliar rem_norma_rev_00372_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00373 | LO 2859/1993 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00373_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00373 : BrLaw.avaliar rem_norma_rev_00373_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00374 | LO 2851/1993 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00374_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00374 : BrLaw.avaliar rem_norma_rev_00374_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00375 | LO 2851/1993 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00375_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00375 : BrLaw.avaliar rem_norma_rev_00375_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00376 | LO 2808/1993 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00376_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00376 : BrLaw.avaliar rem_norma_rev_00376_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00377 | LO 2796/1993 | Remissão à norma revogada LO 1358/1980
def rem_norma_rev_00377_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00377 : BrLaw.avaliar rem_norma_rev_00377_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00378 | LO 2795/1993 | Artigo duplicado: Art. 40
theorem dup_00378 : (BrLaw.duplicados [4000, 9900, 4000]).contains 4000 = true := by decide +kernel

-- MCR-00379 | LO 2730/1992 | Artigo duplicado: Art. 48
theorem dup_00379 : (BrLaw.duplicados [4800, 4800]).contains 4800 = true := by decide +kernel

-- MCR-00380 | LO 2698/1992 | Palavra repetida: "de de"
theorem rep_00380 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00381 | LO 2671/1992 | Palavra repetida: "de de"
theorem rep_00381 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00382 | LO 2667/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00382_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00382 : BrLaw.avaliar rem_norma_rev_00382_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00383 | LO 2661/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00383_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00383 : BrLaw.avaliar rem_norma_rev_00383_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00384 | LO 2655/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00384_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00384 : BrLaw.avaliar rem_norma_rev_00384_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00385 | LO 2635/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00385_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00385 : BrLaw.avaliar rem_norma_rev_00385_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00386 | LO 2609/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00386_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00386 : BrLaw.avaliar rem_norma_rev_00386_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00387 | LO 2601/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00387_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00387 : BrLaw.avaliar rem_norma_rev_00387_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00388 | LO 2599/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00388_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00388 : BrLaw.avaliar rem_norma_rev_00388_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00389 | LO 2593/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00389_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00389 : BrLaw.avaliar rem_norma_rev_00389_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00390 | LO 2588/1992 | Artigo duplicado: Art. 48
theorem dup_00390 : (BrLaw.duplicados [4800, 3900, 4800]).contains 4800 = true := by decide +kernel

-- MCR-00391 | LO 2585/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00391_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00391 : BrLaw.avaliar rem_norma_rev_00391_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00392 | LO 2562/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00392_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00392 : BrLaw.avaliar rem_norma_rev_00392_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00393 | LO 2559/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00393_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00393 : BrLaw.avaliar rem_norma_rev_00393_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00394 | LO 2523/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00394_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00394 : BrLaw.avaliar rem_norma_rev_00394_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00395 | LO 2507/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00395_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00395 : BrLaw.avaliar rem_norma_rev_00395_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00396 | LO 2506/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00396_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00396 : BrLaw.avaliar rem_norma_rev_00396_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00397 | LO 2497/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00397_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00397 : BrLaw.avaliar rem_norma_rev_00397_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00398 | LO 2495/1991 | Artigo duplicado: Art. 42
theorem dup_00398 : (BrLaw.duplicados [4200, 3900, 4200, 5000, 7900]).contains 4200 = true := by decide +kernel

-- MCR-00399 | LO 2477/1991 | Artigo duplicado: Art. 12, Art. 38
theorem dup_00399 : (BrLaw.duplicados [1200, 3200, 8000, 1400, 1200, 1300, 1500, 1600, 1700, 1800, 1900, 2100, 2300, 2400, 2500, 2700, 2800, 3000, 3100, 3800, 3800]).contains 1200 = true := by decide +kernel

-- MCR-00400 | LO 2449/1991 | Artigo duplicado: Art. 49
theorem dup_00400 : (BrLaw.duplicados [4900, 3200, 4900]).contains 4900 = true := by decide +kernel

end BrLaw.Achados.Mcr005
