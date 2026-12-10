import BrLaw.Model
import BrLaw.Texto
import BrLaw.Historico
import BrLaw.Regras

/-!
# BrLaw.Achados.Mcr008

Arquivo gerado automaticamente por `scripts/gen_lean.py`.
Cada achado possui um teorema verificado pelo kernel (`decide +kernel`).
-/
namespace BrLaw.Achados.Mcr008

-- MCR-00561 | LO 1435/1982 | Palavra repetida: "do do"
theorem rep_00561 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00562 | LO 1397/1981 | Remissão à norma revogada LO 1358/1980
def rem_norma_rev_00562_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00562 : BrLaw.avaliar rem_norma_rev_00562_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00563 | LO 1369/1980 | Palavra repetida: "de de"
theorem rep_00563 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00564 | LO 1369/1980 | Remissão à norma revogada LO 1084/1974
def rem_norma_rev_00564_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00564 : BrLaw.avaliar rem_norma_rev_00564_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00565 | LO 1336/1979 | Remissão à norma revogada LO 1121/1974
def rem_norma_rev_00565_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00565 : BrLaw.avaliar rem_norma_rev_00565_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00566 | LO 1281/1978 | Artigo duplicado: Art. 1
theorem dup_00566 : (BrLaw.duplicados [100, 100, 300]).contains 100 = true := by decide +kernel

-- MCR-00567 | LO 1231/1976 | Palavra repetida: "do do"
theorem rep_00567 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00568 | LO 1231/1976 | Palavra repetida: "no no"
theorem rep_00568 : BrLaw.Texto.palavrasRepetidas ["no", "no"] = [0] := by decide +kernel

-- MCR-00569 | LO 1208/1976 | Palavra repetida: "do do"
theorem rep_00569 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00570 | LO 1205/1976 | Palavra repetida: "amem amem"
theorem rep_00570 : BrLaw.Texto.palavrasRepetidas ["amem", "amem"] = [0] := by decide +kernel

-- MCR-00571 | LO 1189/1976 | Palavra repetida: "no no"
theorem rep_00571 : BrLaw.Texto.palavrasRepetidas ["no", "no"] = [0] := by decide +kernel

-- MCR-00572 | LO 1183/1976 | Palavra repetida: "do do"
theorem rep_00572 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00573 | LO 1167/1975 | Palavra repetida: "do do"
theorem rep_00573 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00574 | LO 1163/1975 | Palavra repetida: "do do"
theorem rep_00574 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00575 | LO 1157/1975 | Palavra repetida: "do do"
theorem rep_00575 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00576 | LO 1156/1975 | Palavra repetida: "do do"
theorem rep_00576 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00577 | LO 1152/1975 | Palavra repetida: "do do"
theorem rep_00577 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00578 | LO 1133/1975 | Palavra repetida: "do do"
theorem rep_00578 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00579 | LO 1132/1975 | Palavra repetida: "do do"
theorem rep_00579 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00580 | LO 1131/1975 | Palavra repetida: "do do"
theorem rep_00580 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00581 | LO 1130/1975 | Palavra repetida: "do do"
theorem rep_00581 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00582 | LO 1126/1975 | Remissão à norma revogada LO 1121/1974
def rem_norma_rev_00582_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00582 : BrLaw.avaliar rem_norma_rev_00582_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00583 | LO 1124/1975 | Palavra repetida: "de de"
theorem rep_00583 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00584 | LO 1122/1974 | Palavra repetida: "do do"
theorem rep_00584 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00585 | LO 1120/1974 | Palavra repetida: "do do"
theorem rep_00585 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00586 | LO 1114/1974 | Palavra repetida: "ao ao"
theorem rep_00586 : BrLaw.Texto.palavrasRepetidas ["ao", "ao"] = [0] := by decide +kernel

