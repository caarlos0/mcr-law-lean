import BrLaw.Model
import BrLaw.Texto
import BrLaw.Historico
import BrLaw.Regras

/-!
# BrLaw.Achados.Mcr006

Arquivo gerado automaticamente por `scripts/gen_lean.py`.
Cada achado possui um teorema verificado pelo kernel (`decide +kernel`).
-/
namespace BrLaw.Achados.Mcr006

-- MCR-00401 | LO 3338/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00401_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00401 : BrLaw.avaliar rem_norma_rev_00401_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00402 | LO 3337/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010906)
theorem rev_gen_00402 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010906 = true := by decide +kernel

-- MCR-00403 | LO 3335/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010726)
theorem rev_gen_00403 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010726 = true := by decide +kernel

-- MCR-00404 | LO 3334/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010726)
theorem rev_gen_00404 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010726 = true := by decide +kernel

-- MCR-00405 | LO 3333/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010726)
theorem rev_gen_00405 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010726 = true := by decide +kernel

-- MCR-00406 | LO 3332/2001 | Palavra repetida: "do do"
theorem rep_00406 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00407 | LO 3329/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010709)
theorem rev_gen_00407 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010709 = true := by decide +kernel

-- MCR-00408 | LO 3328/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010709)
theorem rev_gen_00408 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010709 = true := by decide +kernel

-- MCR-00409 | LO 3327/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010629)
theorem rev_gen_00409 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010629 = true := by decide +kernel

-- MCR-00410 | LO 3325/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010629)
theorem rev_gen_00410 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010629 = true := by decide +kernel

-- MCR-00411 | LO 3324/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010629)
theorem rev_gen_00411 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010629 = true := by decide +kernel

-- MCR-00412 | LO 3321/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010618)
theorem rev_gen_00412 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010618 = true := by decide +kernel

-- MCR-00413 | LO 3321/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00413_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00413 : BrLaw.avaliar rem_norma_rev_00413_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00414 | LO 3320/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010618)
theorem rev_gen_00414 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010618 = true := by decide +kernel

-- MCR-00415 | LO 3319/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010618)
theorem rev_gen_00415 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010618 = true := by decide +kernel

-- MCR-00416 | LO 3318/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010607)
theorem rev_gen_00416 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010607 = true := by decide +kernel

-- MCR-00417 | LO 3317/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010607)
theorem rev_gen_00417 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010607 = true := by decide +kernel

-- MCR-00418 | LO 3316/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00418 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00419 | LO 3316/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00419_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00419 : BrLaw.avaliar rem_norma_rev_00419_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00420 | LO 3315/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00420 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00421 | LO 3315/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00421_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00421 : BrLaw.avaliar rem_norma_rev_00421_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00422 | LO 3314/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00422 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00423 | LO 3314/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00423_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00423 : BrLaw.avaliar rem_norma_rev_00423_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00424 | LO 3313/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00424 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00425 | LO 3313/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00425_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00425 : BrLaw.avaliar rem_norma_rev_00425_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00426 | LO 3312/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00426 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00427 | LO 3312/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00427_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00427 : BrLaw.avaliar rem_norma_rev_00427_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00428 | LO 3311/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00428 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00429 | LO 3310/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00429 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00430 | LO 3309/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00430 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00431 | LO 3308/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00431 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00432 | LO 3307/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00432 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00433 | LO 3305/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00433 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00434 | LO 3304/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010529)
theorem rev_gen_00434 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010529 = true := by decide +kernel

-- MCR-00435 | LO 3303/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010525)
theorem rev_gen_00435 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010525 = true := by decide +kernel

-- MCR-00436 | LO 3301/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010518)
theorem rev_gen_00436 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010518 = true := by decide +kernel

-- MCR-00437 | LO 3300/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010518)
theorem rev_gen_00437 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010518 = true := by decide +kernel

-- MCR-00438 | LO 3299/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010510)
theorem rev_gen_00438 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010510 = true := by decide +kernel

-- MCR-00439 | LO 3263/2000 | Palavra repetida: "do do"
theorem rep_00439 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00440 | LO 3253/2000 | Artigo duplicado: Art. 3
theorem dup_00440 : (BrLaw.duplicados [100, 200, 300, 300]).contains 300 = true := by decide +kernel

