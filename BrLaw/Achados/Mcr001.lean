import BrLaw.Model
import BrLaw.Texto
import BrLaw.Historico

/-!
# BrLaw.Achados.Mcr001

Arquivo gerado automaticamente por `scripts/gen_lean.py`.
Cada achado possui um teorema verificado pelo kernel (`decide +kernel`).
-/
namespace BrLaw.Achados.Mcr001

-- MCR-00001 | LO 5725/2026 | Artigo duplicado: Art. 22, Art. 42
theorem dup_00001 : (BrLaw.duplicados [100, 2200, 300, 4200, 500, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2600, 2700, 2800, 2900, 3000, 3100, 3200, 3300, 3400, 3500, 3600, 3700, 3800, 3900, 4000, 4100, 4200, 4300, 4400, 4500, 4600, 4700, 4800, 4900, 5000, 5100, 5200, 5300, 5400, 5500, 5600, 5700, 5800, 6000, 6100, 6200, 6300, 6500, 6600, 6700, 6800, 6900, 7000, 7100, 7200, 7300, 7400, 7500, 7600, 7700, 7800, 7900, 8000, 8100]).contains 2200 = true := by decide +kernel

-- MCR-00002 | LO 5709/2026 | Palavra repetida: "cece cece"
theorem rep_00002 : BrLaw.Texto.palavrasRepetidas ["cece", "cece"] = [0] := by decide +kernel