-- MCR-00587 | LO 1114/1974 | Palavra repetida: "do do"
theorem rep_00587 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00588 | LO 1105/1974 | Palavra repetida: "do do"
theorem rep_00588 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00589 | LO 1103/1974 | Palavra repetida: "do do"
theorem rep_00589 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00590 | LO 1102/1974 | Palavra repetida: "do do"
theorem rep_00590 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00591 | LO 1102/1974 | Palavra repetida: "no no"
theorem rep_00591 : BrLaw.Texto.palavrasRepetidas ["no", "no"] = [0] := by decide +kernel

-- MCR-00592 | LO 1097/1974 | Palavra repetida: "do do"
theorem rep_00592 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00593 | LO 1096/1974 | Palavra repetida: "do do"
theorem rep_00593 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00594 | LO 1089/1974 | Palavra repetida: "na na"
theorem rep_00594 : BrLaw.Texto.palavrasRepetidas ["na", "na"] = [0] := by decide +kernel

-- MCR-00595 | LO 1072/1974 | Palavra repetida: "de de"
theorem rep_00595 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00596 | LO 1066/1974 | Palavra repetida: "de de"
theorem rep_00596 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00597 | LO 1006/1973 | Palavra repetida: "de de"
theorem rep_00597 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00598 | LO 923/1972 | Palavra repetida: "do do"
theorem rep_00598 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00599 | LO 803/1972 | Palavra repetida: "de de"
theorem rep_00599 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00600 | LO 781/1971 | Palavra repetida: "rena rena"
theorem rep_00600 : BrLaw.Texto.palavrasRepetidas ["rena", "rena"] = [0] := by decide +kernel

-- MCR-00601 | LO 780/1971 | Palavra repetida: "de de"
theorem rep_00601 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00602 | LO 760/1971 | Palavra repetida: "de de"
theorem rep_00602 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00603 | LO 752/1971 | Palavra repetida: "por por"
theorem rep_00603 : BrLaw.Texto.palavrasRepetidas ["por", "por"] = [0] := by decide +kernel

-- MCR-00604 | LO 751/1971 | Palavra repetida: "do do"
theorem rep_00604 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00605 | LO 739/1971 | Palavra repetida: "de de"
theorem rep_00605 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00606 | LO 738/1971 | Palavra repetida: "do do"
theorem rep_00606 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00607 | LO 727/1971 | Palavra repetida: "com com"
theorem rep_00607 : BrLaw.Texto.palavrasRepetidas ["com", "com"] = [0] := by decide +kernel

-- MCR-00608 | LO 725/1971 | Palavra repetida: "do do"
theorem rep_00608 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00609 | LO 691/1970 | Palavra repetida: "do do"
theorem rep_00609 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00610 | LO 691/1970 | Palavra repetida: "do do"
theorem rep_00610 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00611 | LO 618/1970 | Palavra repetida: "do do"
theorem rep_00611 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00612 | LO 594/1969 | Palavra repetida: "das das"
theorem rep_00612 : BrLaw.Texto.palavrasRepetidas ["das", "das"] = [0] := by decide +kernel

-- MCR-00613 | LO 551/1969 | Palavra repetida: "de de"
theorem rep_00613 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00614 | LO 527/1969 | Artigo duplicado: Art. 69
theorem dup_00614 : (BrLaw.duplicados [300, 600, 800, 900, 1000, 1300, 1500, 1801, 2300, 2502, 2700, 2815, 3415, 3600, 4000, 4200, 4401, 4700, 4900, 5100, 5200, 5300, 5615, 5700, 5900, 6000, 6400, 6900, 6900, 7000, 7600, 7900, 8000, 8100, 8315, 8500, 8900, 9000, 9700, 9900, 10100, 10300, 10400, 10500, 10600, 10700, 10900, 11400, 11500, 11600, 11715, 11900, 12200, 12300, 12500, 12700, 12800, 12900, 13400, 14300]).contains 6900 = true := by decide +kernel

