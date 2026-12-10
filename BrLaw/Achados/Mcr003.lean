import BrLaw.Model
import BrLaw.Texto
import BrLaw.Historico

/-!
# BrLaw.Achados.Mcr003

Arquivo gerado automaticamente por `scripts/gen_lean.py`.
Cada achado possui um teorema verificado pelo kernel (`decide +kernel`).
-/
namespace BrLaw.Achados.Mcr003

-- MCR-00161 | LO 2204/1990 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00161_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00161 : BrLaw.avaliar rem_norma_rev_00161_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00162 | LO 2152/1989 | Artigo duplicado: Art. 3
theorem dup_00162 : (BrLaw.duplicados [100, 200, 300, 300]).contains 300 = true := by decide +kernel

-- MCR-00163 | LO 2166/1989 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00163_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00163 : BrLaw.avaliar rem_norma_rev_00163_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00164 | LO 2057/1989 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00164_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00164 : BrLaw.avaliar rem_norma_rev_00164_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00165 | LO 2016/1989 | Artigo duplicado: Art. 1
theorem dup_00165 : (BrLaw.duplicados [100, 100, 200]).contains 100 = true := by decide +kernel

-- MCR-00166 | LO 2002/1989 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00166_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00166 : BrLaw.avaliar rem_norma_rev_00166_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00167 | LO 1799/1988 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00167_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00167 : BrLaw.avaliar rem_norma_rev_00167_alvo ⟨1, 1500, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00168 | LO 1723/1987 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00168_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00168 : BrLaw.avaliar rem_norma_rev_00168_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00169 | LO 1675/1987 | Artigo duplicado: Art. 4, Art. 5, Art. 6
theorem dup_00169 : (BrLaw.duplicados [100, 200, 300, 400, 400, 500, 500, 600, 600, 700]).contains 400 = true := by decide +kernel

-- MCR-00170 | LO 1661/1986 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00170_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00170 : BrLaw.avaliar rem_norma_rev_00170_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00171 | LO 1657/1986 | Artigo duplicado: Art. 29, Art. 35
theorem dup_00171 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2600, 2700, 2800, 2900, 2900, 3000, 3100, 3200, 3300, 3400, 3500, 3500, 3600, 3700, 3800, 3900, 4000, 4100, 4200, 4300, 4400, 4500]).contains 2900 = true := by decide +kernel

-- MCR-00172 | LO 1651/1986 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00172_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00172 : BrLaw.avaliar rem_norma_rev_00172_alvo ⟨1, 1500, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00173 | LO 1651/1986 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00173_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00173 : BrLaw.avaliar rem_norma_rev_00173_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00174 | LO 1622/1986 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00174_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00174 : BrLaw.avaliar rem_norma_rev_00174_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00175 | LO 1494/1984 | Artigo duplicado: Art. 62
theorem dup_00175 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2600, 2700, 2800, 2900, 3000, 3100, 3200, 3300, 3400, 3500, 3600, 3700, 3800, 3900, 4000, 4100, 4200, 4300, 4400, 4500, 4600, 4700, 4800, 4900, 5000, 5100, 5200, 5300, 5400, 5500, 5600, 5700, 5800, 5900, 6000, 6100, 6200, 6200, 6300, 6400, 6500, 6600, 6700, 6800, 6900, 7000, 7100, 7200, 7300, 7400, 7500, 7600, 7700, 7800]).contains 6200 = true := by decide +kernel

-- MCR-00176 | LO 1397/1981 | Remissão à norma revogada LO 1358/1980
def rem_norma_rev_00176_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00176 : BrLaw.avaliar rem_norma_rev_00176_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00177 | LO 1281/1978 | Artigo duplicado: Art. 1
theorem dup_00177 : (BrLaw.duplicados [100, 100, 300]).contains 100 = true := by decide +kernel

