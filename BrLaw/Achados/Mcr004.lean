import BrLaw.Model
import BrLaw.Texto
import BrLaw.Historico

/-!
# BrLaw.Achados.Mcr004

Arquivo gerado automaticamente por `scripts/gen_lean.py`.
Cada achado possui um teorema verificado pelo kernel (`decide +kernel`).
-/
namespace BrLaw.Achados.Mcr004

-- MCR-00241 | LO 2655/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00241_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00241 : BrLaw.avaliar rem_norma_rev_00241_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00242 | LO 2635/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00242_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00242 : BrLaw.avaliar rem_norma_rev_00242_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00243 | LO 2628/1992 | Artigo duplicado: Art. 68, Art. 128, Art. 135, Art. 145
theorem dup_00243 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2600, 2700, 2800, 2900, 3000, 3100, 3200, 3300, 3400, 3500, 3600, 3700, 3800, 3900, 4000, 4100, 4200, 4300, 4400, 4500, 4600, 4700, 4800, 4900, 5000, 5100, 5200, 5300, 5400, 5500, 5600, 5700, 5800, 5900, 6000, 6100, 6200, 6300, 6400, 6500, 6800, 6700, 6800, 6900, 7000, 7100, 7200, 7300, 7400, 7500, 7700, 7800, 7900, 8000, 8100, 8200, 8300, 8400, 8500, 8600, 8700, 8800, 8900, 9000, 9100, 9200, 9300, 9400, 9500, 9600, 9700, 9800, 9900, 10000, 10100, 10200, 10300, 10400, 10500, 10600, 10700, 10800, 10900, 11000, 11100, 11200, 11300, 11400, 11500, 11600, 11700, 11800, 11900, 12000, 12100, 12200, 12300, 12400, 12500, 12800, 12700, 12800, 12900, 13000, 13100, 13500, 13300, 13400, 13500, 13600, 13700, 13800, 13900, 14000, 14100, 14500, 14300, 14400, 14500, 14600, 14700, 14800, 14900, 15000, 15100, 15200, 15300, 15400, 15500, 15600, 15700, 15800, 15900, 16000, 16100, 16200, 16300, 16400, 16500, 16600, 16700, 16800]).contains 6800 = true := by decide +kernel

-- MCR-00244 | LO 2609/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00244_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00244 : BrLaw.avaliar rem_norma_rev_00244_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00245 | LO 2601/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00245_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00245 : BrLaw.avaliar rem_norma_rev_00245_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00246 | LO 2599/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00246_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00246 : BrLaw.avaliar rem_norma_rev_00246_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00247 | LO 2593/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00247_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00247 : BrLaw.avaliar rem_norma_rev_00247_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00248 | LO 2588/1992 | Artigo duplicado: Art. 48
theorem dup_00248 : (BrLaw.duplicados [4800, 3900, 4800]).contains 4800 = true := by decide +kernel

-- MCR-00249 | LO 2585/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00249_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00249 : BrLaw.avaliar rem_norma_rev_00249_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00250 | LO 2562/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00250_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00250 : BrLaw.avaliar rem_norma_rev_00250_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00251 | LO 2559/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00251_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00251 : BrLaw.avaliar rem_norma_rev_00251_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00252 | LO 2542/1991 | Palavra repetida: "de de"
theorem rep_00252 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00253 | LO 2523/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00253_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00253 : BrLaw.avaliar rem_norma_rev_00253_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00254 | LO 2507/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00254_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00254 : BrLaw.avaliar rem_norma_rev_00254_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00255 | LO 2506/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00255_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00255 : BrLaw.avaliar rem_norma_rev_00255_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00256 | LO 2497/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00256_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00256 : BrLaw.avaliar rem_norma_rev_00256_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00257 | LO 2477/1991 | Artigo duplicado: Art. 12, Art. 38
theorem dup_00257 : (BrLaw.duplicados [1200, 3215, 8000, 1415, 1200, 1300, 14400, 1500, 1600, 1700, 1800, 1900, 2100, 2300, 2400, 2515, 2700, 2800, 3000, 3100, 3800, 3800]).contains 1200 = true := by decide +kernel

