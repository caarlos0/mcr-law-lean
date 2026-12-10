import BrLaw.Model
import BrLaw.Texto
import BrLaw.Historico

/-!
# BrLaw.Achados.Mcr001

Arquivo gerado automaticamente por `scripts/gen_lean.py`.
Cada achado possui um teorema verificado pelo kernel (`decide +kernel`).
-/
namespace BrLaw.Achados.Mcr001

-- MCR-00001 | LO 5725/2026 | Artigo duplicado: Art. 22
theorem dup_00001 : (BrLaw.duplicados [100, 2200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2600, 2700, 2800, 2900, 3000, 3100, 3200, 3300, 3600, 3700, 3800, 3900, 4000, 4100, 4200, 4300, 4400, 4500, 4600, 4700, 4800, 4900, 5000, 5100, 5200, 5300, 5400, 5500, 5600, 5700, 5800, 59200, 6000, 6100, 6200, 6300, 6500, 6600, 6700, 6800, 6900, 7000, 7100, 7200, 7300, 7400, 7500, 7600, 7700, 7800, 7900, 8000, 8100]).contains 2200 = true := by decide +kernel

-- MCR-00002 | LO 5720/2026 | Artigo duplicado: Art. 19
theorem dup_00002 : (BrLaw.duplicados [1900, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2600, 2700, 2800, 2900, 3000, 3100, 3200, 3300, 3400, 3500, 3700, 3800, 3900, 4000, 4100, 4200, 4300, 4400, 4500, 4600, 4700, 4800, 4900, 5000, 5100, 5200, 5300, 5400, 5600, 5700, 5800, 5900, 6000, 6100, 6200, 6300, 6400, 6500]).contains 1900 = true := by decide +kernel

-- MCR-00003 | LO 5719/2026 | Artigo duplicado: Art. 8
theorem dup_00003 : (BrLaw.duplicados [100, 200, 800, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300, 2500, 2600, 2700, 2800, 2900, 3000, 3200, 3300, 3400, 3500, 3600, 3700, 3800, 3900, 4000, 4100, 4200, 4300]).contains 800 = true := by decide +kernel

-- MCR-00004 | LO 5668/2026 | Remissão à norma revogada LO 5471/2023
def rem_norma_rev_00004_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00004 : BrLaw.avaliar rem_norma_rev_00004_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00005 | LO 5667/2026 | Remissão à norma revogada LO 5470/2023
def rem_norma_rev_00005_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00005 : BrLaw.avaliar rem_norma_rev_00005_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00006 | LO 5658/2026 | Remissão à norma revogada LO 5469/2023
def rem_norma_rev_00006_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00006 : BrLaw.avaliar rem_norma_rev_00006_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00007 | LO 5655/2025 | Remissão à norma revogada LO 3877/2008
def rem_norma_rev_00007_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00007 : BrLaw.avaliar rem_norma_rev_00007_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00008 | LO 5651/2025 | Palavra repetida: "do do"
theorem rep_00008 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00009 | LO 5591/2025 | Artigo duplicado: Art. 1, Art. 3
theorem dup_00009 : (BrLaw.duplicados [100, 2200, 300, 400, 100, 1000, 300, 300]).contains 100 = true := by decide +kernel

-- MCR-00010 | LO 5582/2025 | Artigo duplicado: Art. 1, Art. 2, Art. 3, Art. 4, Art. 5, Art. 6, Art. 7
theorem dup_00010 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 700, 800, 100, 200, 300, 400, 500, 600, 700, 1000]).contains 100 = true := by decide +kernel

-- MCR-00011 | LO 5575/2025 | Artigo duplicado: Art. 1, Art. 2, Art. 3
theorem dup_00011 : (BrLaw.duplicados [100, 200, 300, 100, 9200, 1603, 1604, 2000, 2100, 2801, 2900, 2901, 2902, 2903, 5500, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400]).contains 100 = true := by decide +kernel

-- MCR-00012 | LO 5571/2025 | Artigo duplicado: Art. 2
theorem dup_00012 : (BrLaw.duplicados [100, 200, 200]).contains 200 = true := by decide +kernel

-- MCR-00013 | LO 5543/2024 | Palavra repetida: "sisis sisis"
theorem rep_00013 : BrLaw.Texto.palavrasRepetidas ["sisis", "sisis"] = [0] := by decide +kernel

