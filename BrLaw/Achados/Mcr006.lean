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

-- MCR-00401 | LO 2445/1991 | Artigo duplicado: Art. 49
theorem dup_00401 : (BrLaw.duplicados [4900, 4900]).contains 4900 = true := by decide +kernel

-- MCR-00402 | LO 2424/1991 | Artigo duplicado: Art. 40
theorem dup_00402 : (BrLaw.duplicados [4000, 2900, 4000]).contains 4000 = true := by decide +kernel

-- MCR-00403 | LO 2415/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00403_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00403 : BrLaw.avaliar rem_norma_rev_00403_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00404 | LO 2314/1990 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00404_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00404 : BrLaw.avaliar rem_norma_rev_00404_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00405 | LO 2217/1989 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00405_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00405 : BrLaw.avaliar rem_norma_rev_00405_alvo ⟨1, 6200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00406 | LO 2211/1990 | Artigo duplicado: Art. 2
theorem dup_00406 : (BrLaw.duplicados [200, 100, 200, 300, 400]).contains 200 = true := by decide +kernel

-- MCR-00407 | LO 2206/1990 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00407_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00407 : BrLaw.avaliar rem_norma_rev_00407_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00408 | LO 2204/1990 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00408_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00408 : BrLaw.avaliar rem_norma_rev_00408_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00409 | LO 2189/1990 | Palavra repetida: "cera cera"
theorem rep_00409 : BrLaw.Texto.palavrasRepetidas ["cera", "cera"] = [0] := by decide +kernel

-- MCR-00410 | LO 2163/1989 | Palavra repetida: "do do"
theorem rep_00410 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00411 | LO 2159/1989 | Palavra repetida: "de de"
theorem rep_00411 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00412 | LO 2157/1989 | Data inexistente: 31/11/1989
theorem data_imp_00412 : BrLaw.Texto.dataValida 31 11 1989 = false := by decide +kernel

-- MCR-00413 | LO 2152/1989 | Artigo duplicado: Art. 3
theorem dup_00413 : (BrLaw.duplicados [100, 200, 300, 300]).contains 300 = true := by decide +kernel

-- MCR-00414 | LO 2166/1989 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00414_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00414 : BrLaw.avaliar rem_norma_rev_00414_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00415 | LO 2091/1989 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00415_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00415 : BrLaw.avaliar rem_norma_rev_00415_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00416 | LO 2058/1989 | Artigo duplicado: Art. 1, Art. 3, Art. 2
theorem dup_00416 : (BrLaw.duplicados [100, 300, 100, 200, 300, 100, 200, 400]).contains 100 = true := by decide +kernel

-- MCR-00417 | LO 2057/1989 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00417_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00417 : BrLaw.avaliar rem_norma_rev_00417_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00418 | LO 2002/1989 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00418_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00418 : BrLaw.avaliar rem_norma_rev_00418_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00419 | LO 1955/1989 | Artigo duplicado: Art. 39
theorem dup_00419 : (BrLaw.duplicados [2900, 3900, 3900]).contains 3900 = true := by decide +kernel

-- MCR-00420 | LO 1901/1989 | Artigo duplicado: Art. 39
theorem dup_00420 : (BrLaw.duplicados [3900, 3900]).contains 3900 = true := by decide +kernel

-- MCR-00421 | LO 1799/1988 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00421_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00421 : BrLaw.avaliar rem_norma_rev_00421_alvo ⟨1, 1500, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00422 | LO 1723/1987 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00422_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00422 : BrLaw.avaliar rem_norma_rev_00422_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00423 | LO 1682/1987 | Palavra repetida: "do do"
theorem rep_00423 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00424 | LO 1661/1986 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00424_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00424 : BrLaw.avaliar rem_norma_rev_00424_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00425 | LO 1651/1986 | Remissão à norma revogada LO 1657/1986
def rem_norma_rev_00425_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00425 : BrLaw.avaliar rem_norma_rev_00425_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00426 | LO 1651/1986 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00426_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00426 : BrLaw.avaliar rem_norma_rev_00426_alvo ⟨1, 1500, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00427 | LO 1651/1986 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00427_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00427 : BrLaw.avaliar rem_norma_rev_00427_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00428 | LO 1638/1986 | Palavra repetida: "roca roca"
theorem rep_00428 : BrLaw.Texto.palavrasRepetidas ["roca", "roca"] = [0] := by decide +kernel

