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

-- MCR-00401 | LO 2562/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00401_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00401 : BrLaw.avaliar rem_norma_rev_00401_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00402 | LO 2559/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00402_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00402 : BrLaw.avaliar rem_norma_rev_00402_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00403 | LO 2523/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00403_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00403 : BrLaw.avaliar rem_norma_rev_00403_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00404 | LO 2507/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00404_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00404 : BrLaw.avaliar rem_norma_rev_00404_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00405 | LO 2506/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00405_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00405 : BrLaw.avaliar rem_norma_rev_00405_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00406 | LO 2497/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00406_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00406 : BrLaw.avaliar rem_norma_rev_00406_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00407 | LO 2495/1991 | Artigo duplicado: Art. 42
theorem dup_00407 : (BrLaw.duplicados [4200, 3900, 4200, 5000, 7900]).contains 4200 = true := by decide +kernel

-- MCR-00408 | LO 2477/1991 | Artigo duplicado: Art. 12, Art. 38
theorem dup_00408 : (BrLaw.duplicados [1200, 3200, 8000, 1400, 1200, 1300, 14400, 1500, 1600, 1700, 1800, 1900, 2100, 2300, 2400, 2500, 2700, 2800, 3000, 3100, 3800, 3800]).contains 1200 = true := by decide +kernel

-- MCR-00409 | LO 2449/1991 | Artigo duplicado: Art. 49
theorem dup_00409 : (BrLaw.duplicados [4900, 3200, 4900]).contains 4900 = true := by decide +kernel

-- MCR-00410 | LO 2445/1991 | Artigo duplicado: Art. 49
theorem dup_00410 : (BrLaw.duplicados [4900, 4900]).contains 4900 = true := by decide +kernel

-- MCR-00411 | LO 2424/1991 | Artigo duplicado: Art. 40
theorem dup_00411 : (BrLaw.duplicados [4000, 2900, 4000]).contains 4000 = true := by decide +kernel

-- MCR-00412 | LO 2415/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00412_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00412 : BrLaw.avaliar rem_norma_rev_00412_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00413 | LO 2391/1990 | Artigo duplicado: Art. 7, Art. 8, Art. 9
theorem dup_00413 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 700, 700, 800, 800, 900, 900, 1000]).contains 700 = true := by decide +kernel

-- MCR-00414 | LO 2314/1990 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00414_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00414 : BrLaw.avaliar rem_norma_rev_00414_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00415 | LO 2217/1989 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00415_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00415 : BrLaw.avaliar rem_norma_rev_00415_alvo ⟨1, 6200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00416 | LO 2211/1990 | Artigo duplicado: Art. 2
theorem dup_00416 : (BrLaw.duplicados [200, 100, 200, 300, 400]).contains 200 = true := by decide +kernel

-- MCR-00417 | LO 2206/1990 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00417_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00417 : BrLaw.avaliar rem_norma_rev_00417_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00418 | LO 2204/1990 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00418_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00418 : BrLaw.avaliar rem_norma_rev_00418_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00419 | LO 2189/1990 | Palavra repetida: "cera cera"
theorem rep_00419 : BrLaw.Texto.palavrasRepetidas ["cera", "cera"] = [0] := by decide +kernel

-- MCR-00420 | LO 2163/1989 | Palavra repetida: "do do"
theorem rep_00420 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00421 | LO 2159/1989 | Palavra repetida: "de de"
theorem rep_00421 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00422 | LO 2157/1989 | Data inexistente: 31/11/1989
theorem data_imp_00422 : BrLaw.Texto.dataValida 31 11 1989 = false := by decide +kernel

-- MCR-00423 | LO 2152/1989 | Artigo duplicado: Art. 3
theorem dup_00423 : (BrLaw.duplicados [100, 200, 300, 300]).contains 300 = true := by decide +kernel

-- MCR-00424 | LO 2166/1989 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00424_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00424 : BrLaw.avaliar rem_norma_rev_00424_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00425 | LO 2091/1989 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00425_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00425 : BrLaw.avaliar rem_norma_rev_00425_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00426 | LO 2058/1989 | Artigo duplicado: Art. 1, Art. 3, Art. 2
theorem dup_00426 : (BrLaw.duplicados [100, 300, 100, 200, 300, 100, 200, 400]).contains 100 = true := by decide +kernel

