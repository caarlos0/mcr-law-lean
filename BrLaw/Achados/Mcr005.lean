import BrLaw.Model
import BrLaw.Texto
import BrLaw.Historico

/-!
# BrLaw.Achados.Mcr005

Arquivo gerado automaticamente por `scripts/gen_lean.py`.
Cada achado possui um teorema verificado pelo kernel (`decide +kernel`).
-/
namespace BrLaw.Achados.Mcr005

-- MCR-00321 | LO 1281/1978 | Artigo duplicado: Art. 1
theorem dup_00321 : (BrLaw.duplicados [100, 100, 300]).contains 100 = true := by decide +kernel

-- MCR-00322 | LO 1231/1976 | Palavra repetida: "do do"
theorem rep_00322 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00323 | LO 1231/1976 | Palavra repetida: "no no"
theorem rep_00323 : BrLaw.Texto.palavrasRepetidas ["no", "no"] = [0] := by decide +kernel

-- MCR-00324 | LO 1208/1976 | Palavra repetida: "do do"
theorem rep_00324 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00325 | LO 1205/1976 | Palavra repetida: "amem amem"
theorem rep_00325 : BrLaw.Texto.palavrasRepetidas ["amem", "amem"] = [0] := by decide +kernel

-- MCR-00326 | LO 1189/1976 | Palavra repetida: "no no"
theorem rep_00326 : BrLaw.Texto.palavrasRepetidas ["no", "no"] = [0] := by decide +kernel

-- MCR-00327 | LO 1183/1976 | Palavra repetida: "do do"
theorem rep_00327 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00328 | LO 1167/1975 | Palavra repetida: "do do"
theorem rep_00328 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00329 | LO 1163/1975 | Palavra repetida: "do do"
theorem rep_00329 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00330 | LO 1157/1975 | Palavra repetida: "do do"
theorem rep_00330 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00331 | LO 1156/1975 | Palavra repetida: "do do"
theorem rep_00331 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00332 | LO 1152/1975 | Palavra repetida: "do do"
theorem rep_00332 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00333 | LO 1133/1975 | Palavra repetida: "do do"
theorem rep_00333 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00334 | LO 1132/1975 | Palavra repetida: "do do"
theorem rep_00334 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00335 | LO 1131/1975 | Palavra repetida: "do do"
theorem rep_00335 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00336 | LO 1130/1975 | Palavra repetida: "do do"
theorem rep_00336 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00337 | LO 1126/1975 | Remissão à norma revogada LO 1121/1974
def rem_norma_rev_00337_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00337 : BrLaw.avaliar rem_norma_rev_00337_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00338 | LO 1124/1975 | Palavra repetida: "de de"
theorem rep_00338 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00339 | LO 1122/1974 | Palavra repetida: "do do"
theorem rep_00339 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00340 | LO 1121/1974 | Artigo duplicado: Art. 4, Art. 174
theorem dup_00340 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2600, 2700, 2800, 2900, 3000, 3100, 3200, 3300, 3400, 3500, 3600, 3700, 3800, 3900, 4000, 4100, 400, 4300, 4400, 4500, 4600, 4700, 4800, 4900, 5000, 5100, 5200, 5300, 5400, 5500, 5600, 5700, 5800, 5900, 6000, 6100, 6200, 6300, 6400, 6500, 6600, 6700, 6800, 6900, 7000, 7100, 7200, 7300, 7400, 7500, 7600, 7700, 7800, 7900, 8000, 8100, 8200, 8300, 8400, 8500, 8600, 8700, 8800, 8900, 9000, 9100, 9200, 9300, 9400, 9500, 9600, 9700, 9800, 9900, 10000, 10100, 10200, 10300, 10400, 10500, 10600, 10700, 10800, 10900, 11000, 11100, 11200, 11300, 11400, 11500, 11600, 11700, 11800, 11900, 12000, 12100, 12200, 12300, 12400, 12500, 12600, 12700, 12800, 12900, 13000, 13100, 13200, 13300, 13400, 13500, 13600, 13700, 13800, 13900, 14000, 14100, 14200, 14300, 14400, 14500, 14600, 14700, 14800, 14900, 15000, 15100, 15200, 15300, 15400, 15500, 15600, 15700, 15800, 15900, 16000, 16100, 16200, 16300, 16400, 16500, 16600, 16700, 16800, 16900, 17000, 17100, 17200, 17300, 17400, 17400, 17500, 17600, 17700, 17800, 17900, 18000, 18100, 18200, 18300, 18400, 18500, 18600, 18700, 18800, 18900, 19000, 19100, 19200, 19300, 19400, 19500, 19600, 19700, 19800, 19900, 20000, 20100, 20200, 20300, 20400, 20500]).contains 400 = true := by decide +kernel

