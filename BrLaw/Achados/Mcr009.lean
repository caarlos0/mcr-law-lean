import BrLaw.Model
import BrLaw.Texto
import BrLaw.Historico
import BrLaw.Regras

/-!
# BrLaw.Achados.Mcr009

Arquivo gerado automaticamente por `scripts/gen_lean.py`.
Cada achado possui um teorema verificado pelo kernel (`decide +kernel`).
-/
namespace BrLaw.Achados.Mcr009

-- MCR-00641 | LC 49/2007 | Remissão à norma revogada LC 10/1996
def rem_norma_rev_00641_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00641 : BrLaw.avaliar rem_norma_rev_00641_alvo ⟨1, 3700, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00642 | LC 45/2006 | Remissão à norma revogada LC 11/1996
def rem_norma_rev_00642_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00642 : BrLaw.avaliar rem_norma_rev_00642_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00643 | LC 45/2006 | Remissão à norma revogada LC 11/1996
def rem_norma_rev_00643_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00643 : BrLaw.avaliar rem_norma_rev_00643_alvo ⟨1, 18200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00644 | LC 42/2005 | Cláusula genérica de revogação vedada após LC 107/2001 (20051208)
theorem rev_gen_00644 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20051208 = true := by decide +kernel

-- MCR-00645 | LC 41/2005 | Remissão à norma revogada LC 11/1996
def rem_norma_rev_00645_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00645 : BrLaw.avaliar rem_norma_rev_00645_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00646 | LC 39/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040730)
theorem rev_gen_00646 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040730 = true := by decide +kernel

-- MCR-00647 | LC 36/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20031222)
theorem rev_gen_00647 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20031222 = true := by decide +kernel

-- MCR-00648 | LC 36/2003 | Remissão à norma revogada LO 3381/2002
def rem_norma_rev_00648_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00648 : BrLaw.avaliar rem_norma_rev_00648_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00649 | LC 33/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030829)
theorem rev_gen_00649 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030829 = true := by decide +kernel

-- MCR-00650 | LC 32/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030829)
theorem rev_gen_00650 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030829 = true := by decide +kernel

-- MCR-00651 | LC 31/2003 | Remissão à norma revogada LO 3045/1996
def rem_norma_rev_00651_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00651 : BrLaw.avaliar rem_norma_rev_00651_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00652 | LC 30/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030714)
theorem rev_gen_00652 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030714 = true := by decide +kernel

-- MCR-00653 | LC 29/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030711)
theorem rev_gen_00653 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030711 = true := by decide +kernel

-- MCR-00654 | LC 29/2003 | Remissão à norma revogada LC 11/1996
def rem_norma_rev_00654_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00654 : BrLaw.avaliar rem_norma_rev_00654_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00655 | LC 12/1997 | Remissão à norma revogada LC 10/1996
def rem_norma_rev_00655_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00655 : BrLaw.avaliar rem_norma_rev_00655_alvo ⟨1, 10700, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00656 | LC 11/1996 | Artigo duplicado: Art. 104, Art. 106
theorem dup_00656 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 701, 800, 901, 1000, 1200, 1300, 1400, 1501, 1600, 1700, 1900, 2001, 2100, 2300, 2400, 2501, 2600, 2700, 2800, 2900, 3000, 3100, 3200, 3300, 3400, 3500, 3601, 3700, 3801, 3901, 4000, 4100, 4215, 4301, 4401, 4500, 4600, 4700, 4800, 4900, 5015, 5100, 5200, 5315, 5400, 5500, 5601, 5700, 5801, 5900, 6000, 6100, 6200, 6300, 6400, 6500, 6600, 6700, 6800, 6900, 7000, 7100, 7200, 7315, 7400, 7500, 7600, 7700, 7800, 7900, 8000, 8100, 8200, 8300, 8400, 8500, 8600, 8700, 8800, 8900, 9000, 9100, 9300, 9400, 9500, 9600, 9700, 9800, 9900, 10000, 10400, 10200, 10300, 10400, 10600, 10600, 10700, 10900, 11000, 11100, 11200, 11300, 11400, 11501, 11600, 11700, 11800, 11900, 12000, 12100, 12200, 12315, 12400, 12500, 12600, 12700, 12800, 12900, 13000, 13100, 13200, 13300, 13501, 13615, 13700, 13800, 13900, 14001]).contains 10400 = true := by decide +kernel

-- MCR-00657 | LC 1/1993 | Palavra repetida: "nana nana"
theorem rep_00657 : BrLaw.Texto.palavrasRepetidas ["nana", "nana"] = [0] := by decide +kernel

-- MCR-00658 | ELO 8/2004 | Artigo duplicado: Art. 17, Art. 18, Art. 3, Art. 4, Art. 5, Art. 6, Art. 8, Art. 9, Art. 13, Art. 14, Art. 15, Art. 16, Art. 19, Art. 20, Art. 564, Art. 22, Art. 23, Art. 24, Art. 26, Art. 28, Art. 29, Art. 30, Art. 31, Art. 35, Art. 36, Art. 37, Art. 38
theorem dup_00658 : (BrLaw.duplicados [200, 300, 400, 500, 600, 800, 1700, 1800, 900, 1000, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 56400, 2200, 2300, 2400, 2600, 2700, 2800, 2900, 3000, 3100, 3500, 3600, 3700, 3800, 300, 400, 500, 600, 700, 800, 1700, 1800, 900, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 56400, 2200, 2300, 2400, 2600, 2800, 2900, 3000, 3100, 3500, 3600, 3700, 3800, 3900]).contains 1700 = true := by decide +kernel

end BrLaw.Achados.Mcr009