-- MCR-00615 | LO 525/1969 | Palavra repetida: "de de"
theorem rep_00615 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00616 | LO 497/1968 | Palavra repetida: "no no"
theorem rep_00616 : BrLaw.Texto.palavrasRepetidas ["no", "no"] = [0] := by decide +kernel

-- MCR-00617 | LO 497/1968 | Palavra repetida: "de de"
theorem rep_00617 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00618 | LO 467/1968 | Palavra repetida: "ao ao"
theorem rep_00618 : BrLaw.Texto.palavrasRepetidas ["ao", "ao"] = [0] := by decide +kernel

-- MCR-00619 | LO 435/1968 | Palavra repetida: "no no"
theorem rep_00619 : BrLaw.Texto.palavrasRepetidas ["no", "no"] = [0] := by decide +kernel

-- MCR-00620 | LO 410/1968 | Palavra repetida: "do do"
theorem rep_00620 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00621 | LO 395/1967 | Palavra repetida: "no no"
theorem rep_00621 : BrLaw.Texto.palavrasRepetidas ["no", "no"] = [0] := by decide +kernel

-- MCR-00622 | LO 292/1967 | Palavra repetida: "do do"
theorem rep_00622 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00623 | LC 139/2021 | Artigo duplicado: Art. 92, Art. 29, Art. 148
theorem dup_00623 : (BrLaw.duplicados [100, 200, 300, 500, 600, 700, 800, 9200, 1000, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2600, 2700, 2800, 2900, 3000, 3100, 3200, 3300, 3500, 3600, 3800, 3900, 4000, 4100, 4200, 4300, 4400, 4500, 4600, 4700, 4800, 4900, 5000, 5100, 5200, 5300, 5400, 5500, 5600, 5700, 5800, 5900, 6000, 6100, 6200, 6300, 6400, 6500, 6600, 6700, 6800, 6900, 7000, 7100, 72200, 7300, 7400, 7500, 7600, 7700, 7900, 8000, 8100, 8200, 8300, 8400, 8500, 8600, 8700, 8800, 8900, 9000, 9100, 9200, 9300, 9400, 9600, 9700, 9800, 2900, 10000, 10100, 10200, 10300, 10400, 10500, 10600, 10700, 10800, 10900, 11100, 11200, 11300, 11400, 11500, 11600, 11700, 11800, 11900, 12100, 12200, 12300, 12400, 12500, 12600, 12700, 12800, 12900, 13000, 13100, 13200, 13300, 13400, 13600, 13700, 13800, 13900, 14100, 14800, 14400, 14500, 14600, 14700, 14800, 14900, 15000, 15100, 15200, 15300, 15400, 15500, 15600, 15700, 15900, 16000, 16100, 16200]).contains 9200 = true := by decide +kernel

-- MCR-00624 | LC 138/2021 | Artigo duplicado: Art. 1
theorem dup_00624 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2600, 2700, 2800, 2900, 3000, 3100, 3200, 3300, 3400, 3500, 3600, 3700, 3800, 3900, 4000, 4100, 4200, 4300, 4400, 4500, 4600, 4700, 4800, 4900, 5000, 5100, 5200, 5300, 5400, 5500, 5600, 5700, 5800, 5900, 6000, 6100, 6200, 6300, 6400, 6500, 6600, 6700, 6800, 6900, 7000, 7100, 7200, 7300, 7400, 7500, 7600, 7700, 7800, 7900, 8000, 8100, 8200, 8300, 8400, 8500, 8600, 8700, 8800, 8900, 9000, 9100, 9200, 9300, 9400, 9500, 9600, 9700, 9800, 9900, 10000, 10100, 10200, 10300, 10400, 10500, 10600, 10700, 10800, 10900, 11000, 11100, 11200, 11300, 11400, 11500, 11600, 11700, 11800, 11900, 12000, 12100, 12200, 12300, 12400, 12500, 12600, 12700, 12800, 12900, 13000, 13100, 13200, 13300, 13400, 13500, 13600, 13700, 13800, 13900, 14000, 14100, 14200, 14300, 14400, 14500, 14600, 14700, 14800, 14900, 15000, 15100, 15200, 15300, 15400, 15500, 15600, 15700, 15800, 15900, 16000, 16100, 16200, 16300, 16400, 16500, 16600, 16700, 16800, 16900, 17000, 17100, 17200, 17300, 17400, 17500, 17600, 17700, 100, 17900, 18000, 18100, 18200, 18300, 18400, 18500, 18600, 18700, 18800, 18900, 19000, 19100, 19200, 19300, 19400, 19500, 19600, 19700, 19800, 19900, 20000, 20100, 20200, 20300, 20400, 20500, 20700, 20800, 20900, 21000, 21100, 21200, 21300, 21400, 21500, 21600, 21700, 21800, 21900, 22000, 22100, 22200, 22300, 22400, 22500, 22600, 22700, 22800, 22900, 23000, 23100, 23200, 23300, 23400, 23500, 23600, 23700, 23800, 23900]).contains 100 = true := by decide +kernel