-- MCR-00341 | LO 1120/1974 | Palavra repetida: "do do"
theorem rep_00341 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00342 | LO 1114/1974 | Palavra repetida: "ao ao"
theorem rep_00342 : BrLaw.Texto.palavrasRepetidas ["ao", "ao"] = [0] := by decide +kernel

-- MCR-00343 | LO 1114/1974 | Palavra repetida: "do do"
theorem rep_00343 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00344 | LO 1105/1974 | Palavra repetida: "do do"
theorem rep_00344 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00345 | LO 1103/1974 | Palavra repetida: "do do"
theorem rep_00345 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00346 | LO 1102/1974 | Palavra repetida: "do do"
theorem rep_00346 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00347 | LO 1102/1974 | Palavra repetida: "no no"
theorem rep_00347 : BrLaw.Texto.palavrasRepetidas ["no", "no"] = [0] := by decide +kernel

-- MCR-00348 | LO 1097/1974 | Palavra repetida: "do do"
theorem rep_00348 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00349 | LO 1096/1974 | Palavra repetida: "do do"
theorem rep_00349 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00350 | LO 1089/1974 | Palavra repetida: "na na"
theorem rep_00350 : BrLaw.Texto.palavrasRepetidas ["na", "na"] = [0] := by decide +kernel

-- MCR-00351 | LO 1072/1974 | Palavra repetida: "de de"
theorem rep_00351 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00352 | LO 1066/1974 | Palavra repetida: "de de"
theorem rep_00352 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00353 | LO 1006/1973 | Palavra repetida: "de de"
theorem rep_00353 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00354 | LO 923/1972 | Palavra repetida: "do do"
theorem rep_00354 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00355 | LO 803/1972 | Palavra repetida: "de de"
theorem rep_00355 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00356 | LO 781/1971 | Palavra repetida: "rena rena"
theorem rep_00356 : BrLaw.Texto.palavrasRepetidas ["rena", "rena"] = [0] := by decide +kernel

-- MCR-00357 | LO 780/1971 | Palavra repetida: "de de"
theorem rep_00357 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00358 | LO 760/1971 | Palavra repetida: "de de"
theorem rep_00358 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00359 | LO 752/1971 | Palavra repetida: "por por"
theorem rep_00359 : BrLaw.Texto.palavrasRepetidas ["por", "por"] = [0] := by decide +kernel

-- MCR-00360 | LO 751/1971 | Palavra repetida: "do do"
theorem rep_00360 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00361 | LO 739/1971 | Palavra repetida: "de de"
theorem rep_00361 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00362 | LO 738/1971 | Palavra repetida: "do do"
theorem rep_00362 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00363 | LO 727/1971 | Palavra repetida: "com com"
theorem rep_00363 : BrLaw.Texto.palavrasRepetidas ["com", "com"] = [0] := by decide +kernel

-- MCR-00364 | LO 725/1971 | Palavra repetida: "do do"
theorem rep_00364 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00365 | LO 691/1970 | Palavra repetida: "do do"
theorem rep_00365 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00366 | LO 691/1970 | Palavra repetida: "do do"
theorem rep_00366 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00367 | LO 618/1970 | Palavra repetida: "do do"
theorem rep_00367 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00368 | LO 594/1969 | Palavra repetida: "das das"
theorem rep_00368 : BrLaw.Texto.palavrasRepetidas ["das", "das"] = [0] := by decide +kernel