-- MCR-00014 | LO 5542/2024 | Palavra repetida: "sisis sisis"
theorem rep_00014 : BrLaw.Texto.palavrasRepetidas ["sisis", "sisis"] = [0] := by decide +kernel

-- MCR-00015 | LO 5534/2024 | Remissão à norma revogada LO 3087/1997
def rem_norma_rev_00015_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00015 : BrLaw.avaliar rem_norma_rev_00015_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00016 | LO 5534/2024 | Remissão à norma revogada LO 2393/1990
def rem_norma_rev_00016_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00016 : BrLaw.avaliar rem_norma_rev_00016_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00017 | LO 5522/2024 | Palavra repetida: "stats stats"
theorem rep_00017 : BrLaw.Texto.palavrasRepetidas ["stats", "stats"] = [0] := by decide +kernel

-- MCR-00018 | LO 5522/2024 | Palavra repetida: "esses esses"
theorem rep_00018 : BrLaw.Texto.palavrasRepetidas ["esses", "esses"] = [0] := by decide +kernel

-- MCR-00019 | LO 5503/2024 | Remissão à norma revogada LO 3811/2007
def rem_norma_rev_00019_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00019 : BrLaw.avaliar rem_norma_rev_00019_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00020 | LO 5477/2023 | Remissão à norma revogada LC 57/2008
def rem_norma_rev_00020_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00020 : BrLaw.avaliar rem_norma_rev_00020_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00021 | LO 5465/2023 | Artigo duplicado: Art. 2
theorem dup_00021 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 200]).contains 200 = true := by decide +kernel

-- MCR-00022 | LO 5465/2023 | Palavra repetida: "do do"
theorem rep_00022 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00023 | LO 5440/2023 | Artigo duplicado: Art. 1
theorem dup_00023 : (BrLaw.duplicados [100, 100, 200]).contains 100 = true := by decide +kernel

-- MCR-00024 | LO 5425/2023 | Palavra repetida: "ojejo ojejo"
theorem rep_00024 : BrLaw.Texto.palavrasRepetidas ["ojejo", "ojejo"] = [0] := by decide +kernel

-- MCR-00025 | LO 5425/2023 | Palavra repetida: "olelo olelo"
theorem rep_00025 : BrLaw.Texto.palavrasRepetidas ["olelo", "olelo"] = [0] := by decide +kernel

-- MCR-00026 | LO 5425/2023 | Palavra repetida: "sisis sisis"
theorem rep_00026 : BrLaw.Texto.palavrasRepetidas ["sisis", "sisis"] = [0] := by decide +kernel

-- MCR-00027 | LO 5425/2023 | Palavra repetida: "olelo olelo"
theorem rep_00027 : BrLaw.Texto.palavrasRepetidas ["olelo", "olelo"] = [0] := by decide +kernel

-- MCR-00028 | LO 5425/2023 | Palavra repetida: "olelo olelo"
theorem rep_00028 : BrLaw.Texto.palavrasRepetidas ["olelo", "olelo"] = [0] := by decide +kernel

-- MCR-00029 | LO 5425/2023 | Palavra repetida: "olslo olslo"
theorem rep_00029 : BrLaw.Texto.palavrasRepetidas ["olslo", "olslo"] = [0] := by decide +kernel

-- MCR-00030 | LO 5425/2023 | Palavra repetida: "sisis sisis"
theorem rep_00030 : BrLaw.Texto.palavrasRepetidas ["sisis", "sisis"] = [0] := by decide +kernel

-- MCR-00031 | LO 5425/2023 | Palavra repetida: "eisjo eisjo"
theorem rep_00031 : BrLaw.Texto.palavrasRepetidas ["eisjo", "eisjo"] = [0] := by decide +kernel

-- MCR-00032 | LO 5425/2023 | Palavra repetida: "na na"
theorem rep_00032 : BrLaw.Texto.palavrasRepetidas ["na", "na"] = [0] := by decide +kernel

-- MCR-00033 | LO 5417/2023 | Palavra repetida: "do do"
theorem rep_00033 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00034 | LO 5409/2023 | Artigo duplicado: Art. 1
theorem dup_00034 : (BrLaw.duplicados [100, 100, 200, 400, 300]).contains 100 = true := by decide +kernel

-- MCR-00035 | LO 5384/2022 | Artigo duplicado: Art. 2
theorem dup_00035 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 200]).contains 200 = true := by decide +kernel