-- MCR-00429 | LO 1622/1986 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00429_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00429 : BrLaw.avaliar rem_norma_rev_00429_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00430 | LO 1562/1985 | Remissão à norma revogada LO 1510/1985
def rem_norma_rev_00430_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00430 : BrLaw.avaliar rem_norma_rev_00430_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00431 | LO 1435/1982 | Palavra repetida: "do do"
theorem rep_00431 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00432 | LO 1397/1981 | Remissão à norma revogada LO 1358/1980
def rem_norma_rev_00432_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00432 : BrLaw.avaliar rem_norma_rev_00432_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00433 | LO 1369/1980 | Remissão à norma revogada LO 1084/1974
def rem_norma_rev_00433_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00433 : BrLaw.avaliar rem_norma_rev_00433_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00434 | LO 1336/1979 | Remissão à norma revogada LO 1121/1974
def rem_norma_rev_00434_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00434 : BrLaw.avaliar rem_norma_rev_00434_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00435 | LO 1231/1976 | Palavra repetida: "do do"
theorem rep_00435 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00436 | LO 1231/1976 | Palavra repetida: "no no"
theorem rep_00436 : BrLaw.Texto.palavrasRepetidas ["no", "no"] = [0] := by decide +kernel

-- MCR-00437 | LO 1205/1976 | Palavra repetida: "amem amem"
theorem rep_00437 : BrLaw.Texto.palavrasRepetidas ["amem", "amem"] = [0] := by decide +kernel

-- MCR-00438 | LO 1163/1975 | Palavra repetida: "do do"
theorem rep_00438 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00439 | LO 1157/1975 | Palavra repetida: "do do"
theorem rep_00439 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00440 | LO 1156/1975 | Palavra repetida: "do do"
theorem rep_00440 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00441 | LO 1126/1975 | Remissão à norma revogada LO 1121/1974
def rem_norma_rev_00441_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00441 : BrLaw.avaliar rem_norma_rev_00441_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00442 | LO 1122/1974 | Palavra repetida: "do do"
theorem rep_00442 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00443 | LO 1120/1974 | Palavra repetida: "do do"
theorem rep_00443 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00444 | LO 1102/1974 | Palavra repetida: "do do"
theorem rep_00444 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00445 | LO 1102/1974 | Palavra repetida: "no no"
theorem rep_00445 : BrLaw.Texto.palavrasRepetidas ["no", "no"] = [0] := by decide +kernel

-- MCR-00446 | LO 1089/1974 | Palavra repetida: "na na"
theorem rep_00446 : BrLaw.Texto.palavrasRepetidas ["na", "na"] = [0] := by decide +kernel

-- MCR-00447 | LO 1006/1973 | Palavra repetida: "de de"
theorem rep_00447 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00448 | LO 923/1972 | Palavra repetida: "do do"
theorem rep_00448 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00449 | LO 781/1971 | Palavra repetida: "rena rena"
theorem rep_00449 : BrLaw.Texto.palavrasRepetidas ["rena", "rena"] = [0] := by decide +kernel

-- MCR-00450 | LO 739/1971 | Palavra repetida: "de de"
theorem rep_00450 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00451 | LO 727/1971 | Palavra repetida: "com com"
theorem rep_00451 : BrLaw.Texto.palavrasRepetidas ["com", "com"] = [0] := by decide +kernel

-- MCR-00452 | LO 691/1970 | Palavra repetida: "do do"
theorem rep_00452 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00453 | LO 594/1969 | Palavra repetida: "das das"
theorem rep_00453 : BrLaw.Texto.palavrasRepetidas ["das", "das"] = [0] := by decide +kernel

-- MCR-00454 | LO 527/1969 | Artigo duplicado: Art. 69
theorem dup_00454 : (BrLaw.duplicados [300, 600, 800, 900, 1000, 1300, 1500, 1800, 2300, 2500, 2700, 2800, 3400, 3600, 4000, 4200, 4400, 4700, 4900, 5100, 5200, 5300, 5600, 5700, 5900, 6000, 6400, 6900, 6900, 7000, 7600, 7900, 8000, 8100, 8300, 8500, 8900, 9000, 9700, 9900, 10100, 10300, 10400, 10500, 10600, 10700, 10900, 11400, 11500, 11600, 11700, 11900, 12200, 12300, 12500, 12700, 12800, 12900, 13400, 14300]).contains 6900 = true := by decide +kernel

-- MCR-00455 | LO 525/1969 | Palavra repetida: "de de"
theorem rep_00455 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00456 | LO 435/1968 | Palavra repetida: "no no"
theorem rep_00456 : BrLaw.Texto.palavrasRepetidas ["no", "no"] = [0] := by decide +kernel

-- MCR-00457 | LO 410/1968 | Palavra repetida: "do do"
theorem rep_00457 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00458 | LO 395/1967 | Palavra repetida: "no no"
theorem rep_00458 : BrLaw.Texto.palavrasRepetidas ["no", "no"] = [0] := by decide +kernel