-- MCR-00178 | LO 1121/1974 | Artigo duplicado: Art. 4, Art. 174
theorem dup_00178 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2600, 2700, 2800, 2900, 3000, 3100, 3200, 3300, 3400, 3500, 3600, 3700, 3800, 3900, 4000, 4100, 400, 4300, 4400, 4500, 4600, 4700, 4800, 4900, 5000, 5100, 5200, 5300, 5400, 5500, 5600, 5700, 5800, 5900, 6000, 6100, 6200, 6300, 6400, 6500, 6600, 6700, 6800, 6900, 7000, 7100, 7200, 7300, 7400, 7500, 7600, 7700, 7800, 7900, 8000, 8100, 8200, 8300, 8400, 8500, 8600, 8700, 8800, 8900, 9000, 9100, 9200, 9300, 9400, 9500, 9600, 9700, 9800, 9900, 10000, 10100, 10200, 10300, 10400, 10500, 10600, 10700, 10800, 10900, 11000, 11100, 11200, 11300, 11400, 11500, 11600, 11700, 11800, 11900, 12000, 12100, 12200, 12300, 12400, 12500, 12600, 12700, 12800, 12900, 13000, 13100, 13200, 13300, 13400, 13500, 13600, 13700, 13800, 13900, 14000, 14100, 14200, 14300, 14400, 14500, 14600, 14700, 14800, 14900, 15000, 15100, 15200, 15300, 15400, 15500, 15600, 15700, 15800, 15900, 16000, 16100, 16200, 16300, 16400, 16500, 16600, 16700, 16800, 16900, 17000, 17100, 17200, 17300, 17400, 17400, 17500, 17600, 17700, 17800, 17900, 18000, 18100, 18200, 18300, 18400, 18500, 18600, 18700, 18800, 18900, 19000, 19100, 19200, 19300, 19400, 19500, 19600, 19700, 19800, 19900, 20000, 20100, 20200, 20300, 20400, 20500]).contains 400 = true := by decide +kernel

-- MCR-00179 | LC 154/2024 | Artigo duplicado: Art. 88, Art. 110, Art. 122
theorem dup_00179 : (BrLaw.duplicados [100, 200, 300, 600, 700, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2300, 2400, 2500, 2800, 2900, 3100, 3300, 3500, 3600, 3700, 3800, 3900, 4000, 4100, 4200, 4300, 4400, 4500, 4600, 4700, 4800, 4900, 5000, 5300, 5500, 5600, 5700, 5800, 6000, 6100, 6200, 6300, 6400, 6500, 6600, 6700, 6900, 7000, 7200, 7300, 7400, 7500, 7600, 7700, 7800, 7900, 8000, 8200, 8300, 8400, 8500, 8600, 8700, 8800, 8900, 9000, 9100, 9200, 9300, 9400, 9500, 9600, 9700, 9800, 9900, 10100, 10400, 10500, 10600, 10700, 10800, 10900, 11000, 11100, 11200, 11300, 11400, 11500, 11600, 11700, 11800, 11900, 12000, 12100, 12200, 8100, 8800, 11000, 12200]).contains 8800 = true := by decide +kernel