-- MCR-00427 | LO 2057/1989 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00427_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00427 : BrLaw.avaliar rem_norma_rev_00427_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00428 | LO 2016/1989 | Artigo duplicado: Art. 1
theorem dup_00428 : (BrLaw.duplicados [100, 100, 200]).contains 100 = true := by decide +kernel

-- MCR-00429 | LO 2002/1989 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00429_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00429 : BrLaw.avaliar rem_norma_rev_00429_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00430 | LO 1955/1989 | Artigo duplicado: Art. 39
theorem dup_00430 : (BrLaw.duplicados [2900, 3900, 3900]).contains 3900 = true := by decide +kernel

-- MCR-00431 | LO 1901/1989 | Artigo duplicado: Art. 39
theorem dup_00431 : (BrLaw.duplicados [3900, 3900]).contains 3900 = true := by decide +kernel

-- MCR-00432 | LO 1799/1988 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00432_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00432 : BrLaw.avaliar rem_norma_rev_00432_alvo ⟨1, 1500, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00433 | LO 1723/1987 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00433_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00433 : BrLaw.avaliar rem_norma_rev_00433_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00434 | LO 1713/1987 | Palavra repetida: "de de"
theorem rep_00434 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00435 | LO 1682/1987 | Palavra repetida: "do do"
theorem rep_00435 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00436 | LO 1661/1986 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00436_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00436 : BrLaw.avaliar rem_norma_rev_00436_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00437 | LO 1651/1986 | Remissão à norma revogada LO 1657/1986
def rem_norma_rev_00437_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00437 : BrLaw.avaliar rem_norma_rev_00437_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00438 | LO 1651/1986 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00438_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00438 : BrLaw.avaliar rem_norma_rev_00438_alvo ⟨1, 1500, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00439 | LO 1651/1986 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00439_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00439 : BrLaw.avaliar rem_norma_rev_00439_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00440 | LO 1638/1986 | Palavra repetida: "roca roca"
theorem rep_00440 : BrLaw.Texto.palavrasRepetidas ["roca", "roca"] = [0] := by decide +kernel

-- MCR-00441 | LO 1622/1986 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00441_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00441 : BrLaw.avaliar rem_norma_rev_00441_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00442 | LO 1562/1985 | Remissão à norma revogada LO 1510/1985
def rem_norma_rev_00442_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00442 : BrLaw.avaliar rem_norma_rev_00442_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00443 | LO 1498/1984 | Palavra repetida: "de de"
theorem rep_00443 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00444 | LO 1435/1982 | Palavra repetida: "do do"
theorem rep_00444 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00445 | LO 1397/1981 | Remissão à norma revogada LO 1358/1980
def rem_norma_rev_00445_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00445 : BrLaw.avaliar rem_norma_rev_00445_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00446 | LO 1369/1980 | Palavra repetida: "de de"
theorem rep_00446 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00447 | LO 1369/1980 | Remissão à norma revogada LO 1084/1974
def rem_norma_rev_00447_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00447 : BrLaw.avaliar rem_norma_rev_00447_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00448 | LO 1336/1979 | Remissão à norma revogada LO 1121/1974
def rem_norma_rev_00448_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00448 : BrLaw.avaliar rem_norma_rev_00448_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00449 | LO 1281/1978 | Artigo duplicado: Art. 1
theorem dup_00449 : (BrLaw.duplicados [100, 100, 300]).contains 100 = true := by decide +kernel

-- MCR-00450 | LO 1231/1976 | Palavra repetida: "do do"
theorem rep_00450 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00451 | LO 1231/1976 | Palavra repetida: "no no"
theorem rep_00451 : BrLaw.Texto.palavrasRepetidas ["no", "no"] = [0] := by decide +kernel

-- MCR-00452 | LO 1205/1976 | Palavra repetida: "amem amem"
theorem rep_00452 : BrLaw.Texto.palavrasRepetidas ["amem", "amem"] = [0] := by decide +kernel