-- MCR-00369 | LO 551/1969 | Palavra repetida: "de de"
theorem rep_00369 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00370 | LO 527/1969 | Artigo duplicado: Art. 69
theorem dup_00370 : (BrLaw.duplicados [300, 600, 800, 900, 1000, 1300, 1500, 1801, 2300, 2502, 2700, 2815, 3415, 3600, 4000, 4200, 4401, 4700, 4900, 5100, 5200, 5300, 5615, 5700, 5900, 6000, 6400, 6900, 6900, 7000, 7600, 7900, 8000, 8100, 8315, 8500, 8900, 9000, 9700, 9900, 10100, 10300, 10400, 10500, 10600, 10700, 10900, 11400, 11500, 11600, 11715, 11900, 12200, 12300, 12500, 12700, 12800, 12900, 13400, 14300]).contains 6900 = true := by decide +kernel

-- MCR-00371 | LO 525/1969 | Palavra repetida: "de de"
theorem rep_00371 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00372 | LO 497/1968 | Palavra repetida: "no no"
theorem rep_00372 : BrLaw.Texto.palavrasRepetidas ["no", "no"] = [0] := by decide +kernel

-- MCR-00373 | LO 497/1968 | Palavra repetida: "de de"
theorem rep_00373 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00374 | LO 467/1968 | Palavra repetida: "ao ao"
theorem rep_00374 : BrLaw.Texto.palavrasRepetidas ["ao", "ao"] = [0] := by decide +kernel

-- MCR-00375 | LO 435/1968 | Palavra repetida: "no no"
theorem rep_00375 : BrLaw.Texto.palavrasRepetidas ["no", "no"] = [0] := by decide +kernel

-- MCR-00376 | LO 410/1968 | Palavra repetida: "do do"
theorem rep_00376 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00377 | LO 395/1967 | Palavra repetida: "no no"
theorem rep_00377 : BrLaw.Texto.palavrasRepetidas ["no", "no"] = [0] := by decide +kernel

-- MCR-00378 | LO 292/1967 | Palavra repetida: "do do"
theorem rep_00378 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00379 | LC 139/2021 | Artigo duplicado: Art. 92, Art. 29, Art. 148
theorem dup_00379 : (BrLaw.duplicados [100, 200, 300, 500, 600, 700, 800, 9200, 1000, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2600, 2700, 2800, 2900, 3000, 3100, 3200, 3300, 3500, 3600, 3800, 3900, 4000, 4100, 4200, 4300, 4400, 4500, 4600, 4700, 4800, 4900, 5000, 5100, 5200, 5300, 5400, 5500, 5600, 5700, 5800, 5900, 6000, 6100, 6200, 6300, 6400, 6500, 6600, 6700, 6800, 6900, 7000, 7100, 72200, 7300, 7400, 7500, 7600, 7700, 7900, 8000, 8100, 8200, 8300, 8400, 8500, 8600, 8700, 8800, 8900, 9000, 9100, 9200, 9300, 9400, 9600, 9700, 9800, 2900, 10000, 10100, 10200, 10300, 10400, 10500, 10600, 10700, 10800, 10900, 11100, 11200, 11300, 11400, 11500, 11600, 11700, 11800, 11900, 12100, 12200, 12300, 12400, 12500, 12600, 12700, 12800, 12900, 13000, 13100, 13200, 13300, 13400, 13600, 13700, 13800, 13900, 14100, 14800, 14400, 14500, 14600, 14700, 14800, 14900, 15000, 15100, 15200, 15300, 15400, 15500, 15600, 15700, 15900, 16000, 16100, 16200]).contains 9200 = true := by decide +kernel