-- MCR-00180 | LC 141/2022 | Artigo duplicado: Art. 7, Art. 1, Art. 16, Art. 17, Art. 27
theorem dup_00180 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2600, 2700, 2800, 2900, 3000, 3100, 3200, 3300, 3400, 3500, 3600, 3700, 3800, 3900, 4000, 4100, 4200, 4300, 4400, 4500, 4600, 4700, 4800, 4900, 5000, 5100, 5200, 5400, 5500, 5600, 5700, 5800, 5900, 6000, 6100, 6200, 6300, 6400, 6500, 6600, 6700, 6800, 6900, 7000, 7100, 7200, 7300, 7400, 7500, 700, 7700, 7800, 7900, 8000, 8100, 8200, 8300, 8400, 8500, 8600, 8700, 8800, 8900, 9000, 9100, 9200, 9300, 9400, 9500, 9600, 9700, 9800, 9900, 10200, 10300, 10400, 10500, 10900, 11000, 11100, 11200, 11300, 11400, 11500, 11600, 11700, 11800, 11900, 12000, 12100, 12200, 12300, 12400, 12500, 12600, 12700, 100, 12900, 13000, 13100, 13200, 13300, 13400, 13500, 13600, 13700, 13800, 13900, 100, 14200, 14300, 14400, 14500, 14600, 14700, 14800, 14900, 15000, 15100, 15200, 15300, 15400, 15500, 15600, 15700, 15800, 15900, 16000, 1600, 16200, 16300, 16500, 16600, 16700, 16800, 16900, 17000, 17100, 17200, 17300, 1700, 17500, 17600, 17700, 17800, 17900, 18000, 18100, 18200, 18300, 18400, 18500, 18600, 18700, 18800, 18900, 19000, 19100, 19200, 19300, 19400, 19500, 19600, 19700, 19800, 19900, 20000, 20100, 20200, 20300, 20400, 20500, 20600, 20700, 20800, 20900, 21000, 21100, 21200, 21300, 21400, 21500, 21600, 21700, 21800, 21900, 22000, 22100, 22200, 22300, 22400, 22500, 22600, 22700, 22800, 22900, 23000, 23100, 23200, 23300, 23400, 23500, 23600, 23700, 23800, 23900, 24000, 24100, 24200, 24300, 24400, 24500, 24600, 24700, 24800, 24900, 25000, 25100, 25200, 25300, 25400, 25500, 25600, 25700, 25800, 25900, 26000, 26100, 26200, 26300, 26400, 26500, 26600, 26700, 26800, 26900, 27000, 27100, 27200, 27300, 2700, 27500, 27600, 27700, 27800, 27900, 28000, 28100, 28200, 28300]).contains 700 = true := by decide +kernel

-- MCR-00181 | LC 140/2021 | Art. 258 não encontrado em LC 34/2003
def rem_art_inex_00181_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node (.node (.node .leaf { num := 100, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 200, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node .leaf { num := 300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)) { num := 301, revogado := false, paragrafosEnumerados := true, paragrafos := (.node .leaf 1 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node .leaf { num := 400, revogado := false, paragrafosEnumerados := true, paragrafos := (.node .leaf 1 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 401, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node .leaf { num := 600, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf))) { num := 700, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node (.node .leaf { num := 800, revogado := false, paragrafosEnumerados := true, paragrafos := (.node (.node .leaf 1 .leaf) 100 (.node .leaf 200 .leaf)), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 900, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node .leaf { num := 1000, revogado := false, paragrafosEnumerados := true, paragrafos := (.node .leaf 1 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)) { num := 1100, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node .leaf { num := 1200, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 1300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node .leaf { num := 1400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)))), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00181 : BrLaw.avaliar rem_art_inex_00181_alvo ⟨1, 25800, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00182 | LC 138/2021 | Artigo duplicado: Art. 1
theorem dup_00182 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2600, 2700, 2800, 2900, 3000, 3100, 3200, 3300, 3400, 3500, 3600, 3700, 3800, 3900, 4000, 4100, 4200, 4300, 4400, 4500, 4600, 4700, 4800, 4900, 5000, 5100, 5200, 5300, 5400, 5500, 5600, 5700, 5800, 5900, 6000, 6100, 6200, 6300, 6400, 6500, 6600, 6700, 6800, 6900, 7000, 7100, 7200, 7300, 7400, 7500, 7600, 7700, 7800, 7900, 8000, 8100, 8200, 8300, 8400, 8500, 8600, 8700, 8800, 8900, 9000, 9100, 9200, 9300, 9400, 9500, 9600, 9700, 9800, 9900, 10000, 10100, 10200, 10300, 10400, 10500, 10600, 10700, 10800, 10900, 11000, 11100, 11200, 11300, 11400, 11500, 11600, 11700, 11800, 11900, 12000, 12100, 12200, 12300, 12400, 12500, 12600, 12700, 12800, 12900, 13000, 13100, 13200, 13300, 13400, 13500, 13600, 13700, 13800, 13900, 14000, 14100, 14200, 14300, 14400, 14500, 14600, 14700, 14800, 14900, 15000, 15100, 15200, 15300, 15400, 15500, 15600, 15700, 15800, 15900, 16000, 16100, 16200, 16300, 16400, 16500, 16600, 16700, 16800, 16900, 17000, 17100, 17200, 17300, 17400, 17500, 17600, 17700, 100, 17900, 18000, 18100, 18200, 18300, 18400, 18500, 18600, 18700, 18800, 18900, 19000, 19100, 19200, 19300, 19400, 19500, 19600, 19700, 19800, 19900, 20000, 20100, 20200, 20300, 20400, 20500, 20700, 20800, 20900, 21000, 21100, 21200, 21300, 21400, 21500, 21600, 21700, 21800, 21900, 22000, 22100, 22200, 22300, 22400, 22500, 22600, 22700, 22800, 22900, 23000, 23100, 23200, 23300, 23400, 23500, 23600, 23700, 23800, 23900]).contains 100 = true := by decide +kernel

-- MCR-00183 | LC 137/2021 | Artigo duplicado: Art. 1
theorem dup_00183 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 100, 1400, 1500, 1600, 1800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2600, 2700, 2800, 2900]).contains 100 = true := by decide +kernel

-- MCR-00184 | LC 132/2021 | Artigo duplicado: Art. 1
theorem dup_00184 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 700, 800, 900, 28501, 100, 1200, 1300, 1400]).contains 100 = true := by decide +kernel