-- MCR-00036 | LO 5379/2022 | Remissão à norma revogada LO 3699/2006
def rem_norma_rev_00036_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00036 : BrLaw.avaliar rem_norma_rev_00036_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00037 | LO 5370/2022 | Palavra repetida: "exoxoxoxo exoxoxoxo"
theorem rep_00037 : BrLaw.Texto.palavrasRepetidas ["exoxoxoxo", "exoxoxoxo"] = [0] := by decide +kernel

-- MCR-00038 | LO 5364/2022 | Remissão à norma revogada LO 4609/2013
def rem_norma_rev_00038_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00038 : BrLaw.avaliar rem_norma_rev_00038_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00039 | LO 5364/2022 | Remissão à norma revogada LO 4609/2013
def rem_norma_rev_00039_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00039 : BrLaw.avaliar rem_norma_rev_00039_alvo ⟨1, 900, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00040 | LO 5346/2022 | Remissão à norma revogada LO 4827/2015
def rem_norma_rev_00040_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00040 : BrLaw.avaliar rem_norma_rev_00040_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00041 | LO 5333/2022 | Artigo duplicado: Art. 1, Art. 2, Art. 4, Art. 92
theorem dup_00041 : (BrLaw.duplicados [100, 200, 600, 400, 9200, 100, 200, 601, 400, 9200, 500]).contains 100 = true := by decide +kernel

-- MCR-00042 | LO 5257/2021 | Palavra repetida: "nos nos"
theorem rep_00042 : BrLaw.Texto.palavrasRepetidas ["nos", "nos"] = [0] := by decide +kernel

-- MCR-00043 | LO 5255/2021 | Artigo duplicado: Art. 2
theorem dup_00043 : (BrLaw.duplicados [100, 200, 300, 400, 500, 200]).contains 200 = true := by decide +kernel

-- MCR-00044 | LO 5231/2021 | Remissão à norma revogada LO 3744/2007
def rem_norma_rev_00044_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00044 : BrLaw.avaliar rem_norma_rev_00044_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00045 | LO 5230/2021 | Palavra repetida: "do do"
theorem rep_00045 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00046 | LO 5220/2020 | Palavra repetida: "de de"
theorem rep_00046 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00047 | LO 5217/2020 | Palavra repetida: "de de"
theorem rep_00047 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00048 | LO 5193/2020 | Remissão à norma revogada LC 57/2008
def rem_norma_rev_00048_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00048 : BrLaw.avaliar rem_norma_rev_00048_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00049 | LO 5189/2020 | Artigo duplicado: Art. 2, Art. 3, Art. 4, Art. 5
theorem dup_00049 : (BrLaw.duplicados [200, 300, 400, 500, 100, 200, 300, 400, 500]).contains 200 = true := by decide +kernel

-- MCR-00050 | LO 5172/2020 | Remissão à norma revogada LO 3515/2003
def rem_norma_rev_00050_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00050 : BrLaw.avaliar rem_norma_rev_00050_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00051 | LO 5154/2019 | Palavra repetida: "que que"
theorem rep_00051 : BrLaw.Texto.palavrasRepetidas ["que", "que"] = [0] := by decide +kernel

-- MCR-00052 | LO 5152/2019 | Palavra repetida: "na na"
theorem rep_00052 : BrLaw.Texto.palavrasRepetidas ["na", "na"] = [0] := by decide +kernel

-- MCR-00053 | LO 5138/2019 | Remissão à norma revogada LO 3671/2006
def rem_norma_rev_00053_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00053 : BrLaw.avaliar rem_norma_rev_00053_alvo ⟨1, 100, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00054 | LO 5040/2018 | Remissão à norma revogada LO 3274/2000
def rem_norma_rev_00054_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00054 : BrLaw.avaliar rem_norma_rev_00054_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00055 | LO 5030/2018 | Artigo duplicado: Art. 2
theorem dup_00055 : (BrLaw.duplicados [100, 200, 200, 300]).contains 200 = true := by decide +kernel