-- MCR-00441 | LO 3223/1999 | Remissão à norma revogada LO 3577/2004
def rem_norma_rev_00441_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00441 : BrLaw.avaliar rem_norma_rev_00441_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00442 | LO 3215/1999 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00442_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00442 : BrLaw.avaliar rem_norma_rev_00442_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00443 | LO 3197/1999 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00443_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00443 : BrLaw.avaliar rem_norma_rev_00443_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00444 | LO 3183/1998 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00444_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00444 : BrLaw.avaliar rem_norma_rev_00444_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00445 | LO 3174/1998 | Remissão à norma revogada LO 3088/1997
def rem_norma_rev_00445_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00445 : BrLaw.avaliar rem_norma_rev_00445_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00446 | LO 3174/1998 | Remissão à norma revogada LO 3088/1997
def rem_norma_rev_00446_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00446 : BrLaw.avaliar rem_norma_rev_00446_alvo ⟨1, 300, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00447 | LO 3131/1997 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00447_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00447 : BrLaw.avaliar rem_norma_rev_00447_alvo ⟨1, 200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00448 | LO 3121/1997 | Palavra repetida: "do do"
theorem rep_00448 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00449 | LO 3120/1997 | Palavra repetida: "do do"
theorem rep_00449 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00450 | LO 3111/1997 | Remissão à norma revogada LO 2981/1995
def rem_norma_rev_00450_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00450 : BrLaw.avaliar rem_norma_rev_00450_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00451 | LO 3107/1997 | Palavra repetida: "do do"
theorem rep_00451 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00452 | LO 3101/1997 | Remissão à norma revogada LO 2463/1991
def rem_norma_rev_00452_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00452 : BrLaw.avaliar rem_norma_rev_00452_alvo ⟨1, 800, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00453 | LO 3075/1996 | Remissão à norma revogada LO 2981/1995
def rem_norma_rev_00453_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00453 : BrLaw.avaliar rem_norma_rev_00453_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00454 | LO 3063/1996 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00454_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00454 : BrLaw.avaliar rem_norma_rev_00454_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00455 | LO 3056/1996 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00455_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00455 : BrLaw.avaliar rem_norma_rev_00455_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00456 | LO 3051/1996 | Remissão à norma revogada LO 2621/1992
def rem_norma_rev_00456_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00456 : BrLaw.avaliar rem_norma_rev_00456_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00457 | LO 3040/1996 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00457_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00457 : BrLaw.avaliar rem_norma_rev_00457_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00458 | LO 2999/1995 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00458_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00458 : BrLaw.avaliar rem_norma_rev_00458_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00459 | LO 2939/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00459_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00459 : BrLaw.avaliar rem_norma_rev_00459_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00460 | LO 2937/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00460_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00460 : BrLaw.avaliar rem_norma_rev_00460_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00461 | LO 2934/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00461_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00461 : BrLaw.avaliar rem_norma_rev_00461_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00462 | LO 2931/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00462_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00462 : BrLaw.avaliar rem_norma_rev_00462_alvo ⟨1, 3900, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00463 | LO 2922/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00463_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00463 : BrLaw.avaliar rem_norma_rev_00463_alvo ⟨1, 3800, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00464 | LO 2921/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00464_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00464 : BrLaw.avaliar rem_norma_rev_00464_alvo ⟨1, 3900, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00465 | LO 2917/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00465_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00465 : BrLaw.avaliar rem_norma_rev_00465_alvo ⟨1, 3800, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00466 | LO 2915/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00466_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00466 : BrLaw.avaliar rem_norma_rev_00466_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00467 | LO 2907/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00467_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00467 : BrLaw.avaliar rem_norma_rev_00467_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00468 | LO 2891/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00468_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00468 : BrLaw.avaliar rem_norma_rev_00468_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00469 | LO 2882/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00469_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00469 : BrLaw.avaliar rem_norma_rev_00469_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00470 | LO 2868/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00470_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00470 : BrLaw.avaliar rem_norma_rev_00470_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00471 | LO 2859/1993 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00471_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00471 : BrLaw.avaliar rem_norma_rev_00471_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00472 | LO 2851/1993 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00472_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00472 : BrLaw.avaliar rem_norma_rev_00472_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00473 | LO 2851/1993 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00473_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00473 : BrLaw.avaliar rem_norma_rev_00473_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00474 | LO 2808/1993 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00474_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00474 : BrLaw.avaliar rem_norma_rev_00474_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00475 | LO 2796/1993 | Remissão à norma revogada LO 1358/1980
def rem_norma_rev_00475_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00475 : BrLaw.avaliar rem_norma_rev_00475_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00476 | LO 2795/1993 | Artigo duplicado: Art. 40
theorem dup_00476 : (BrLaw.duplicados [4000, 9900, 4000]).contains 4000 = true := by decide +kernel

-- MCR-00477 | LO 2770/1992 | Palavra repetida: "em em"
theorem rep_00477 : BrLaw.Texto.palavrasRepetidas ["em", "em"] = [0] := by decide +kernel

-- MCR-00478 | LO 2736/1992 | Palavra repetida: "de de"
theorem rep_00478 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00479 | LO 2730/1992 | Artigo duplicado: Art. 48
theorem dup_00479 : (BrLaw.duplicados [4800, 4800]).contains 4800 = true := by decide +kernel

-- MCR-00480 | LO 2716/1992 | Palavra repetida: "da da"
theorem rep_00480 : BrLaw.Texto.palavrasRepetidas ["da", "da"] = [0] := by decide +kernel

end BrLaw.Achados.Mcr006
