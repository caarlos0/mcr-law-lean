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

-- MCR-00401 | LC 29/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030711)
theorem rev_gen_00401 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030711 = true := by decide +kernel

-- MCR-00402 | LC 29/2003 | Remissão à norma revogada LC 11/1996
def rem_norma_rev_00402_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00402 : BrLaw.avaliar rem_norma_rev_00402_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00403 | LC 12/1997 | Remissão à norma revogada LC 10/1996
def rem_norma_rev_00403_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00403 : BrLaw.avaliar rem_norma_rev_00403_alvo ⟨1, 10700, 0, 0⟩ = .normaRevogada := by decide +kernel

end BrLaw.Achados.Mcr006