-- MCR-00185 | LC 129/2021 | Artigo duplicado: Art. 237, Art. 238
theorem dup_00185 : (BrLaw.duplicados [1000, 23000, 23100, 23101, 23102, 23200, 23201, 23300, 23500, 23600, 23700, 23701, 23700, 23800, 23801, 23800, 200, 300, 400, 500]).contains 23700 = true := by decide +kernel

-- MCR-00186 | LC 125/2020 | Artigo duplicado: Art. 10
theorem dup_00186 : (BrLaw.duplicados [1000, 200, 300, 400, 500, 600, 7000, 800, 900, 1000, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300]).contains 1000 = true := by decide +kernel

-- MCR-00187 | LC 117/2018 | Remissão à norma revogada LC 59/2008
def rem_norma_rev_00187_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00187 : BrLaw.avaliar rem_norma_rev_00187_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00188 | LC 111/2017 | Artigo duplicado: Art. 10
theorem dup_00188 : (BrLaw.duplicados [1000, 2000, 300, 400, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500]).contains 1000 = true := by decide +kernel

-- MCR-00189 | LC 111/2017 | Remissão à norma revogada LC 59/2008
def rem_norma_rev_00189_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00189 : BrLaw.avaliar rem_norma_rev_00189_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00190 | LC 90/2013 | Remissão à norma revogada LC 57/2008
def rem_norma_rev_00190_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00190 : BrLaw.avaliar rem_norma_rev_00190_alvo ⟨1, 1100, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00191 | LC 89/2013 | Remissão à norma revogada LC 57/2008
def rem_norma_rev_00191_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00191 : BrLaw.avaliar rem_norma_rev_00191_alvo ⟨1, 1100, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00192 | LC 78/2011 | Remissão à norma revogada LC 57/2008
def rem_norma_rev_00192_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00192 : BrLaw.avaliar rem_norma_rev_00192_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00193 | LC 49/2007 | Remissão à norma revogada LC 10/1996
def rem_norma_rev_00193_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00193 : BrLaw.avaliar rem_norma_rev_00193_alvo ⟨1, 3700, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00194 | LC 45/2006 | Remissão à norma revogada LC 11/1996
def rem_norma_rev_00194_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00194 : BrLaw.avaliar rem_norma_rev_00194_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00195 | LC 45/2006 | Remissão à norma revogada LC 11/1996
def rem_norma_rev_00195_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00195 : BrLaw.avaliar rem_norma_rev_00195_alvo ⟨1, 18200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00196 | LC 41/2005 | Remissão à norma revogada LC 11/1996
def rem_norma_rev_00196_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00196 : BrLaw.avaliar rem_norma_rev_00196_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00197 | LC 36/2003 | Remissão à norma revogada LO 3381/2002
def rem_norma_rev_00197_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00197 : BrLaw.avaliar rem_norma_rev_00197_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00198 | LC 31/2003 | Remissão à norma revogada LO 3045/1996
def rem_norma_rev_00198_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00198 : BrLaw.avaliar rem_norma_rev_00198_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00199 | LC 29/2003 | Remissão à norma revogada LC 11/1996
def rem_norma_rev_00199_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00199 : BrLaw.avaliar rem_norma_rev_00199_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00200 | LC 12/1997 | Remissão à norma revogada LC 10/1996
def rem_norma_rev_00200_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00200 : BrLaw.avaliar rem_norma_rev_00200_alvo ⟨1, 10700, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00201 | LC 8/1996 | Artigo duplicado: Art. 23
theorem dup_00201 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300, 2300, 2400]).contains 2300 = true := by decide +kernel