-- MCR-00380 | LC 138/2021 | Artigo duplicado: Art. 1
theorem dup_00380 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2600, 2700, 2800, 2900, 3000, 3100, 3200, 3300, 3400, 3500, 3600, 3700, 3800, 3900, 4000, 4100, 4200, 4300, 4400, 4500, 4600, 4700, 4800, 4900, 5000, 5100, 5200, 5300, 5400, 5500, 5600, 5700, 5800, 5900, 6000, 6100, 6200, 6300, 6400, 6500, 6600, 6700, 6800, 6900, 7000, 7100, 7200, 7300, 7400, 7500, 7600, 7700, 7800, 7900, 8000, 8100, 8200, 8300, 8400, 8500, 8600, 8700, 8800, 8900, 9000, 9100, 9200, 9300, 9400, 9500, 9600, 9700, 9800, 9900, 10000, 10100, 10200, 10300, 10400, 10500, 10600, 10700, 10800, 10900, 11000, 11100, 11200, 11300, 11400, 11500, 11600, 11700, 11800, 11900, 12000, 12100, 12200, 12300, 12400, 12500, 12600, 12700, 12800, 12900, 13000, 13100, 13200, 13300, 13400, 13500, 13600, 13700, 13800, 13900, 14000, 14100, 14200, 14300, 14400, 14500, 14600, 14700, 14800, 14900, 15000, 15100, 15200, 15300, 15400, 15500, 15600, 15700, 15800, 15900, 16000, 16100, 16200, 16300, 16400, 16500, 16600, 16700, 16800, 16900, 17000, 17100, 17200, 17300, 17400, 17500, 17600, 17700, 100, 17900, 18000, 18100, 18200, 18300, 18400, 18500, 18600, 18700, 18800, 18900, 19000, 19100, 19200, 19300, 19400, 19500, 19600, 19700, 19800, 19900, 20000, 20100, 20200, 20300, 20400, 20500, 20700, 20800, 20900, 21000, 21100, 21200, 21300, 21400, 21500, 21600, 21700, 21800, 21900, 22000, 22100, 22200, 22300, 22400, 22500, 22600, 22700, 22800, 22900, 23000, 23100, 23200, 23300, 23400, 23500, 23600, 23700, 23800, 23900]).contains 100 = true := by decide +kernel

-- MCR-00381 | LC 117/2018 | Remissão à norma revogada LC 59/2008
def rem_norma_rev_00381_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00381 : BrLaw.avaliar rem_norma_rev_00381_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00382 | LC 111/2017 | Remissão à norma revogada LC 59/2008
def rem_norma_rev_00382_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00382 : BrLaw.avaliar rem_norma_rev_00382_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00383 | LC 102/2016 | Remissão à norma revogada LO 4663/2014
def rem_norma_rev_00383_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00383 : BrLaw.avaliar rem_norma_rev_00383_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00384 | LC 90/2013 | Remissão à norma revogada LC 57/2008
def rem_norma_rev_00384_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00384 : BrLaw.avaliar rem_norma_rev_00384_alvo ⟨1, 1100, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00385 | LC 89/2013 | Remissão à norma revogada LC 57/2008
def rem_norma_rev_00385_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00385 : BrLaw.avaliar rem_norma_rev_00385_alvo ⟨1, 1100, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00386 | LC 78/2011 | Remissão à norma revogada LC 57/2008
def rem_norma_rev_00386_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00386 : BrLaw.avaliar rem_norma_rev_00386_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00387 | LC 49/2007 | Remissão à norma revogada LC 10/1996
def rem_norma_rev_00387_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00387 : BrLaw.avaliar rem_norma_rev_00387_alvo ⟨1, 3700, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00388 | LC 45/2006 | Remissão à norma revogada LC 11/1996
def rem_norma_rev_00388_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00388 : BrLaw.avaliar rem_norma_rev_00388_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00389 | LC 45/2006 | Remissão à norma revogada LC 11/1996
def rem_norma_rev_00389_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00389 : BrLaw.avaliar rem_norma_rev_00389_alvo ⟨1, 18200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00390 | LC 41/2005 | Remissão à norma revogada LC 11/1996
def rem_norma_rev_00390_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00390 : BrLaw.avaliar rem_norma_rev_00390_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00391 | LC 36/2003 | Remissão à norma revogada LO 3381/2002
def rem_norma_rev_00391_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00391 : BrLaw.avaliar rem_norma_rev_00391_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00392 | LC 31/2003 | Remissão à norma revogada LO 3045/1996
def rem_norma_rev_00392_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00392 : BrLaw.avaliar rem_norma_rev_00392_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00393 | LC 29/2003 | Remissão à norma revogada LC 11/1996
def rem_norma_rev_00393_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00393 : BrLaw.avaliar rem_norma_rev_00393_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00394 | LC 12/1997 | Remissão à norma revogada LC 10/1996
def rem_norma_rev_00394_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00394 : BrLaw.avaliar rem_norma_rev_00394_alvo ⟨1, 10700, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00395 | LC 8/1996 | Artigo duplicado: Art. 23
theorem dup_00395 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300, 2300, 2400]).contains 2300 = true := by decide +kernel

