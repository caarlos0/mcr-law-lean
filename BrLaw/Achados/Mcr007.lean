import BrLaw.Model
import BrLaw.Texto
import BrLaw.Historico
import BrLaw.Regras

/-!
# BrLaw.Achados.Mcr007

Arquivo gerado automaticamente por `scripts/gen_lean.py`.
Cada achado possui um teorema verificado pelo kernel (`decide +kernel`).
-/
namespace BrLaw.Achados.Mcr007

-- MCR-00481 | LO 410/1968 | Palavra repetida: "do do"
theorem rep_00481 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00482 | LO 395/1967 | Palavra repetida: "no no"
theorem rep_00482 : BrLaw.Texto.palavrasRepetidas ["no", "no"] = [0] := by decide +kernel

-- MCR-00483 | LO 292/1967 | Palavra repetida: "do do"
theorem rep_00483 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00484 | LC 139/2021 | Artigo duplicado: Art. 29, Art. 148
theorem dup_00484 : (BrLaw.duplicados [100, 200, 300, 500, 600, 700, 800, 1000, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2600, 2700, 2800, 2900, 3000, 3100, 3200, 3300, 3500, 3600, 3800, 3900, 4000, 4100, 4200, 4300, 4400, 4500, 4600, 4700, 4800, 4900, 5000, 5100, 5200, 5300, 5400, 5500, 5600, 5700, 5800, 5900, 6000, 6100, 6200, 6300, 6400, 6500, 6600, 6700, 6800, 6900, 7000, 7100, 7300, 7400, 7500, 7600, 7700, 7900, 8000, 8100, 8200, 8300, 8400, 8500, 8600, 8700, 8800, 8900, 9000, 9100, 9200, 9300, 9400, 9600, 9700, 9800, 2900, 10000, 10100, 10200, 10300, 10400, 10500, 10600, 10700, 10800, 10900, 11100, 11200, 11300, 11400, 11500, 11600, 11700, 11800, 11900, 12100, 12200, 12300, 12400, 12500, 12600, 12700, 12800, 12900, 13000, 13100, 13200, 13300, 13400, 13600, 13700, 13800, 13900, 14100, 14800, 14400, 14500, 14600, 14700, 14800, 14900, 15000, 15100, 15200, 15300, 15400, 15500, 15600, 15700, 15900, 16000, 16100, 16200]).contains 2900 = true := by decide +kernel

-- MCR-00485 | LC 138/2021 | Artigo duplicado: Art. 1
theorem dup_00485 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2600, 2700, 2800, 2900, 3000, 3100, 3200, 3300, 3400, 3500, 3600, 3700, 3800, 3900, 4000, 4100, 4200, 4300, 4400, 4500, 4600, 4700, 4800, 4900, 5000, 5100, 5200, 5300, 5400, 5500, 5600, 5700, 5800, 5900, 6000, 6100, 6200, 6300, 6400, 6500, 6600, 6700, 6800, 6900, 7000, 7100, 7200, 7300, 7400, 7500, 7600, 7700, 7800, 7900, 8000, 8100, 8200, 8300, 8400, 8500, 8600, 8700, 8800, 8900, 9000, 9100, 9200, 9300, 9400, 9500, 9600, 9700, 9800, 9900, 10000, 10100, 10200, 10300, 10400, 10500, 10600, 10700, 10800, 10900, 11000, 11100, 11200, 11300, 11400, 11500, 11600, 11700, 11800, 11900, 12000, 12100, 12200, 12300, 12400, 12500, 12600, 12700, 12800, 12900, 13000, 13100, 13200, 13300, 13400, 13500, 13600, 13700, 13800, 13900, 14000, 14100, 14200, 14300, 14400, 14500, 14600, 14700, 14800, 14900, 15000, 15100, 15200, 15300, 15400, 15500, 15600, 15700, 15800, 15900, 16000, 16100, 16200, 16300, 16400, 16500, 16600, 16700, 16800, 16900, 17000, 17100, 17200, 17300, 17400, 17500, 17600, 17700, 100, 17900, 18000, 18100, 18200, 18300, 18400, 18500, 18600, 18700, 18800, 18900, 19000, 19100, 19200, 19300, 19400, 19500, 19600, 19700, 19800, 19900, 20000, 20100, 20200, 20300, 20400, 20500, 20700, 20800, 20900, 21000, 21100, 21200, 21300, 21400, 21500, 21600, 21700, 21800, 21900, 22000, 22100, 22200, 22300, 22400, 22500, 22600, 22700, 22800, 22900, 23000, 23100, 23200, 23300, 23400, 23500, 23600, 23700, 23800, 23900]).contains 100 = true := by decide +kernel

