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

-- MCR-00321 | LO 3197/1999 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00321_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00321 : BrLaw.avaliar rem_norma_rev_00321_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00322 | LO 3197/1999 | Remissão à norma revogada LO 3183/1998
def rem_norma_rev_00322_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00322 : BrLaw.avaliar rem_norma_rev_00322_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00323 | LO 3131/1997 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00323_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00323 : BrLaw.avaliar rem_norma_rev_00323_alvo ⟨1, 200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00324 | LO 3111/1997 | Remissão à norma revogada LO 2981/1995
def rem_norma_rev_00324_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00324 : BrLaw.avaliar rem_norma_rev_00324_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00325 | LO 3101/1997 | Remissão à norma revogada LO 2463/1991
def rem_norma_rev_00325_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00325 : BrLaw.avaliar rem_norma_rev_00325_alvo ⟨1, 800, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00326 | LO 3075/1996 | Remissão à norma revogada LO 2981/1995
def rem_norma_rev_00326_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00326 : BrLaw.avaliar rem_norma_rev_00326_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00327 | LO 3056/1996 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00327_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00327 : BrLaw.avaliar rem_norma_rev_00327_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00328 | LO 3040/1996 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00328_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00328 : BrLaw.avaliar rem_norma_rev_00328_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00329 | LO 2999/1995 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00329_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00329 : BrLaw.avaliar rem_norma_rev_00329_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00330 | LO 2937/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00330_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00330 : BrLaw.avaliar rem_norma_rev_00330_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00331 | LO 2931/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00331_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00331 : BrLaw.avaliar rem_norma_rev_00331_alvo ⟨1, 3900, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00332 | LO 2922/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00332_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00332 : BrLaw.avaliar rem_norma_rev_00332_alvo ⟨1, 3800, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00333 | LO 2921/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00333_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00333 : BrLaw.avaliar rem_norma_rev_00333_alvo ⟨1, 3900, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00334 | LO 2917/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00334_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00334 : BrLaw.avaliar rem_norma_rev_00334_alvo ⟨1, 3800, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00335 | LO 2907/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00335_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00335 : BrLaw.avaliar rem_norma_rev_00335_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00336 | LO 2868/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00336_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00336 : BrLaw.avaliar rem_norma_rev_00336_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00337 | LO 2859/1993 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00337_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00337 : BrLaw.avaliar rem_norma_rev_00337_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00338 | LO 2851/1993 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00338_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00338 : BrLaw.avaliar rem_norma_rev_00338_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00339 | LO 2851/1993 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00339_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00339 : BrLaw.avaliar rem_norma_rev_00339_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00340 | LO 2820/1993 | Norma de 19930622 cita norma posterior LO 3189/1999 (19990622)
theorem rem_fut_00340 : BrLaw.Regras.remissaoFutura 19930622 19990622 = true := by decide +kernel

-- MCR-00341 | LO 2820/1993 | Norma de 19930622 cita norma posterior LO 3061/1996 (19960917)
theorem rem_fut_00341 : BrLaw.Regras.remissaoFutura 19930622 19960917 = true := by decide +kernel