-- MCR-00202 | LC 7/1996 | Artigo duplicado: Art. 18
theorem dup_00202 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 700, 800, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1800, 1900, 2000, 2200, 2300, 2400, 2500, 2600, 2800, 2900, 3000, 3100, 3200, 3300, 3400, 3500, 3600, 3700, 3800]).contains 1800 = true := by decide +kernel

-- MCR-00203 | LC 11/1996 | Artigo duplicado: Art. 104, Art. 106
theorem dup_00203 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 701, 800, 901, 1000, 1200, 1300, 1400, 1501, 1600, 1700, 1900, 2001, 2100, 2300, 2400, 2501, 2600, 2700, 2800, 2900, 3000, 3100, 3200, 3300, 3400, 3500, 3601, 3700, 3801, 3901, 4000, 4100, 4215, 4301, 4401, 4500, 4600, 4700, 4800, 4900, 5015, 5100, 5200, 5315, 5400, 5500, 5601, 5700, 5801, 5900, 6000, 6100, 6200, 6300, 6400, 6500, 6600, 6700, 6800, 6900, 7000, 7100, 7200, 7315, 7400, 7500, 7600, 7700, 7800, 7900, 8000, 8100, 8200, 8300, 8400, 8500, 8600, 8700, 8800, 8900, 9000, 9100, 9300, 9400, 9500, 9600, 9700, 9800, 9900, 10000, 10400, 10200, 10300, 10400, 10600, 10600, 10700, 10900, 11000, 11100, 11200, 11300, 11400, 11501, 11600, 11700, 11800, 11900, 12000, 12100, 12200, 12315, 12400, 12500, 12600, 12700, 12800, 12900, 13000, 13100, 13200, 13300, 13501, 13615, 13700, 13800, 13900, 14001]).contains 10400 = true := by decide +kernel

-- MCR-00204 | LC 4/1996 | Art. 105 não encontrado em LC 2/1993
def rem_art_inex_00204_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node .leaf { num := 4300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 4400, revogado := false, paragrafosEnumerados := true, paragrafos := (.node .leaf 1 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node .leaf { num := 8900, revogado := false, paragrafosEnumerados := true, paragrafos := (.node .leaf 1 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00204 : BrLaw.avaliar rem_art_inex_00204_alvo ⟨1, 10500, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00205 | LC 5/1996 | Artigo duplicado: Art. 4
theorem dup_00205 : (BrLaw.duplicados [100, 200, 300, 400, 400, 500, 600, 700, 800, 900, 1000, 1100, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300]).contains 400 = true := by decide +kernel

-- MCR-00206 | LC 1/1993 | Palavra repetida: "nana nana"
theorem rep_00206 : BrLaw.Texto.palavrasRepetidas ["nana", "nana"] = [0] := by decide +kernel

-- MCR-00207 | ELO 25/2022 | Artigo duplicado: Art. 2
theorem dup_00207 : (BrLaw.duplicados [2100, 200, 100, 200]).contains 200 = true := by decide +kernel

end BrLaw.Achados.Mcr003