-- MCR-00056 | LO 4982/2017 | Remissão à norma revogada LO 4609/2013
def rem_norma_rev_00056_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00056 : BrLaw.avaliar rem_norma_rev_00056_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00057 | LO 4938/2017 | Palavra repetida: "do do"
theorem rep_00057 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00058 | LO 4938/2017 | Remissão à norma revogada LO 3675/2006
def rem_norma_rev_00058_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00058 : BrLaw.avaliar rem_norma_rev_00058_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00059 | LO 4926/2017 | Remissão à norma revogada LO 4739/2015
def rem_norma_rev_00059_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00059 : BrLaw.avaliar rem_norma_rev_00059_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00060 | LO 4911/2016 | Remissão à norma revogada LO 4739/2015
def rem_norma_rev_00060_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00060 : BrLaw.avaliar rem_norma_rev_00060_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00061 | LO 4903/2016 | Remissão à norma revogada LO 4663/2014
def rem_norma_rev_00061_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00061 : BrLaw.avaliar rem_norma_rev_00061_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00062 | LO 4902/2016 | Palavra repetida: "do do"
theorem rep_00062 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00063 | LO 4879/2016 | Palavra repetida: "mento mento"
theorem rep_00063 : BrLaw.Texto.palavrasRepetidas ["mento", "mento"] = [0] := by decide +kernel

-- MCR-00064 | LO 4846/2016 | Remissão à norma revogada LO 4739/2015
def rem_norma_rev_00064_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00064 : BrLaw.avaliar rem_norma_rev_00064_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00065 | LO 4833/2016 | Artigo duplicado: Art. 1
theorem dup_00065 : (BrLaw.duplicados [100, 100, 200]).contains 100 = true := by decide +kernel

-- MCR-00066 | LO 4819/2015 | Remissão à norma revogada LO 3515/2003
def rem_norma_rev_00066_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00066 : BrLaw.avaliar rem_norma_rev_00066_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00067 | LO 4815/2015 | Palavra repetida: "do do"
theorem rep_00067 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00068 | LO 4815/2015 | Palavra repetida: "do do"
theorem rep_00068 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00069 | LO 4815/2015 | Palavra repetida: "do do"
theorem rep_00069 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00070 | LO 4815/2015 | Palavra repetida: "do do"
theorem rep_00070 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00071 | LO 4815/2015 | Palavra repetida: "do do"
theorem rep_00071 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00072 | LO 4804/2015 | Remissão à norma revogada LO 2505/1991
def rem_norma_rev_00072_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00072 : BrLaw.avaliar rem_norma_rev_00072_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00073 | LO 4803/2015 | Artigo duplicado: Art. 6-O
theorem dup_00073 : (BrLaw.duplicados [100, 200, 300, 400, 500, 615, 615, 700, 800]).contains 615 = true := by decide +kernel

-- MCR-00074 | LO 4784/2015 | Artigo duplicado: Art. 9
theorem dup_00074 : (BrLaw.duplicados [100, 900, 615, 700, 815, 900, 1000, 1100, 1215, 1315, 1400, 1500, 1600, 1800, 1915, 2101, 2300, 2400, 2500, 2600, 2700, 2800]).contains 900 = true := by decide +kernel

-- MCR-00075 | LO 4774/2015 | Remissão à norma revogada LO 4739/2015
def rem_norma_rev_00075_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00075 : BrLaw.avaliar rem_norma_rev_00075_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00076 | LO 4761/2015 | Remissão à norma revogada LO 3158/1998
def rem_norma_rev_00076_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00076 : BrLaw.avaliar rem_norma_rev_00076_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00077 | LO 4759/2015 | Artigo duplicado: Art. 10, Art. 17-A, Art. 18-O
theorem dup_00077 : (BrLaw.duplicados [100, 200, 1000, 201, 300, 401, 601, 700, 800, 900, 1000, 1100, 1201, 1300, 1400, 1601, 1701, 1815, 1701, 1815, 1900, 2000, 2101, 2200, 2300, 2415, 2500, 2601, 2701, 2815, 2901, 3000, 3100, 3201, 3301, 3401, 3615, 3700, 3800, 3900]).contains 1000 = true := by decide +kernel

-- MCR-00078 | LO 4751/2015 | Palavra repetida: "do do"
theorem rep_00078 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00079 | LO 4744/2015 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00079_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00079 : BrLaw.avaliar rem_norma_rev_00079_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00080 | LO 4742/2015 | Palavra repetida: "ao ao"
theorem rep_00080 : BrLaw.Texto.palavrasRepetidas ["ao", "ao"] = [0] := by decide +kernel

end BrLaw.Achados.Mcr001