-- MCR-00459 | LO 292/1967 | Palavra repetida: "do do"
theorem rep_00459 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00460 | LC 139/2021 | Artigo duplicado: Art. 148
theorem dup_00460 : (BrLaw.duplicados [100, 200, 300, 500, 600, 700, 800, 1000, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2600, 2700, 2800, 2900, 3000, 3100, 3200, 3300, 3500, 3600, 3800, 3900, 4000, 4100, 4200, 4300, 4400, 4500, 4600, 4700, 4800, 4900, 5000, 5100, 5200, 5300, 5400, 5500, 5600, 5700, 5800, 5900, 6000, 6100, 6200, 6300, 6400, 6500, 6600, 6700, 6800, 6900, 7000, 7100, 7300, 7400, 7500, 7600, 7700, 7900, 8000, 8100, 8200, 8300, 8400, 8500, 8600, 8700, 8800, 8900, 9000, 9100, 9200, 9300, 9400, 9600, 9700, 9800, 10000, 10100, 10200, 10300, 10400, 10500, 10600, 10700, 10800, 10900, 11100, 11200, 11300, 11400, 11500, 11600, 11700, 11800, 11900, 12100, 12200, 12300, 12400, 12500, 12600, 12700, 12800, 12900, 13000, 13100, 13200, 13300, 13400, 13600, 13700, 13800, 13900, 14100, 14800, 14400, 14500, 14600, 14700, 14800, 14900, 15000, 15100, 15200, 15300, 15400, 15500, 15600, 15700, 15900, 16000, 16100, 16200]).contains 14800 = true := by decide +kernel

-- MCR-00461 | LC 129/2021 | Cláusula genérica de revogação vedada após LC 107/2001 (20210629)
theorem rev_gen_00461 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20210629 = true := by decide +kernel

-- MCR-00462 | LC 124/2020 | Cláusula genérica de revogação vedada após LC 107/2001 (20201208)
theorem rev_gen_00462 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20201208 = true := by decide +kernel

-- MCR-00463 | LC 118/2019 | Cláusula genérica de revogação vedada após LC 107/2001 (20181219)
theorem rev_gen_00463 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20181219 = true := by decide +kernel

-- MCR-00464 | LC 117/2018 | Remissão à norma revogada LC 59/2008
def rem_norma_rev_00464_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00464 : BrLaw.avaliar rem_norma_rev_00464_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00465 | LC 113/2017 | Art. 1 declara Parágrafo único e parágrafo numerado (LC 95/1998, art. 10, II)
theorem par_conf_00465 : BrLaw.Regras.conflitoParagrafoUnico [1, 100, 200] = true := by decide +kernel

-- MCR-00466 | LC 111/2017 | Remissão à norma revogada LC 59/2008
def rem_norma_rev_00466_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00466 : BrLaw.avaliar rem_norma_rev_00466_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00467 | LC 108/2017 | Cláusula genérica de revogação vedada após LC 107/2001 (20170927)
theorem rev_gen_00467 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20170927 = true := by decide +kernel

-- MCR-00468 | LC 107/2017 | Cláusula genérica de revogação vedada após LC 107/2001 (20170913)
theorem rev_gen_00468 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20170913 = true := by decide +kernel

-- MCR-00469 | LC 102/2016 | Cláusula genérica de revogação vedada após LC 107/2001 (20160104)
theorem rev_gen_00469 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20160104 = true := by decide +kernel

-- MCR-00470 | LC 102/2016 | Remissão à norma revogada LO 4663/2014
def rem_norma_rev_00470_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00470 : BrLaw.avaliar rem_norma_rev_00470_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00471 | LC 101/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20151223)
theorem rev_gen_00471 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20151223 = true := by decide +kernel

-- MCR-00472 | LC 93/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20141218)
theorem rev_gen_00472 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20141218 = true := by decide +kernel

-- MCR-00473 | LC 90/2013 | Remissão à norma revogada LC 57/2008
def rem_norma_rev_00473_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00473 : BrLaw.avaliar rem_norma_rev_00473_alvo ⟨1, 1100, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00474 | LC 89/2013 | Remissão à norma revogada LC 57/2008
def rem_norma_rev_00474_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00474 : BrLaw.avaliar rem_norma_rev_00474_alvo ⟨1, 1100, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00475 | LC 87/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130627)
theorem rev_gen_00475 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130627 = true := by decide +kernel

-- MCR-00476 | LC 50/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20071008)
theorem rev_gen_00476 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20071008 = true := by decide +kernel

-- MCR-00477 | LC 49/2007 | Remissão à norma revogada LC 10/1996
def rem_norma_rev_00477_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00477 : BrLaw.avaliar rem_norma_rev_00477_alvo ⟨1, 3700, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00478 | LC 45/2006 | Remissão à norma revogada LC 11/1996
def rem_norma_rev_00478_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00478 : BrLaw.avaliar rem_norma_rev_00478_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00479 | LC 45/2006 | Remissão à norma revogada LC 11/1996
def rem_norma_rev_00479_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00479 : BrLaw.avaliar rem_norma_rev_00479_alvo ⟨1, 18200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00480 | LC 42/2005 | Cláusula genérica de revogação vedada após LC 107/2001 (20051208)
theorem rev_gen_00480 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20051208 = true := by decide +kernel

end BrLaw.Achados.Mcr006
