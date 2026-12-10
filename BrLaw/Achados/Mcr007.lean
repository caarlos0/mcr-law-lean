import BrLaw.Model
import BrLaw.Texto
import BrLaw.Historico
import BrLaw.Regras

/-!
# BrLaw.Achados.Mcr007

Arquivo gerado automaticamente por `scripts/gen_lean.py`.
Cada achado possui um teorema verificado pelo kernel (`decide +kernel`).
-/
namespace BrLaw.Achados.Mcr007

-- MCR-00481 | LC 41/2005 | Remissão à norma revogada LC 11/1996
def rem_norma_rev_00481_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00481 : BrLaw.avaliar rem_norma_rev_00481_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00482 | LC 39/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040730)
theorem rev_gen_00482 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040730 = true := by decide +kernel

-- MCR-00483 | LC 36/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20031222)
theorem rev_gen_00483 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20031222 = true := by decide +kernel

-- MCR-00484 | LC 33/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030829)
theorem rev_gen_00484 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030829 = true := by decide +kernel

-- MCR-00485 | LC 32/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030829)
theorem rev_gen_00485 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030829 = true := by decide +kernel

-- MCR-00486 | LC 31/2003 | Remissão à norma revogada LO 3045/1996
def rem_norma_rev_00486_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00486 : BrLaw.avaliar rem_norma_rev_00486_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00487 | LC 30/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030714)
theorem rev_gen_00487 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030714 = true := by decide +kernel

-- MCR-00488 | LC 29/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030711)
theorem rev_gen_00488 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030711 = true := by decide +kernel

-- MCR-00489 | LC 29/2003 | Remissão à norma revogada LC 11/1996
def rem_norma_rev_00489_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00489 : BrLaw.avaliar rem_norma_rev_00489_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00490 | LC 12/1997 | Remissão à norma revogada LC 10/1996
def rem_norma_rev_00490_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00490 : BrLaw.avaliar rem_norma_rev_00490_alvo ⟨1, 10700, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00491 | LC 1/1993 | Palavra repetida: "nana nana"
theorem rep_00491 : BrLaw.Texto.palavrasRepetidas ["nana", "nana"] = [0] := by decide +kernel

-- MCR-00492 | ELO 8/2004 | Artigo duplicado: Art. 17, Art. 18, Art. 3, Art. 4, Art. 5, Art. 6, Art. 8, Art. 9, Art. 13, Art. 14, Art. 15, Art. 16, Art. 19, Art. 20, Art. 22, Art. 23, Art. 24, Art. 26, Art. 28, Art. 29, Art. 30, Art. 31, Art. 35, Art. 36, Art. 37, Art. 38
theorem dup_00492 : (BrLaw.duplicados [200, 300, 400, 500, 600, 800, 1700, 1800, 900, 1000, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2200, 2300, 2400, 2600, 2700, 2800, 2900, 3000, 3100, 3500, 3600, 3700, 3800, 300, 400, 500, 600, 700, 800, 1700, 1800, 900, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2200, 2300, 2400, 2600, 2800, 2900, 3000, 3100, 3500, 3600, 3700, 3800, 3900]).contains 1700 = true := by decide +kernel

end BrLaw.Achados.Mcr007