-- MCR-00486 | LC 129/2021 | Cláusula genérica de revogação vedada após LC 107/2001 (20210629)
theorem rev_gen_00486 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20210629 = true := by decide +kernel

-- MCR-00487 | LC 124/2020 | Cláusula genérica de revogação vedada após LC 107/2001 (20201208)
theorem rev_gen_00487 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20201208 = true := by decide +kernel

-- MCR-00488 | LC 118/2019 | Cláusula genérica de revogação vedada após LC 107/2001 (20181219)
theorem rev_gen_00488 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20181219 = true := by decide +kernel

-- MCR-00489 | LC 117/2018 | Remissão à norma revogada LC 59/2008
def rem_norma_rev_00489_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00489 : BrLaw.avaliar rem_norma_rev_00489_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00490 | LC 113/2017 | Art. 1 declara Parágrafo único e parágrafo numerado (LC 95/1998, art. 10, II)
theorem par_conf_00490 : BrLaw.Regras.conflitoParagrafoUnico [1, 100, 200] = true := by decide +kernel

-- MCR-00491 | LC 111/2017 | Remissão à norma revogada LC 59/2008
def rem_norma_rev_00491_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00491 : BrLaw.avaliar rem_norma_rev_00491_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00492 | LC 108/2017 | Cláusula genérica de revogação vedada após LC 107/2001 (20170927)
theorem rev_gen_00492 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20170927 = true := by decide +kernel

-- MCR-00493 | LC 107/2017 | Cláusula genérica de revogação vedada após LC 107/2001 (20170913)
theorem rev_gen_00493 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20170913 = true := by decide +kernel

-- MCR-00494 | LC 102/2016 | Cláusula genérica de revogação vedada após LC 107/2001 (20160104)
theorem rev_gen_00494 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20160104 = true := by decide +kernel

-- MCR-00495 | LC 102/2016 | Remissão à norma revogada LO 4663/2014
def rem_norma_rev_00495_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00495 : BrLaw.avaliar rem_norma_rev_00495_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00496 | LC 101/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20151223)
theorem rev_gen_00496 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20151223 = true := by decide +kernel

-- MCR-00497 | LC 93/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20141218)
theorem rev_gen_00497 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20141218 = true := by decide +kernel

-- MCR-00498 | LC 90/2013 | Remissão à norma revogada LC 57/2008
def rem_norma_rev_00498_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00498 : BrLaw.avaliar rem_norma_rev_00498_alvo ⟨1, 1100, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00499 | LC 89/2013 | Remissão à norma revogada LC 57/2008
def rem_norma_rev_00499_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00499 : BrLaw.avaliar rem_norma_rev_00499_alvo ⟨1, 1100, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00500 | LC 87/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130627)
theorem rev_gen_00500 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130627 = true := by decide +kernel

-- MCR-00501 | LC 50/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20071008)
theorem rev_gen_00501 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20071008 = true := by decide +kernel

-- MCR-00502 | LC 49/2007 | Remissão à norma revogada LC 10/1996
def rem_norma_rev_00502_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00502 : BrLaw.avaliar rem_norma_rev_00502_alvo ⟨1, 3700, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00503 | LC 45/2006 | Remissão à norma revogada LC 11/1996
def rem_norma_rev_00503_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00503 : BrLaw.avaliar rem_norma_rev_00503_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00504 | LC 45/2006 | Remissão à norma revogada LC 11/1996
def rem_norma_rev_00504_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00504 : BrLaw.avaliar rem_norma_rev_00504_alvo ⟨1, 18200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00505 | LC 42/2005 | Cláusula genérica de revogação vedada após LC 107/2001 (20051208)
theorem rev_gen_00505 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20051208 = true := by decide +kernel