-- MCR-00453 | LO 1163/1975 | Palavra repetida: "do do"
theorem rep_00453 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00454 | LO 1157/1975 | Palavra repetida: "do do"
theorem rep_00454 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00455 | LO 1156/1975 | Palavra repetida: "do do"
theorem rep_00455 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00456 | LO 1152/1975 | Palavra repetida: "do do"
theorem rep_00456 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00457 | LO 1132/1975 | Palavra repetida: "do do"
theorem rep_00457 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00458 | LO 1131/1975 | Palavra repetida: "do do"
theorem rep_00458 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00459 | LO 1126/1975 | Remissão à norma revogada LO 1121/1974
def rem_norma_rev_00459_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00459 : BrLaw.avaliar rem_norma_rev_00459_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00460 | LO 1124/1975 | Palavra repetida: "de de"
theorem rep_00460 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00461 | LO 1122/1974 | Palavra repetida: "do do"
theorem rep_00461 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00462 | LO 1120/1974 | Palavra repetida: "do do"
theorem rep_00462 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00463 | LO 1102/1974 | Palavra repetida: "do do"
theorem rep_00463 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00464 | LO 1102/1974 | Palavra repetida: "no no"
theorem rep_00464 : BrLaw.Texto.palavrasRepetidas ["no", "no"] = [0] := by decide +kernel

-- MCR-00465 | LO 1097/1974 | Palavra repetida: "do do"
theorem rep_00465 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00466 | LO 1096/1974 | Palavra repetida: "do do"
theorem rep_00466 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00467 | LO 1089/1974 | Palavra repetida: "na na"
theorem rep_00467 : BrLaw.Texto.palavrasRepetidas ["na", "na"] = [0] := by decide +kernel

-- MCR-00468 | LO 1066/1974 | Palavra repetida: "de de"
theorem rep_00468 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00469 | LO 1006/1973 | Palavra repetida: "de de"
theorem rep_00469 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00470 | LO 923/1972 | Palavra repetida: "do do"
theorem rep_00470 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00471 | LO 803/1972 | Palavra repetida: "de de"
theorem rep_00471 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00472 | LO 781/1971 | Palavra repetida: "rena rena"
theorem rep_00472 : BrLaw.Texto.palavrasRepetidas ["rena", "rena"] = [0] := by decide +kernel

-- MCR-00473 | LO 739/1971 | Palavra repetida: "de de"
theorem rep_00473 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00474 | LO 727/1971 | Palavra repetida: "com com"
theorem rep_00474 : BrLaw.Texto.palavrasRepetidas ["com", "com"] = [0] := by decide +kernel

-- MCR-00475 | LO 691/1970 | Palavra repetida: "do do"
theorem rep_00475 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00476 | LO 618/1970 | Palavra repetida: "do do"
theorem rep_00476 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00477 | LO 594/1969 | Palavra repetida: "das das"
theorem rep_00477 : BrLaw.Texto.palavrasRepetidas ["das", "das"] = [0] := by decide +kernel

-- MCR-00478 | LO 527/1969 | Artigo duplicado: Art. 69
theorem dup_00478 : (BrLaw.duplicados [300, 600, 800, 900, 1000, 1300, 1500, 1800, 2300, 2500, 2700, 2800, 3400, 3600, 4000, 4200, 4400, 4700, 4900, 5100, 5200, 5300, 5600, 5700, 5900, 6000, 6400, 6900, 6900, 7000, 7600, 7900, 8000, 8100, 8300, 8500, 8900, 9000, 9700, 9900, 10100, 10300, 10400, 10500, 10600, 10700, 10900, 11400, 11500, 11600, 11700, 11900, 12200, 12300, 12500, 12700, 12800, 12900, 13400, 14300]).contains 6900 = true := by decide +kernel

-- MCR-00479 | LO 525/1969 | Palavra repetida: "de de"
theorem rep_00479 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00480 | LO 435/1968 | Palavra repetida: "no no"
theorem rep_00480 : BrLaw.Texto.palavrasRepetidas ["no", "no"] = [0] := by decide +kernel

end BrLaw.Achados.Mcr006