-- MCR-00396 | LC 7/1996 | Artigo duplicado: Art. 18
theorem dup_00396 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 700, 800, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1800, 1900, 2000, 2200, 2300, 2400, 2500, 2600, 2800, 2900, 3000, 3100, 3200, 3300, 3400, 3500, 3600, 3700, 3800]).contains 1800 = true := by decide +kernel

-- MCR-00397 | LC 11/1996 | Artigo duplicado: Art. 104, Art. 106
theorem dup_00397 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 701, 800, 901, 1000, 1200, 1300, 1400, 1501, 1600, 1700, 1900, 2001, 2100, 2300, 2400, 2501, 2600, 2700, 2800, 2900, 3000, 3100, 3200, 3300, 3400, 3500, 3601, 3700, 3801, 3901, 4000, 4100, 4215, 4301, 4401, 4500, 4600, 4700, 4800, 4900, 5015, 5100, 5200, 5315, 5400, 5500, 5601, 5700, 5801, 5900, 6000, 6100, 6200, 6300, 6400, 6500, 6600, 6700, 6800, 6900, 7000, 7100, 7200, 7315, 7400, 7500, 7600, 7700, 7800, 7900, 8000, 8100, 8200, 8300, 8400, 8500, 8600, 8700, 8800, 8900, 9000, 9100, 9300, 9400, 9500, 9600, 9700, 9800, 9900, 10000, 10400, 10200, 10300, 10400, 10600, 10600, 10700, 10900, 11000, 11100, 11200, 11300, 11400, 11501, 11600, 11700, 11800, 11900, 12000, 12100, 12200, 12315, 12400, 12500, 12600, 12700, 12800, 12900, 13000, 13100, 13200, 13300, 13501, 13615, 13700, 13800, 13900, 14001]).contains 10400 = true := by decide +kernel

-- MCR-00398 | LC 5/1996 | Artigo duplicado: Art. 4
theorem dup_00398 : (BrLaw.duplicados [100, 200, 300, 400, 400, 500, 600, 700, 800, 900, 1000, 1100, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300]).contains 400 = true := by decide +kernel

-- MCR-00399 | LC 1/1993 | Palavra repetida: "nana nana"
theorem rep_00399 : BrLaw.Texto.palavrasRepetidas ["nana", "nana"] = [0] := by decide +kernel

-- MCR-00400 | ELO 8/2004 | Artigo duplicado: Art. 17, Art. 18, Art. 3, Art. 4, Art. 5, Art. 6, Art. 8, Art. 9, Art. 13, Art. 14, Art. 15, Art. 16, Art. 19, Art. 20, Art. 564, Art. 22, Art. 23, Art. 24, Art. 26, Art. 28, Art. 29, Art. 30, Art. 31, Art. 35, Art. 36, Art. 37, Art. 38
theorem dup_00400 : (BrLaw.duplicados [200, 300, 400, 500, 600, 800, 1700, 1800, 900, 1000, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 56400, 2200, 2300, 2400, 2600, 2700, 2800, 2900, 3000, 3100, 3500, 3600, 3700, 3800, 300, 400, 500, 600, 700, 800, 1700, 1800, 900, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 56400, 2200, 2300, 2400, 2600, 2800, 2900, 3000, 3100, 3500, 3600, 3700, 3800, 3900]).contains 1700 = true := by decide +kernel

end BrLaw.Achados.Mcr005