-- MCR-00003 | LO 5668/2026 | Remissão à norma revogada LO 5471/2023
def rem_norma_rev_00003_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00003 : BrLaw.avaliar rem_norma_rev_00003_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00004 | LO 5667/2026 | Remissão à norma revogada LO 5470/2023
def rem_norma_rev_00004_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00004 : BrLaw.avaliar rem_norma_rev_00004_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00005 | LO 5658/2026 | Remissão à norma revogada LO 5469/2023
def rem_norma_rev_00005_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00005 : BrLaw.avaliar rem_norma_rev_00005_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00006 | LO 5655/2025 | Remissão à norma revogada LO 3877/2008
def rem_norma_rev_00006_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00006 : BrLaw.avaliar rem_norma_rev_00006_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00007 | LO 5632/2025 | Remissão à norma revogada LO 3167/1998
def rem_norma_rev_00007_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00007 : BrLaw.avaliar rem_norma_rev_00007_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00008 | LO 5599/2025 | Art. 7 não encontrado em LO 5133/2019
def rem_art_inex_00008_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node (.node (.node (.node (.node .leaf { num := 200, revogado := false, paragrafosEnumerados := true, paragrafos := (.node (.node .leaf 100 .leaf) 200 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node .leaf { num := 500, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 600, revogado := false, paragrafosEnumerados := true, paragrafos := (.node (.node (.node .leaf 200 .leaf) 300 .leaf) 400 (.node .leaf 1000 .leaf)), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)) { num := 800, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node (.node .leaf { num := 900, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 1000, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 1100, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node .leaf { num := 1200, revogado := false, paragrafosEnumerados := true, paragrafos := (.node (.node .leaf 100 .leaf) 200 (.node .leaf 300 .leaf)), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf))) { num := 1300, revogado := false, paragrafosEnumerados := true, paragrafos := (.node (.node .leaf 100 .leaf) 200 (.node .leaf 300 .leaf)), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node (.node (.node .leaf { num := 1400, revogado := false, paragrafosEnumerados := true, paragrafos := (.node .leaf 1 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 1500, revogado := false, paragrafosEnumerados := true, paragrafos := (.node (.node .leaf 1000 .leaf) 2000 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 1600, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node .leaf { num := 1700, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 1800, revogado := false, paragrafosEnumerados := true, paragrafos := (.node (.node .leaf 200 .leaf) 1000 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)) { num := 1900, revogado := false, paragrafosEnumerados := true, paragrafos := (.node .leaf 1 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node (.node .leaf { num := 2000, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 2100, revogado := false, paragrafosEnumerados := true, paragrafos := (.node (.node .leaf 100 .leaf) 200 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 2200, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node .leaf { num := 2300, revogado := false, paragrafosEnumerados := true, paragrafos := (.node (.node .leaf 100 .leaf) 200 (.node .leaf 300 .leaf)), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)))) { num := 2400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node (.node (.node (.node .leaf { num := 2500, revogado := false, paragrafosEnumerados := true, paragrafos := (.node .leaf 1 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 2600, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 2700, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node .leaf { num := 2800, revogado := false, paragrafosEnumerados := true, paragrafos := (.node (.node .leaf 1000 .leaf) 2000 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 2900, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)) { num := 3000, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node (.node .leaf { num := 3100, revogado := false, paragrafosEnumerados := true, paragrafos := (.node .leaf 1 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 3200, revogado := false, paragrafosEnumerados := true, paragrafos := (.node (.node .leaf 100 .leaf) 200 (.node .leaf 300 .leaf)), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 3300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node .leaf { num := 3400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf))) { num := 3500, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node (.node (.node .leaf { num := 3600, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 3700, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 3800, revogado := false, paragrafosEnumerados := true, paragrafos := (.node .leaf 1 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node .leaf { num := 3900, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)) { num := 4000, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node (.node .leaf { num := 4100, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 4200, revogado := false, paragrafosEnumerados := true, paragrafos := (.node .leaf 1 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 4300, revogado := false, paragrafosEnumerados := true, paragrafos := (.node .leaf 1 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node .leaf { num := 4400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf))))), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00008 : BrLaw.avaliar rem_art_inex_00008_alvo ⟨1, 700, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00009 | LO 5591/2025 | Artigo duplicado: Art. 1, Art. 3, Art. 10, Art. 24
theorem dup_00009 : (BrLaw.duplicados [100, 200, 300, 400, 100, 1000, 300, 2400, 1000, 300, 2400]).contains 100 = true := by decide +kernel

-- MCR-00010 | LO 5582/2025 | Artigo duplicado: Art. 1, Art. 2, Art. 3, Art. 4, Art. 5, Art. 6, Art. 7, Art. 8
theorem dup_00010 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 700, 800, 100, 200, 300, 400, 500, 600, 700, 800, 900, 1000]).contains 100 = true := by decide +kernel

-- MCR-00011 | LO 5580/2025 | Artigo duplicado: Art. 2
theorem dup_00011 : (BrLaw.duplicados [100, 800, 200, 200]).contains 200 = true := by decide +kernel

-- MCR-00012 | LO 5575/2025 | Artigo duplicado: Art. 1, Art. 3, Art. 9
theorem dup_00012 : (BrLaw.duplicados [100, 200, 300, 100, 900, 1602, 1603, 1604, 1605, 2000, 2100, 2800, 2801, 2900, 2901, 2902, 2903, 5500, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400]).contains 100 = true := by decide +kernel

-- MCR-00013 | LO 5571/2025 | Artigo duplicado: Art. 2
theorem dup_00013 : (BrLaw.duplicados [100, 200, 200]).contains 200 = true := by decide +kernel

-- MCR-00014 | LO 5568/2025 | Art. 5 não encontrado em LO 4467/2012
def rem_art_inex_00014_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node (.node (.node .leaf { num := 300, revogado := false, paragrafosEnumerados := true, paragrafos := (.node (.node .leaf 100 .leaf) 200 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 600, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node .leaf { num := 705, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)) { num := 800, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node .leaf { num := 1000, revogado := false, paragrafosEnumerados := true, paragrafos := (.node .leaf 1 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 1200, revogado := false, paragrafosEnumerados := true, paragrafos := (.node (.node (.node .leaf 100 .leaf) 200 (.node .leaf 300 .leaf)) 400 (.node (.node .leaf 500 .leaf) 600 .leaf)), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node .leaf { num := 1201, revogado := false, paragrafosEnumerados := true, paragrafos := (.node .leaf 1 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf))) { num := 1300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node (.node .leaf { num := 1400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 1700, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node .leaf { num := 1815, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)) { num := 1900, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node .leaf { num := 2000, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 2100, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node .leaf { num := 2201, revogado := false, paragrafosEnumerados := true, paragrafos := (.node .leaf 200 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)))), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00014 : BrLaw.avaliar rem_art_inex_00014_alvo ⟨1, 500, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00015 | LO 5568/2025 | Art. 7 não encontrado em LO 4467/2012
def rem_art_inex_00015_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node (.node (.node .leaf { num := 300, revogado := false, paragrafosEnumerados := true, paragrafos := (.node (.node .leaf 100 .leaf) 200 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 600, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node .leaf { num := 705, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)) { num := 800, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node .leaf { num := 1000, revogado := false, paragrafosEnumerados := true, paragrafos := (.node .leaf 1 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 1200, revogado := false, paragrafosEnumerados := true, paragrafos := (.node (.node (.node .leaf 100 .leaf) 200 (.node .leaf 300 .leaf)) 400 (.node (.node .leaf 500 .leaf) 600 .leaf)), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node .leaf { num := 1201, revogado := false, paragrafosEnumerados := true, paragrafos := (.node .leaf 1 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf))) { num := 1300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node (.node .leaf { num := 1400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 1700, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node .leaf { num := 1815, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)) { num := 1900, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node .leaf { num := 2000, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 2100, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node .leaf { num := 2201, revogado := false, paragrafosEnumerados := true, paragrafos := (.node .leaf 200 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)))), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00015 : BrLaw.avaliar rem_art_inex_00015_alvo ⟨1, 700, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00016 | LO 5568/2025 | Art. 18 não encontrado em LO 4467/2012
def rem_art_inex_00016_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node (.node (.node .leaf { num := 300, revogado := false, paragrafosEnumerados := true, paragrafos := (.node (.node .leaf 100 .leaf) 200 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 600, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node .leaf { num := 705, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)) { num := 800, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node .leaf { num := 1000, revogado := false, paragrafosEnumerados := true, paragrafos := (.node .leaf 1 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 1200, revogado := false, paragrafosEnumerados := true, paragrafos := (.node (.node (.node .leaf 100 .leaf) 200 (.node .leaf 300 .leaf)) 400 (.node (.node .leaf 500 .leaf) 600 .leaf)), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node .leaf { num := 1201, revogado := false, paragrafosEnumerados := true, paragrafos := (.node .leaf 1 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf))) { num := 1300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node (.node .leaf { num := 1400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 1700, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node .leaf { num := 1815, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)) { num := 1900, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node .leaf { num := 2000, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 2100, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node .leaf { num := 2201, revogado := false, paragrafosEnumerados := true, paragrafos := (.node .leaf 200 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)))), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00016 : BrLaw.avaliar rem_art_inex_00016_alvo ⟨1, 1800, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00017 | LO 5534/2024 | Remissão à norma revogada LO 2393/1990
def rem_norma_rev_00017_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00017 : BrLaw.avaliar rem_norma_rev_00017_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00018 | LO 5512/2024 | Palavra repetida: "de de"
theorem rep_00018 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00019 | LO 5503/2024 | Remissão à norma revogada LO 3811/2007
def rem_norma_rev_00019_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00019 : BrLaw.avaliar rem_norma_rev_00019_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00020 | LO 5501/2024 | Artigo duplicado: Art. 2
theorem dup_00020 : (BrLaw.duplicados [100, 200, 200, 300]).contains 200 = true := by decide +kernel

-- MCR-00021 | LO 5477/2023 | Remissão à norma revogada LC 57/2008
def rem_norma_rev_00021_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00021 : BrLaw.avaliar rem_norma_rev_00021_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00022 | LO 5409/2023 | Artigo duplicado: Art. 1, Art. 4
theorem dup_00022 : (BrLaw.duplicados [100, 100, 200, 400, 300, 400, 400]).contains 100 = true := by decide +kernel

-- MCR-00023 | LO 5379/2022 | Remissão à norma revogada LO 3699/2006
def rem_norma_rev_00023_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00023 : BrLaw.avaliar rem_norma_rev_00023_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00024 | LO 5306/2022 | Art. 30 não encontrado em LO 3627/2005
def rem_art_inex_00024_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node (.node (.node (.node .leaf { num := 200, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 300, revogado := false, paragrafosEnumerados := true, paragrafos := (.node (.node (.node .leaf 1 .leaf) 100 .leaf) 200 (.node .leaf 300 .leaf)), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 400, revogado := false, paragrafosEnumerados := true, paragrafos := (.node (.node .leaf 100 .leaf) 200 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node .leaf { num := 500, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 600, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)) { num := 800, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node (.node .leaf { num := 1000, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 1100, revogado := false, paragrafosEnumerados := true, paragrafos := (.node .leaf 1 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 1200, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node .leaf { num := 1300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 1400, revogado := false, paragrafosEnumerados := true, paragrafos := (.node .leaf 1 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf))) { num := 1500, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node (.node (.node .leaf { num := 1600, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 1700, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 1800, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node .leaf { num := 1900, revogado := false, paragrafosEnumerados := true, paragrafos := (.node (.node (.node .leaf 100 .leaf) 200 .leaf) 300 (.node .leaf 400 .leaf)), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 2000, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)) { num := 2200, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node (.node .leaf { num := 2300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 2500, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 2600, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node .leaf { num := 2700, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)))), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00024 : BrLaw.avaliar rem_art_inex_00024_alvo ⟨1, 3000, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00025 | LO 5.263/2021 | Art. 7 não encontrado em LO 5232/2021
def rem_art_inex_00025_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node (.node .leaf { num := 100, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 200, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node .leaf { num := 300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)) { num := 400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node .leaf { num := 600, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 800, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00025 : BrLaw.avaliar rem_art_inex_00025_alvo ⟨1, 700, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00026 | LO 5259/2021 | Art. 3 não encontrado em LO 4949/2017
def rem_art_inex_00026_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node (.node .leaf { num := 100, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 200, revogado := false, paragrafosEnumerados := true, paragrafos := (.node .leaf 1 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 315, revogado := false, paragrafosEnumerados := true, paragrafos := (.node (.node .leaf 101 .leaf) 200 (.node .leaf 300 .leaf)), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node .leaf { num := 400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 500, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00026 : BrLaw.avaliar rem_art_inex_00026_alvo ⟨1, 300, 100, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00027 | LO 5257/2021 | Palavra repetida: "nos nos"
theorem rep_00027 : BrLaw.Texto.palavrasRepetidas ["nos", "nos"] = [0] := by decide +kernel

-- MCR-00028 | LO 5255/2021 | Artigo duplicado: Art. 2
theorem dup_00028 : (BrLaw.duplicados [100, 200, 300, 400, 500, 1100, 200]).contains 200 = true := by decide +kernel

-- MCR-00029 | LO 5251/2021 | Artigo duplicado: Art. 238
theorem dup_00029 : (BrLaw.duplicados [1000, 2300, 23102, 23200, 23201, 23300, 23400, 23500, 23600, 23700, 23701, 23702, 23800, 23801, 23800, 23803, 23900, 200, 400]).contains 23800 = true := by decide +kernel

-- MCR-00030 | LO 5233/2021 | Art. 2 não encontrado em LO 3226/1999
def rem_art_inex_00030_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node (.node .leaf { num := 100, revogado := false, paragrafosEnumerados := true, paragrafos := (.node .leaf 1 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 400, revogado := false, paragrafosEnumerados := true, paragrafos := (.node (.node (.node .leaf 100 .leaf) 200 .leaf) 300 (.node (.node .leaf 400 .leaf) 500 .leaf)), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node .leaf { num := 500, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 800, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00030 : BrLaw.avaliar rem_art_inex_00030_alvo ⟨1, 200, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00031 | LO 5231/2021 | Artigo duplicado: Art. 10
theorem dup_00031 : (BrLaw.duplicados [1000, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100]).contains 1000 = true := by decide +kernel

-- MCR-00032 | LO 5231/2021 | Remissão à norma revogada LO 3744/2007
def rem_norma_rev_00032_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00032 : BrLaw.avaliar rem_norma_rev_00032_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00033 | LO 5230/2021 | Palavra repetida: "do do"
theorem rep_00033 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00034 | LO 5222/2021 | Artigo duplicado: Art. 10, Art. 20
theorem dup_00034 : (BrLaw.duplicados [1000, 2000, 300, 400, 500, 600, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100]).contains 1000 = true := by decide +kernel

-- MCR-00035 | LO 5219/2020 | Artigo duplicado: Art. 10
theorem dup_00035 : (BrLaw.duplicados [1000, 200, 3000, 4000, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1400, 1600, 1700, 1800]).contains 1000 = true := by decide +kernel

-- MCR-00036 | LO 5217/2020 | Palavra repetida: "de de"
theorem rep_00036 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00037 | LO 5199/2020 | Artigo duplicado: Art. 10
theorem dup_00037 : (BrLaw.duplicados [1000, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200]).contains 1000 = true := by decide +kernel

-- MCR-00038 | LO 5172/2020 | Remissão à norma revogada LO 3515/2003
def rem_norma_rev_00038_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00038 : BrLaw.avaliar rem_norma_rev_00038_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00039 | LO 5154/2019 | Palavra repetida: "que que"
theorem rep_00039 : BrLaw.Texto.palavrasRepetidas ["que", "que"] = [0] := by decide +kernel

-- MCR-00040 | LO 5152/2019 | Artigo duplicado: Art. 10
theorem dup_00040 : (BrLaw.duplicados [1000, 2000, 300, 4000, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800]).contains 1000 = true := by decide +kernel

-- MCR-00041 | LO 5061/2018 | Artigo duplicado: Art. 1
theorem dup_00041 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 100, 1800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2600, 2700, 2800, 2900, 3000, 3100, 3200, 3300, 3400, 3500, 3600, 3700, 3800, 3900, 4000, 4100, 4200, 4300, 4400, 4500, 4600, 4700, 4800, 4900, 5000, 5100, 5200, 5300, 5400, 5500, 5600, 5700, 5800, 6000, 6100, 6200, 6300, 6400, 6500]).contains 100 = true := by decide +kernel

-- MCR-00042 | LO 5058/2018 | Artigo duplicado: Art. 10
theorem dup_00042 : (BrLaw.duplicados [1000, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700]).contains 1000 = true := by decide +kernel

-- MCR-00043 | LO 5040/2018 | Artigo duplicado: Art. 10
theorem dup_00043 : (BrLaw.duplicados [1000, 200, 300, 400, 500, 600, 700, 800, 900, 1000]).contains 1000 = true := by decide +kernel

-- MCR-00044 | LO 5040/2018 | Remissão à norma revogada LO 3274/2000
def rem_norma_rev_00044_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00044 : BrLaw.avaliar rem_norma_rev_00044_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00045 | LO 5030/2018 | Artigo duplicado: Art. 2
theorem dup_00045 : (BrLaw.duplicados [100, 200, 200, 300]).contains 200 = true := by decide +kernel

-- MCR-00046 | LO 4982/2017 | Artigo duplicado: Art. 12
theorem dup_00046 : (BrLaw.duplicados [100, 1200, 400, 500, 600, 900, 1000, 1200, 1401, 1500, 1615, 200]).contains 1200 = true := by decide +kernel

-- MCR-00047 | LO 4759/2015 | Artigo duplicado: Art. 17-A, Art. 18-O
theorem dup_00047 : (BrLaw.duplicados [100, 200, 101, 201, 300, 4001, 601, 700, 800, 900, 1000, 1100, 1300, 1400, 1501, 1701, 1815, 1701, 1815, 1900, 2000, 2101, 2200, 2300, 2415, 2500, 2601, 2701, 2815, 3201, 3301, 3401, 3501, 3615, 3700, 3800, 3900]).contains 1701 = true := by decide +kernel

-- MCR-00048 | LO 4713/2014 | Palavra repetida: "do do"
theorem rep_00048 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00049 | LO 4710/2014 | Artigo duplicado: Art. 2
theorem dup_00049 : (BrLaw.duplicados [200, 315, 515, 615, 715, 815, 900, 1000, 1100, 1215, 1300, 1400, 1501, 1600, 1700, 200, 200, 200, 200, 200, 200, 200]).contains 200 = true := by decide +kernel

-- MCR-00050 | LO 4544/2013 | Remissão à norma revogada LO 2463/1991
def rem_norma_rev_00050_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00050 : BrLaw.avaliar rem_norma_rev_00050_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00051 | LO 4536/2013 | Palavra repetida: "do do"
theorem rep_00051 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00052 | LO 4535/2013 | Remissão à norma revogada LO 3755/2007
def rem_norma_rev_00052_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00052 : BrLaw.avaliar rem_norma_rev_00052_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00053 | LO 4529/2013 | Remissão à norma revogada LO 3469/2003
def rem_norma_rev_00053_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00053 : BrLaw.avaliar rem_norma_rev_00053_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00054 | LO 4529/2013 | Remissão à norma revogada LO 3460/2002
def rem_norma_rev_00054_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00054 : BrLaw.avaliar rem_norma_rev_00054_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00055 | LO 4528/2013 | Remissão à norma revogada LO 3039/1996
def rem_norma_rev_00055_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00055 : BrLaw.avaliar rem_norma_rev_00055_alvo ⟨1, 100, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00056 | LO 4507/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00056_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00056 : BrLaw.avaliar rem_norma_rev_00056_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00057 | LO 4506/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00057_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00057 : BrLaw.avaliar rem_norma_rev_00057_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00058 | LO 4498/2012 | Remissão à norma revogada LO 1443/1983
def rem_norma_rev_00058_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00058 : BrLaw.avaliar rem_norma_rev_00058_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00059 | LO 4484/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00059_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00059 : BrLaw.avaliar rem_norma_rev_00059_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00060 | LO 4453/2012 | Artigo duplicado: Art. 2
theorem dup_00060 : (BrLaw.duplicados [100, 200, 200, 400]).contains 200 = true := by decide +kernel

-- MCR-00061 | LO 4446/2012 | Artigo duplicado: Art. 2
theorem dup_00061 : (BrLaw.duplicados [100, 200, 200, 300, 400, 500, 600, 700, 800]).contains 200 = true := by decide +kernel

-- MCR-00062 | LO 4446/2012 | Remissão à norma revogada LO 4260/2010
def rem_norma_rev_00062_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00062 : BrLaw.avaliar rem_norma_rev_00062_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00063 | LO 4437/2012 | Remissão à norma revogada LC 57/2008
def rem_norma_rev_00063_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00063 : BrLaw.avaliar rem_norma_rev_00063_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00064 | LO 4433/2012 | Palavra repetida: "de de"
theorem rep_00064 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00065 | LO 4431/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00065_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00065 : BrLaw.avaliar rem_norma_rev_00065_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00066 | LO 4421/2012 | Artigo duplicado: Art. 2
theorem dup_00066 : (BrLaw.duplicados [100, 200, 200]).contains 200 = true := by decide +kernel

-- MCR-00067 | LO 4417/2012 | Artigo duplicado: Art. 5
theorem dup_00067 : (BrLaw.duplicados [100, 200, 300, 400, 500, 500, 600]).contains 500 = true := by decide +kernel

-- MCR-00068 | LO 4413/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00068_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00068 : BrLaw.avaliar rem_norma_rev_00068_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00069 | LO 4410/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00069_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00069 : BrLaw.avaliar rem_norma_rev_00069_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00070 | LO 4409/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00070_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00070 : BrLaw.avaliar rem_norma_rev_00070_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00071 | LO 4402/2012 | Artigo duplicado: Art. 2
theorem dup_00071 : (BrLaw.duplicados [100, 200, 300, 200]).contains 200 = true := by decide +kernel

-- MCR-00072 | LO 4397/2012 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00072_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00072 : BrLaw.avaliar rem_norma_rev_00072_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00073 | LO 4385/2011 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00073_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00073 : BrLaw.avaliar rem_norma_rev_00073_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00074 | LO 4366/2011 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00074_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00074 : BrLaw.avaliar rem_norma_rev_00074_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00075 | LO 4363/2011 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00075_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00075 : BrLaw.avaliar rem_norma_rev_00075_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00076 | LO 4349/2011 | Remissão à norma revogada LO 3877/2008
def rem_norma_rev_00076_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00076 : BrLaw.avaliar rem_norma_rev_00076_alvo ⟨1, 200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00077 | LO 4335/2011 | Art. 4 não encontrado em LO 3637/2005
def rem_art_inex_00077_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node (.node (.node .leaf { num := 200, revogado := false, paragrafosEnumerados := true, paragrafos := (.node (.node .leaf 100 .leaf) 200 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node .leaf { num := 500, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)) { num := 600, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node .leaf { num := 700, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 800, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)) { num := 900, revogado := false, paragrafosEnumerados := true, paragrafos := (.node (.node .leaf 100 .leaf) 200 .leaf), paragrafosRevogados := (.node .leaf 200 .leaf), incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node (.node .leaf { num := 1000, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 1100, revogado := true, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 1200, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node .leaf { num := 1300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 1400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf))), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00077 : BrLaw.avaliar rem_art_inex_00077_alvo ⟨1, 400, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00078 | LO 4330/2011 | Remissão à norma revogada LO 3513/2003
def rem_norma_rev_00078_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00078 : BrLaw.avaliar rem_norma_rev_00078_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00079 | LO 3900/2008 | Remissão à norma revogada LO 4260/2010
def rem_norma_rev_00079_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00079 : BrLaw.avaliar rem_norma_rev_00079_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00080 | LO 3826/2007 | Artigo duplicado: Art. 1
theorem dup_00080 : (BrLaw.duplicados [100, 100]).contains 100 = true := by decide +kernel

end BrLaw.Achados.Mcr001
