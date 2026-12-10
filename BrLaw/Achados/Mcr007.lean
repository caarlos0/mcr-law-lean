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

-- MCR-00481 | LO 2698/1992 | Palavra repetida: "de de"
theorem rep_00481 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00482 | LO 2671/1992 | Palavra repetida: "de de"
theorem rep_00482 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00483 | LO 2667/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00483_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00483 : BrLaw.avaliar rem_norma_rev_00483_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00484 | LO 2663/1992 | Palavra repetida: "em em"
theorem rep_00484 : BrLaw.Texto.palavrasRepetidas ["em", "em"] = [0] := by decide +kernel

-- MCR-00485 | LO 2661/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00485_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00485 : BrLaw.avaliar rem_norma_rev_00485_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00486 | LO 2655/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00486_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00486 : BrLaw.avaliar rem_norma_rev_00486_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00487 | LO 2635/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00487_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00487 : BrLaw.avaliar rem_norma_rev_00487_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00488 | LO 2628/1992 | Art. 128 declara Parágrafo único e parágrafo numerado (LC 95/1998, art. 10, II)
theorem par_conf_00488 : BrLaw.Regras.conflitoParagrafoUnico [1, 100, 200] = true := by decide +kernel

-- MCR-00489 | LO 2628/1992 | Artigo duplicado: Art. 68, Art. 128, Art. 135, Art. 145
theorem dup_00489 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2600, 2700, 2800, 2900, 3000, 3100, 3200, 3300, 3400, 3500, 3600, 3700, 3800, 3900, 4000, 4100, 4200, 4300, 4400, 4500, 4600, 4700, 4800, 4900, 5000, 5100, 5200, 5300, 5400, 5500, 5600, 5700, 5800, 5900, 6000, 6100, 6200, 6300, 6400, 6500, 6800, 6700, 6800, 6900, 7000, 7100, 7200, 7300, 7400, 7500, 7700, 7800, 7900, 8000, 8100, 8200, 8300, 8400, 8500, 8600, 8700, 8800, 8900, 9000, 9100, 9200, 9300, 9400, 9500, 9600, 9700, 9800, 9900, 10000, 10100, 10200, 10300, 10400, 10500, 10600, 10700, 10800, 10900, 11000, 11100, 11200, 11300, 11400, 11500, 11600, 11700, 11800, 11900, 12000, 12100, 12200, 12300, 12400, 12500, 12800, 12700, 12800, 12900, 13000, 13100, 13500, 13300, 13400, 13500, 13600, 13700, 13800, 13900, 14000, 14100, 14500, 14300, 14400, 14500, 14600, 14700, 14800, 14900, 15000, 15100, 15200, 15300, 15400, 15500, 15600, 15700, 15800, 15900, 16000, 16100, 16200, 16300, 16400, 16500, 16600, 16700, 16800]).contains 6800 = true := by decide +kernel

-- MCR-00490 | LO 2625/1992 | Art. 5 declara Parágrafo único e parágrafo numerado (LC 95/1998, art. 10, II)
theorem par_conf_00490 : BrLaw.Regras.conflitoParagrafoUnico [1, 100, 200, 300] = true := by decide +kernel

-- MCR-00491 | LO 2609/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00491_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00491 : BrLaw.avaliar rem_norma_rev_00491_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00492 | LO 2601/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00492_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00492 : BrLaw.avaliar rem_norma_rev_00492_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00493 | LO 2599/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00493_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00493 : BrLaw.avaliar rem_norma_rev_00493_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00494 | LO 2593/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00494_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00494 : BrLaw.avaliar rem_norma_rev_00494_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00495 | LO 2588/1992 | Artigo duplicado: Art. 48
theorem dup_00495 : (BrLaw.duplicados [4800, 3900, 4800]).contains 4800 = true := by decide +kernel

-- MCR-00496 | LO 2585/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00496_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00496 : BrLaw.avaliar rem_norma_rev_00496_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00497 | LO 2562/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00497_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00497 : BrLaw.avaliar rem_norma_rev_00497_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00498 | LO 2559/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00498_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00498 : BrLaw.avaliar rem_norma_rev_00498_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00499 | LO 2542/1991 | Palavra repetida: "de de"
theorem rep_00499 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00500 | LO 2523/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00500_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00500 : BrLaw.avaliar rem_norma_rev_00500_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00501 | LO 2507/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00501_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00501 : BrLaw.avaliar rem_norma_rev_00501_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00502 | LO 2506/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00502_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00502 : BrLaw.avaliar rem_norma_rev_00502_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00503 | LO 2497/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00503_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00503 : BrLaw.avaliar rem_norma_rev_00503_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00504 | LO 2477/1991 | Artigo duplicado: Art. 12, Art. 38
theorem dup_00504 : (BrLaw.duplicados [1200, 3215, 8000, 1415, 1200, 1300, 14400, 1500, 1600, 1700, 1800, 1900, 2100, 2300, 2400, 2515, 2700, 2800, 3000, 3100, 3800, 3800]).contains 1200 = true := by decide +kernel

