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

-- MCR-00401 | LC 41/2005 | Remissão à norma revogada LC 11/1996
def rem_norma_rev_00401_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00401 : BrLaw.avaliar rem_norma_rev_00401_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00402 | LC 39/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040730)
theorem rev_gen_00402 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040730 = true := by decide +kernel

-- MCR-00403 | LC 36/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20031222)
theorem rev_gen_00403 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20031222 = true := by decide +kernel

-- MCR-00404 | LC 33/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030829)
theorem rev_gen_00404 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030829 = true := by decide +kernel

-- MCR-00405 | LC 32/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030829)
theorem rev_gen_00405 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030829 = true := by decide +kernel

-- MCR-00406 | LC 31/2003 | Remissão à norma revogada LO 3045/1996
def rem_norma_rev_00406_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00406 : BrLaw.avaliar rem_norma_rev_00406_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00407 | LC 30/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030714)
theorem rev_gen_00407 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030714 = true := by decide +kernel

-- MCR-00408 | LC 29/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030711)
theorem rev_gen_00408 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030711 = true := by decide +kernel

-- MCR-00409 | LC 29/2003 | Remissão à norma revogada LC 11/1996
def rem_norma_rev_00409_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00409 : BrLaw.avaliar rem_norma_rev_00409_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00410 | LC 12/1997 | Remissão à norma revogada LC 10/1996
def rem_norma_rev_00410_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00410 : BrLaw.avaliar rem_norma_rev_00410_alvo ⟨1, 10700, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00411 | ELO 8/2004 | Artigo duplicado: Art. 17, Art. 4, Art. 5, Art. 6, Art. 8, Art. 14, Art. 15, Art. 16, Art. 18, Art. 19, Art. 20, Art. 23, Art. 24, Art. 28, Art. 29, Art. 30, Art. 31, Art. 36, Art. 37
theorem dup_00411 : (BrLaw.duplicados [200, 300, 400, 500, 600, 800, 1700, 1000, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2200, 2300, 2400, 2600, 2700, 2800, 2900, 3000, 3100, 3500, 3600, 3700, 400, 500, 600, 700, 800, 1700, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2200, 2300, 2400, 2600, 2800, 2900, 3000, 3100, 3500, 3600, 3700, 3800, 3900]).contains 1700 = true := by decide +kernel

end BrLaw.Achados.Mcr006