-- MCR-00258 | LO 2449/1991 | Artigo duplicado: Art. 49
theorem dup_00258 : (BrLaw.duplicados [4900, 3200, 4900]).contains 4900 = true := by decide +kernel

-- MCR-00259 | LO 2445/1991 | Artigo duplicado: Art. 49
theorem dup_00259 : (BrLaw.duplicados [4900, 4900]).contains 4900 = true := by decide +kernel

-- MCR-00260 | LO 2426/1991 | Palavra repetida: "do do"
theorem rep_00260 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00261 | LO 2424/1991 | Artigo duplicado: Art. 40
theorem dup_00261 : (BrLaw.duplicados [4000, 2900, 39200, 4000]).contains 4000 = true := by decide +kernel

-- MCR-00262 | LO 2415/1991 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00262_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00262 : BrLaw.avaliar rem_norma_rev_00262_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00263 | LO 2406/1991 | Palavra repetida: "do do"
theorem rep_00263 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00264 | LO 2391/1990 | Artigo duplicado: Art. 7, Art. 8, Art. 9
theorem dup_00264 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 700, 700, 800, 800, 900, 900, 1000]).contains 700 = true := by decide +kernel

-- MCR-00265 | LO 2220/1990 | Art. 19 não encontrado em LO 1379/1981
def rem_art_inex_00265_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node .leaf { num := 300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00265 : BrLaw.avaliar rem_art_inex_00265_alvo ⟨1, 1900, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00266 | LO 2314/1990 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00266_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00266 : BrLaw.avaliar rem_norma_rev_00266_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00267 | LO 2308/1990 | Palavra repetida: "de de"
theorem rep_00267 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00268 | LO 2277/1990 | Palavra repetida: "eras eras"
theorem rep_00268 : BrLaw.Texto.palavrasRepetidas ["eras", "eras"] = [0] := by decide +kernel

-- MCR-00269 | LO 2275/1990 | Art. 19 não encontrado em LO 1379/1981
def rem_art_inex_00269_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node .leaf { num := 300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00269 : BrLaw.avaliar rem_art_inex_00269_alvo ⟨1, 1900, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00270 | LO 2217/1989 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00270_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00270 : BrLaw.avaliar rem_norma_rev_00270_alvo ⟨1, 6200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00271 | LO 2211/1990 | Artigo duplicado: Art. 2
theorem dup_00271 : (BrLaw.duplicados [200, 100, 200, 300, 400]).contains 200 = true := by decide +kernel

-- MCR-00272 | LO 2206/1990 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00272_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00272 : BrLaw.avaliar rem_norma_rev_00272_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00273 | LO 2204/1990 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00273_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00273 : BrLaw.avaliar rem_norma_rev_00273_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00274 | LO 2189/1990 | Palavra repetida: "cera cera"
theorem rep_00274 : BrLaw.Texto.palavrasRepetidas ["cera", "cera"] = [0] := by decide +kernel

-- MCR-00275 | LO 2163/1989 | Palavra repetida: "do do"
theorem rep_00275 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00276 | LO 2159/1989 | Palavra repetida: "de de"
theorem rep_00276 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00277 | LO 2157/1989 | Data inexistente: 31/11/1989
theorem data_imp_00277 : BrLaw.Texto.dataValida 31 11 1989 = false := by decide +kernel

-- MCR-00278 | LO 2152/1989 | Artigo duplicado: Art. 3
theorem dup_00278 : (BrLaw.duplicados [100, 200, 300, 300]).contains 300 = true := by decide +kernel

-- MCR-00279 | LO 2166/1989 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00279_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00279 : BrLaw.avaliar rem_norma_rev_00279_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00280 | LO 2094/1989 | Art. 92 não encontrado em LO 1862/1988
def rem_art_inex_00280_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node (.node (.node .leaf { num := 100, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 200, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node .leaf { num := 300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)) { num := 400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node .leaf { num := 500, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 600, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf)) { num := 700, revogado := false, paragrafosEnumerados := true, paragrafos := (.node (.node .leaf 100 .leaf) 200 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node (.node .leaf { num := 800, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 900, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 1000, revogado := false, paragrafosEnumerados := true, paragrafos := (.node .leaf 1 .leaf), paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } (.node (.node .leaf { num := 1100, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 1200, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf))), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00280 : BrLaw.avaliar rem_art_inex_00280_alvo ⟨1, 9200, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00281 | LO 2091/1989 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00281_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00281 : BrLaw.avaliar rem_norma_rev_00281_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00282 | LO 2058/1989 | Artigo duplicado: Art. 1, Art. 3, Art. 2
theorem dup_00282 : (BrLaw.duplicados [100, 300, 100, 200, 300, 100, 200, 400]).contains 100 = true := by decide +kernel

-- MCR-00283 | LO 2057/1989 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00283_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00283 : BrLaw.avaliar rem_norma_rev_00283_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00284 | LO 2016/1989 | Artigo duplicado: Art. 1
theorem dup_00284 : (BrLaw.duplicados [100, 100, 200]).contains 100 = true := by decide +kernel

-- MCR-00285 | LO 2008/1989 | Palavra repetida: "do do"
theorem rep_00285 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00286 | LO 2007/1989 | Palavra repetida: "do do"
theorem rep_00286 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00287 | LO 2002/1989 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00287_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00287 : BrLaw.avaliar rem_norma_rev_00287_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00288 | LO 1995/1989 | Palavra repetida: "do do"
theorem rep_00288 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00289 | LO 1955/1989 | Artigo duplicado: Art. 39, Art. 29, Art. 19, Art. 2, Art. 3
theorem dup_00289 : (BrLaw.duplicados [2900, 3900, 3900, 2900, 3900, 100, 200, 3900, 2900, 300, 1900, 3900, 2900, 3900, 1900, 200, 3900, 2900, 3900, 2900, 300, 1900, 2900, 2900, 3900, 1900, 2900, 3900]).contains 3900 = true := by decide +kernel

-- MCR-00290 | LO 1932/1989 | Palavra repetida: "nene nene"
theorem rep_00290 : BrLaw.Texto.palavrasRepetidas ["nene", "nene"] = [0] := by decide +kernel

-- MCR-00291 | LO 1932/1989 | Art. 19 não encontrado em LO 1379/1981
def rem_art_inex_00291_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node .leaf { num := 300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00291 : BrLaw.avaliar rem_art_inex_00291_alvo ⟨1, 1900, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00292 | LO 1907/1989 | Palavra repetida: "de de"
theorem rep_00292 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00293 | LO 1901/1989 | Artigo duplicado: Art. 39
theorem dup_00293 : (BrLaw.duplicados [3900, 3900]).contains 3900 = true := by decide +kernel

-- MCR-00294 | LO 1833/1988 | Palavra repetida: "coco coco"
theorem rep_00294 : BrLaw.Texto.palavrasRepetidas ["coco", "coco"] = [0] := by decide +kernel

-- MCR-00295 | LO 1799/1988 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00295_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00295 : BrLaw.avaliar rem_norma_rev_00295_alvo ⟨1, 1500, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00296 | LO 1793/1988 | Palavra repetida: "de de"
theorem rep_00296 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00297 | LO 1723/1987 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00297_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00297 : BrLaw.avaliar rem_norma_rev_00297_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00298 | LO 1713/1987 | Palavra repetida: "de de"
theorem rep_00298 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00299 | LO 1682/1987 | Palavra repetida: "do do"
theorem rep_00299 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00300 | LO 1661/1986 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00300_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00300 : BrLaw.avaliar rem_norma_rev_00300_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00301 | LO 1657/1986 | Artigo duplicado: Art. 29, Art. 35
theorem dup_00301 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2600, 2700, 2800, 2900, 2900, 3000, 3100, 3200, 3300, 3400, 3500, 3500, 3600, 3700, 3800, 3900, 4000, 4100, 4200, 4300, 4400, 4500]).contains 2900 = true := by decide +kernel

-- MCR-00302 | LO 1651/1986 | Remissão à norma revogada LO 1657/1986
def rem_norma_rev_00302_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00302 : BrLaw.avaliar rem_norma_rev_00302_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00303 | LO 1651/1986 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00303_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00303 : BrLaw.avaliar rem_norma_rev_00303_alvo ⟨1, 1500, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00304 | LO 1651/1986 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00304_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00304 : BrLaw.avaliar rem_norma_rev_00304_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00305 | LO 1638/1986 | Palavra repetida: "roca roca"
theorem rep_00305 : BrLaw.Texto.palavrasRepetidas ["roca", "roca"] = [0] := by decide +kernel

-- MCR-00306 | LO 1622/1986 | Remissão à norma revogada LO 1495/1984
def rem_norma_rev_00306_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00306 : BrLaw.avaliar rem_norma_rev_00306_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00307 | LO 1588/1986 | Art. 19 não encontrado em LO 1379/1981
def rem_art_inex_00307_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node .leaf { num := 300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00307 : BrLaw.avaliar rem_art_inex_00307_alvo ⟨1, 1900, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00308 | LO 1562/1985 | Remissão à norma revogada LO 1510/1985
def rem_norma_rev_00308_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00308 : BrLaw.avaliar rem_norma_rev_00308_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00309 | LO 1560/1985 | Palavra repetida: "nene nene"
theorem rep_00309 : BrLaw.Texto.palavrasRepetidas ["nene", "nene"] = [0] := by decide +kernel

-- MCR-00310 | LO 1509/1985 | Art. 19 não encontrado em LO 1379/1981
def rem_art_inex_00310_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node .leaf { num := 300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00310 : BrLaw.avaliar rem_art_inex_00310_alvo ⟨1, 1900, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00311 | LO 1503/1985 | Art. 19 não encontrado em LO 1379/1981
def rem_art_inex_00311_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node .leaf { num := 300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00311 : BrLaw.avaliar rem_art_inex_00311_alvo ⟨1, 1900, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00312 | LO 1498/1984 | Palavra repetida: "de de"
theorem rep_00312 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00313 | LO 1494/1984 | Artigo duplicado: Art. 62
theorem dup_00313 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2600, 2700, 2800, 2900, 3000, 3100, 3200, 3300, 3400, 3500, 3600, 3700, 3800, 3900, 4000, 4100, 4200, 4300, 4400, 4500, 4600, 4700, 4800, 4900, 5000, 5100, 5200, 5300, 5400, 5500, 5600, 5700, 5800, 5900, 6000, 6100, 6200, 6200, 6300, 6400, 6500, 6600, 6700, 6800, 6900, 7000, 7100, 7200, 7300, 7400, 7500, 7600, 7700, 7800]).contains 6200 = true := by decide +kernel

-- MCR-00314 | LO 1467/1984 | Art. 19 não encontrado em LO 1379/1981
def rem_art_inex_00314_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node .leaf { num := 300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00314 : BrLaw.avaliar rem_art_inex_00314_alvo ⟨1, 1900, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00315 | LO 1442/1983 | Art. 19 não encontrado em LO 1379/1981
def rem_art_inex_00315_alvo : BrLaw.Norma :=
  { revogada := false, artigos := (.node (.node .leaf { num := 300, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf) { num := 400, revogado := false, paragrafosEnumerados := false, paragrafos := .leaf, paragrafosRevogados := .leaf, incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf } .leaf), somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_art_inex_00315 : BrLaw.avaliar rem_art_inex_00315_alvo ⟨1, 1900, 0, 0⟩ = .artigoInexistente := by decide +kernel

-- MCR-00316 | LO 1435/1982 | Palavra repetida: "do do"
theorem rep_00316 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00317 | LO 1397/1981 | Remissão à norma revogada LO 1358/1980
def rem_norma_rev_00317_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00317 : BrLaw.avaliar rem_norma_rev_00317_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00318 | LO 1369/1980 | Palavra repetida: "de de"
theorem rep_00318 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00319 | LO 1369/1980 | Remissão à norma revogada LO 1084/1974
def rem_norma_rev_00319_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00319 : BrLaw.avaliar rem_norma_rev_00319_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00320 | LO 1336/1979 | Remissão à norma revogada LO 1121/1974
def rem_norma_rev_00320_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00320 : BrLaw.avaliar rem_norma_rev_00320_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

end BrLaw.Achados.Mcr004