-- MCR-00505 | LO 2449/1991 | Artigo duplicado: Art. 49
theorem dup_00505 : (BrLaw.duplicados [4900, 3200, 4900]).contains 4900 = true := by decide +kernel

-- MCR-00506 | LO 2445/1991 | Artigo duplicado: Art. 49
theorem dup_00506 : (BrLaw.duplicados [4900, 4900]).contains 4900 = true := by decide +kernel

-- MCR-00507 | LO 2426/1991 | Palavra repetida: "do do"
theorem rep_00507 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00508 | LO 2424/1991 | Artigo duplicado: Art. 40
theorem dup_00508 : (BrLaw.duplicados [4000, 2900, 39200, 4000]).contains 4000 = true := by decide +kernel

-- MCR-00509 | LO 2415/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00509_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00509 : BrLaw.avaliar rem_norma_rev_00509_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00510 | LO 2406/1991 | Palavra repetida: "do do"
theorem rep_00510 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00511 | LO 2391/1990 | Artigo duplicado: Art. 7, Art. 8, Art. 9
theorem dup_00511 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 700, 700, 800, 800, 900, 900, 1000]).contains 700 = true := by decide +kernel

-- MCR-00512 | LO 2220/1990 | Art. 19 não encontrado em LO 1379/1981
def rem_art_inex_00512_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node .leaf { num := 300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00512 : BrLaw.avaliar rem_art_inex_00512_alvo ⟨1, 1900, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00513 | LO 2314/1990 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00513_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00513 : BrLaw.avaliar rem_norma_rev_00513_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00514 | LO 2308/1990 | Palavra repetida: "de de"
theorem rep_00514 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00515 | LO 2277/1990 | Palavra repetida: "eras eras"
theorem rep_00515 : BrLaw.Texto.palavrasRepetidas ["eras", "eras"] = [0] := by decide +kernel

-- MCR-00516 | LO 2275/1990 | Art. 19 não encontrado em LO 1379/1981
def rem_art_inex_00516_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node .leaf { num := 300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00516 : BrLaw.avaliar rem_art_inex_00516_alvo ⟨1, 1900, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00517 | LO 2217/1989 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00517_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00517 : BrLaw.avaliar rem_norma_rev_00517_alvo ⟨1, 6200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00518 | LO 2211/1990 | Artigo duplicado: Art. 2
theorem dup_00518 : (BrLaw.duplicados [200, 100, 200, 300, 400]).contains 200 = true := by decide +kernel

-- MCR-00519 | LO 2206/1990 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00519_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00519 : BrLaw.avaliar rem_norma_rev_00519_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00520 | LO 2204/1990 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00520_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00520 : BrLaw.avaliar rem_norma_rev_00520_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00521 | LO 2189/1990 | Palavra repetida: "cera cera"
theorem rep_00521 : BrLaw.Texto.palavrasRepetidas ["cera", "cera"] = [0] := by decide +kernel

-- MCR-00522 | LO 2163/1989 | Palavra repetida: "do do"
theorem rep_00522 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00523 | LO 2159/1989 | Palavra repetida: "de de"
theorem rep_00523 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00524 | LO 2157/1989 | Data inexistente: 31/11/1989
theorem data_imp_00524 : BrLaw.Texto.dataValida 31 11 1989 = false := by decide +kernel

-- MCR-00525 | LO 2152/1989 | Artigo duplicado: Art. 3
theorem dup_00525 : (BrLaw.duplicados [100, 200, 300, 300]).contains 300 = true := by decide +kernel

-- MCR-00526 | LO 2166/1989 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00526_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00526 : BrLaw.avaliar rem_norma_rev_00526_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00527 | LO 2094/1989 | Art. 92 não encontrado em LO 1862/1988
def rem_art_inex_00527_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node (.node (.node .leaf { num := 100, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 200, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node .leaf { num := 300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)) { num := 400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node .leaf { num := 500, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 600, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)) { num := 700, revogado := false, paragrafosEnumerados := true, paragrafos := (.node (.node .leaf 100 .leaf) 200 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node (.node .leaf { num := 800, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 900, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 1000, revogado := false, paragrafosEnumerados := true, paragrafos := (.node .leaf 1 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node .leaf { num := 1100, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 1200, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf))), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00527 : BrLaw.avaliar rem_art_inex_00527_alvo ⟨1, 9200, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00528 | LO 2091/1989 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00528_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00528 : BrLaw.avaliar rem_norma_rev_00528_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00529 | LO 2058/1989 | Artigo duplicado: Art. 1, Art. 3, Art. 2
theorem dup_00529 : (BrLaw.duplicados [100, 300, 100, 200, 300, 100, 200, 400]).contains 100 = true := by decide +kernel

-- MCR-00530 | LO 2057/1989 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00530_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00530 : BrLaw.avaliar rem_norma_rev_00530_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00531 | LO 2016/1989 | Artigo duplicado: Art. 1
theorem dup_00531 : (BrLaw.duplicados [100, 100, 200]).contains 100 = true := by decide +kernel

-- MCR-00532 | LO 2008/1989 | Palavra repetida: "do do"
theorem rep_00532 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00533 | LO 2007/1989 | Palavra repetida: "do do"
theorem rep_00533 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00534 | LO 2002/1989 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00534_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00534 : BrLaw.avaliar rem_norma_rev_00534_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00535 | LO 1995/1989 | Palavra repetida: "do do"
theorem rep_00535 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00536 | LO 1955/1989 | Artigo duplicado: Art. 39, Art. 29, Art. 19, Art. 2, Art. 3
theorem dup_00536 : (BrLaw.duplicados [2900, 3900, 3900, 2900, 3900, 100, 200, 3900, 2900, 300, 1900, 3900, 2900, 3900, 1900, 200, 3900, 2900, 3900, 2900, 300, 1900, 2900, 2900, 3900, 1900, 2900, 3900]).contains 3900 = true := by decide +kernel

-- MCR-00537 | LO 1932/1989 | Palavra repetida: "nene nene"
theorem rep_00537 : BrLaw.Texto.palavrasRepetidas ["nene", "nene"] = [0] := by decide +kernel

-- MCR-00538 | LO 1932/1989 | Art. 19 não encontrado em LO 1379/1981
def rem_art_inex_00538_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node .leaf { num := 300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00538 : BrLaw.avaliar rem_art_inex_00538_alvo ⟨1, 1900, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00539 | LO 1907/1989 | Palavra repetida: "de de"
theorem rep_00539 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00540 | LO 1901/1989 | Artigo duplicado: Art. 39
theorem dup_00540 : (BrLaw.duplicados [3900, 3900]).contains 3900 = true := by decide +kernel

-- MCR-00541 | LO 1833/1988 | Palavra repetida: "coco coco"
theorem rep_00541 : BrLaw.Texto.palavrasRepetidas ["coco", "coco"] = [0] := by decide +kernel

-- MCR-00542 | LO 1799/1988 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00542_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00542 : BrLaw.avaliar rem_norma_rev_00542_alvo ⟨1, 1500, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00543 | LO 1793/1988 | Palavra repetida: "de de"
theorem rep_00543 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00544 | LO 1723/1987 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00544_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00544 : BrLaw.avaliar rem_norma_rev_00544_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00545 | LO 1713/1987 | Palavra repetida: "de de"
theorem rep_00545 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00546 | LO 1682/1987 | Palavra repetida: "do do"
theorem rep_00546 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00547 | LO 1661/1986 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00547_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00547 : BrLaw.avaliar rem_norma_rev_00547_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00548 | LO 1651/1986 | Remissão à norma revogada LO 1657/1986
def rem_norma_rev_00548_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00548 : BrLaw.avaliar rem_norma_rev_00548_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00549 | LO 1651/1986 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00549_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00549 : BrLaw.avaliar rem_norma_rev_00549_alvo ⟨1, 1500, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00550 | LO 1651/1986 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00550_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00550 : BrLaw.avaliar rem_norma_rev_00550_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00551 | LO 1638/1986 | Palavra repetida: "roca roca"
theorem rep_00551 : BrLaw.Texto.palavrasRepetidas ["roca", "roca"] = [0] := by decide +kernel

-- MCR-00552 | LO 1622/1986 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00552_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00552 : BrLaw.avaliar rem_norma_rev_00552_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00553 | LO 1588/1986 | Art. 19 não encontrado em LO 1379/1981
def rem_art_inex_00553_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node .leaf { num := 300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00553 : BrLaw.avaliar rem_art_inex_00553_alvo ⟨1, 1900, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00554 | LO 1562/1985 | Remissão à norma revogada LO 1510/1985
def rem_norma_rev_00554_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00554 : BrLaw.avaliar rem_norma_rev_00554_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00555 | LO 1560/1985 | Palavra repetida: "nene nene"
theorem rep_00555 : BrLaw.Texto.palavrasRepetidas ["nene", "nene"] = [0] := by decide +kernel

-- MCR-00556 | LO 1509/1985 | Art. 19 não encontrado em LO 1379/1981
def rem_art_inex_00556_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node .leaf { num := 300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00556 : BrLaw.avaliar rem_art_inex_00556_alvo ⟨1, 1900, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00557 | LO 1503/1985 | Art. 19 não encontrado em LO 1379/1981
def rem_art_inex_00557_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node .leaf { num := 300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00557 : BrLaw.avaliar rem_art_inex_00557_alvo ⟨1, 1900, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00558 | LO 1498/1984 | Palavra repetida: "de de"
theorem rep_00558 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00559 | LO 1467/1984 | Art. 19 não encontrado em LO 1379/1981
def rem_art_inex_00559_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node .leaf { num := 300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00559 : BrLaw.avaliar rem_art_inex_00559_alvo ⟨1, 1900, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00560 | LO 1442/1983 | Art. 19 não encontrado em LO 1379/1981
def rem_art_inex_00560_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node .leaf { num := 300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00560 : BrLaw.avaliar rem_art_inex_00560_alvo ⟨1, 1900, 0, 0⟩ = .artigoInexistente := by decide +kernel

end BrLaw.Achados.Mcr007