-- MCR-00506 | LC 41/2005 | Remissão à norma revogada LC 11/1996
def rem_norma_rev_00506_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00506 : BrLaw.avaliar rem_norma_rev_00506_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00507 | LC 39/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040730)
theorem rev_gen_00507 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040730 = true := by decide +kernel

-- MCR-00508 | LC 36/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20031222)
theorem rev_gen_00508 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20031222 = true := by decide +kernel

-- MCR-00509 | LC 33/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030829)
theorem rev_gen_00509 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030829 = true := by decide +kernel

-- MCR-00510 | LC 32/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030829)
theorem rev_gen_00510 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030829 = true := by decide +kernel

-- MCR-00511 | LC 31/2003 | Remissão à norma revogada LO 3045/1996
def rem_norma_rev_00511_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00511 : BrLaw.avaliar rem_norma_rev_00511_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00512 | LC 30/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030714)
theorem rev_gen_00512 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030714 = true := by decide +kernel

-- MCR-00513 | LC 29/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030711)
theorem rev_gen_00513 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030711 = true := by decide +kernel

-- MCR-00514 | LC 29/2003 | Remissão à norma revogada LC 11/1996
def rem_norma_rev_00514_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00514 : BrLaw.avaliar rem_norma_rev_00514_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00515 | LC 12/1997 | Remissão à norma revogada LC 10/1996
def rem_norma_rev_00515_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00515 : BrLaw.avaliar rem_norma_rev_00515_alvo ⟨1, 10700, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00516 | LC 11/1996 | Artigo duplicado: Art. 104, Art. 106
theorem dup_00516 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1200, 1300, 1400, 1500, 1600, 1700, 1900, 2000, 2100, 2300, 2400, 2500, 2600, 2700, 2800, 2900, 3000, 3100, 3200, 3300, 3400, 3500, 3600, 3700, 3800, 3900, 4000, 4100, 4200, 4300, 4400, 4500, 4600, 4700, 4800, 4900, 5000, 5100, 5200, 5300, 5400, 5500, 5600, 5700, 5800, 5900, 6000, 6100, 6200, 6300, 6400, 6500, 6600, 6700, 6800, 6900, 7000, 7100, 7200, 7300, 7400, 7500, 7600, 7700, 7800, 7900, 8000, 8100, 8200, 8300, 8400, 8500, 8600, 8700, 8800, 8900, 9000, 9100, 9300, 9400, 9500, 9600, 9700, 9800, 9900, 10000, 10400, 10200, 10300, 10400, 10600, 10600, 10700, 10900, 11000, 11100, 11200, 11300, 11400, 11500, 11600, 11700, 11800, 11900, 12000, 12100, 12200, 12300, 12400, 12500, 12600, 12700, 12800, 12900, 13000, 13100, 13200, 13300, 13500, 13600, 13700, 13800, 13900, 14000]).contains 10400 = true := by decide +kernel

-- MCR-00517 | LC 1/1993 | Palavra repetida: "nana nana"
theorem rep_00517 : BrLaw.Texto.palavrasRepetidas ["nana", "nana"] = [0] := by decide +kernel

-- MCR-00518 | ELO 8/2004 | Artigo duplicado: Art. 17, Art. 18, Art. 3, Art. 4, Art. 5, Art. 6, Art. 8, Art. 9, Art. 13, Art. 14, Art. 15, Art. 16, Art. 19, Art. 20, Art. 564, Art. 22, Art. 23, Art. 24, Art. 26, Art. 28, Art. 29, Art. 30, Art. 31, Art. 35, Art. 36, Art. 37, Art. 38
theorem dup_00518 : (BrLaw.duplicados [200, 300, 400, 500, 600, 800, 1700, 1800, 900, 1000, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 56400, 2200, 2300, 2400, 2600, 2700, 2800, 2900, 3000, 3100, 3500, 3600, 3700, 3800, 300, 400, 500, 600, 700, 800, 1700, 1800, 900, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 56400, 2200, 2300, 2400, 2600, 2800, 2900, 3000, 3100, 3500, 3600, 3700, 3800, 3900]).contains 1700 = true := by decide +kernel

end BrLaw.Achados.Mcr007