-- MCR-00342 | LO 2808/1993 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00342_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00342 : BrLaw.avaliar rem_norma_rev_00342_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00343 | LO 2796/1993 | Remissão à norma revogada LO 1358/1980
def rem_norma_rev_00343_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00343 : BrLaw.avaliar rem_norma_rev_00343_alvo ⟨1, 8900, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00344 | LO 2667/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00344_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00344 : BrLaw.avaliar rem_norma_rev_00344_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00345 | LO 2661/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00345_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00345 : BrLaw.avaliar rem_norma_rev_00345_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00346 | LO 2655/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00346_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00346 : BrLaw.avaliar rem_norma_rev_00346_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00347 | LO 2635/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00347_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00347 : BrLaw.avaliar rem_norma_rev_00347_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00348 | LO 2609/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00348_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00348 : BrLaw.avaliar rem_norma_rev_00348_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00349 | LO 2601/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00349_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00349 : BrLaw.avaliar rem_norma_rev_00349_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00350 | LO 2599/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00350_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00350 : BrLaw.avaliar rem_norma_rev_00350_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00351 | LO 2593/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00351_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00351 : BrLaw.avaliar rem_norma_rev_00351_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00352 | LO 2585/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00352_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00352 : BrLaw.avaliar rem_norma_rev_00352_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00353 | LO 2562/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00353_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00353 : BrLaw.avaliar rem_norma_rev_00353_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00354 | LO 2559/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00354_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00354 : BrLaw.avaliar rem_norma_rev_00354_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00355 | LO 2523/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00355_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00355 : BrLaw.avaliar rem_norma_rev_00355_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00356 | LO 2507/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00356_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00356 : BrLaw.avaliar rem_norma_rev_00356_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00357 | LO 2506/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00357_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00357 : BrLaw.avaliar rem_norma_rev_00357_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00358 | LO 2497/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00358_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00358 : BrLaw.avaliar rem_norma_rev_00358_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00359 | LO 2415/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00359_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00359 : BrLaw.avaliar rem_norma_rev_00359_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00360 | LO 2314/1990 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00360_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00360 : BrLaw.avaliar rem_norma_rev_00360_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00361 | LO 2206/1990 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00361_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00361 : BrLaw.avaliar rem_norma_rev_00361_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00362 | LO 2204/1990 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00362_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00362 : BrLaw.avaliar rem_norma_rev_00362_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00363 | LO 2157/1989 | Data inexistente: 31/11/1989
theorem data_imp_00363 : BrLaw.Texto.dataValida 31 11 1989 = false := by decide +kernel

-- MCR-00364 | LO 2152/1989 | Artigo duplicado: Art. 3
theorem dup_00364 : (BrLaw.duplicados [100, 200, 300, 300]).contains 300 = true := by decide +kernel

-- MCR-00365 | LO 2166/1989 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00365_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00365 : BrLaw.avaliar rem_norma_rev_00365_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00366 | LO 2057/1989 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00366_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00366 : BrLaw.avaliar rem_norma_rev_00366_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00367 | LO 2002/1989 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00367_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00367 : BrLaw.avaliar rem_norma_rev_00367_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00368 | LO 1799/1988 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00368_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00368 : BrLaw.avaliar rem_norma_rev_00368_alvo ⟨1, 1500, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00369 | LO 1723/1987 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00369_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00369 : BrLaw.avaliar rem_norma_rev_00369_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00370 | LO 1661/1986 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00370_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00370 : BrLaw.avaliar rem_norma_rev_00370_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00371 | LO 1651/1986 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00371_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00371 : BrLaw.avaliar rem_norma_rev_00371_alvo ⟨1, 1500, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00372 | LO 1651/1986 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00372_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00372 : BrLaw.avaliar rem_norma_rev_00372_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00373 | LO 1622/1986 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00373_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00373 : BrLaw.avaliar rem_norma_rev_00373_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00374 | LO 1126/1975 | Remissão à norma revogada LO 1121/1974
def rem_norma_rev_00374_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00374 : BrLaw.avaliar rem_norma_rev_00374_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00375 | LC 129/2021 | Cláusula genérica de revogação vedada após LC 107/2001 (20210629)
theorem rev_gen_00375 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20210629 = true := by decide +kernel

-- MCR-00376 | LC 124/2020 | Cláusula genérica de revogação vedada após LC 107/2001 (20201208)
theorem rev_gen_00376 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20201208 = true := by decide +kernel

-- MCR-00377 | LC 118/2019 | Cláusula genérica de revogação vedada após LC 107/2001 (20181219)
theorem rev_gen_00377 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20181219 = true := by decide +kernel