-- MCR-00625 | LC 129/2021 | Cláusula genérica de revogação vedada após LC 107/2001 (20210629)
theorem rev_gen_00625 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20210629 = true := by decide +kernel

-- MCR-00626 | LC 124/2020 | Cláusula genérica de revogação vedada após LC 107/2001 (20201208)
theorem rev_gen_00626 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20201208 = true := by decide +kernel

-- MCR-00627 | LC 118/2019 | Cláusula genérica de revogação vedada após LC 107/2001 (20181219)
theorem rev_gen_00627 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20181219 = true := by decide +kernel

-- MCR-00628 | LC 117/2018 | Remissão à norma revogada LC 59/2008
def rem_norma_rev_00628_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00628 : BrLaw.avaliar rem_norma_rev_00628_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00629 | LC 113/2017 | Art. 1 declara Parágrafo único e parágrafo numerado (LC 95/1998, art. 10, II)
theorem par_conf_00629 : BrLaw.Regras.conflitoParagrafoUnico [1, 100, 200] = true := by decide +kernel

-- MCR-00630 | LC 111/2017 | Remissão à norma revogada LC 59/2008
def rem_norma_rev_00630_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00630 : BrLaw.avaliar rem_norma_rev_00630_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00631 | LC 108/2017 | Cláusula genérica de revogação vedada após LC 107/2001 (20170927)
theorem rev_gen_00631 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20170927 = true := by decide +kernel

-- MCR-00632 | LC 107/2017 | Cláusula genérica de revogação vedada após LC 107/2001 (20170913)
theorem rev_gen_00632 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20170913 = true := by decide +kernel

-- MCR-00633 | LC 102/2016 | Cláusula genérica de revogação vedada após LC 107/2001 (20160104)
theorem rev_gen_00633 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20160104 = true := by decide +kernel

-- MCR-00634 | LC 102/2016 | Remissão à norma revogada LO 4663/2014
def rem_norma_rev_00634_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00634 : BrLaw.avaliar rem_norma_rev_00634_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00635 | LC 101/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20151223)
theorem rev_gen_00635 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20151223 = true := by decide +kernel

-- MCR-00636 | LC 93/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20141218)
theorem rev_gen_00636 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20141218 = true := by decide +kernel

-- MCR-00637 | LC 90/2013 | Remissão à norma revogada LC 57/2008
def rem_norma_rev_00637_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00637 : BrLaw.avaliar rem_norma_rev_00637_alvo ⟨1, 1100, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00638 | LC 89/2013 | Remissão à norma revogada LC 57/2008
def rem_norma_rev_00638_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00638 : BrLaw.avaliar rem_norma_rev_00638_alvo ⟨1, 1100, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00639 | LC 87/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130627)
theorem rev_gen_00639 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130627 = true := by decide +kernel

-- MCR-00640 | LC 50/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20071008)
theorem rev_gen_00640 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20071008 = true := by decide +kernel

end BrLaw.Achados.Mcr008