-- MCR-00378 | LC 117/2018 | Remissão à norma revogada LC 59/2008
def rem_norma_rev_00378_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00378 : BrLaw.avaliar rem_norma_rev_00378_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00379 | LC 111/2017 | Remissão à norma revogada LC 59/2008
def rem_norma_rev_00379_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00379 : BrLaw.avaliar rem_norma_rev_00379_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00380 | LC 108/2017 | Cláusula genérica de revogação vedada após LC 107/2001 (20170927)
theorem rev_gen_00380 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20170927 = true := by decide +kernel

-- MCR-00381 | LC 107/2017 | Cláusula genérica de revogação vedada após LC 107/2001 (20170913)
theorem rev_gen_00381 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20170913 = true := by decide +kernel

-- MCR-00382 | LC 102/2016 | Cláusula genérica de revogação vedada após LC 107/2001 (20160104)
theorem rev_gen_00382 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20160104 = true := by decide +kernel

-- MCR-00383 | LC 102/2016 | Remissão à norma revogada LO 4663/2014
def rem_norma_rev_00383_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00383 : BrLaw.avaliar rem_norma_rev_00383_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00384 | LC 101/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20151223)
theorem rev_gen_00384 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20151223 = true := by decide +kernel

-- MCR-00385 | LC 100/2015 | Art. 105-B declara Parágrafo único e parágrafo numerado (LC 95/1998, art. 10, II)
theorem par_conf_00385 : BrLaw.Regras.conflitoParagrafoUnico [1, 100, 200, 300] = true := by decide +kernel

-- MCR-00386 | LC 97/2015 | Artigo duplicado: Art. 9
theorem dup_00386 : (BrLaw.duplicados [100, 3200, 1600, 2000, 900, 1801, 1900, 2400, 400, 700, 800, 900, 1000, 1600, 2400, 2500, 2700, 3200, 3300, 4300, 5800, 5900, 6600, 6700, 6900, 7000, 7100, 8600, 9100, 9700, 10100, 10200, 10700, 10900, 12400]).contains 900 = true := by decide +kernel

-- MCR-00387 | LC 93/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20141218)
theorem rev_gen_00387 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20141218 = true := by decide +kernel

-- MCR-00388 | LC 91/2013 | Art. 1 declara Parágrafo único e parágrafo numerado (LC 95/1998, art. 10, II)
theorem par_conf_00388 : BrLaw.Regras.conflitoParagrafoUnico [1, 101, 200, 300] = true := by decide +kernel

-- MCR-00389 | LC 87/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130627)
theorem rev_gen_00389 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130627 = true := by decide +kernel

-- MCR-00390 | LC 56/2008 | Cláusula genérica de revogação vedada após LC 107/2001 (20081121)
theorem rev_gen_00390 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20081121 = true := by decide +kernel

-- MCR-00391 | LC 50/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20071008)
theorem rev_gen_00391 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20071008 = true := by decide +kernel

-- MCR-00392 | LC 42/2005 | Cláusula genérica de revogação vedada após LC 107/2001 (20051208)
theorem rev_gen_00392 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20051208 = true := by decide +kernel

-- MCR-00393 | LC 39/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040730)
theorem rev_gen_00393 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040730 = true := by decide +kernel

-- MCR-00394 | LC 37/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040204)
theorem rev_gen_00394 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040204 = true := by decide +kernel

-- MCR-00395 | LC 36/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20031222)
theorem rev_gen_00395 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20031222 = true := by decide +kernel

-- MCR-00396 | LC 33/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030829)
theorem rev_gen_00396 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030829 = true := by decide +kernel

-- MCR-00397 | LC 32/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030829)
theorem rev_gen_00397 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030829 = true := by decide +kernel

-- MCR-00398 | LC 31/2003 | Remissão à norma revogada LO 3045/1996
def rem_norma_rev_00398_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00398 : BrLaw.avaliar rem_norma_rev_00398_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00399 | LC 30/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030714)
theorem rev_gen_00399 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030714 = true := by decide +kernel

-- MCR-00400 | LC 29/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030711)
theorem rev_gen_00400 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030711 = true := by decide +kernel

end BrLaw.Achados.Mcr005
