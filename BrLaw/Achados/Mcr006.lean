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

-- MCR-00401 | LO 1397/1981 | Remissão à norma revogada LO 1358/1980
def rem_norma_rev_00401_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00401 : BrLaw.avaliar rem_norma_rev_00401_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00402 | LO 1369/1980 | Remissão à norma revogada LO 1084/1974
def rem_norma_rev_00402_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00402 : BrLaw.avaliar rem_norma_rev_00402_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00403 | LO 1336/1979 | Remissão à norma revogada LO 1121/1974
def rem_norma_rev_00403_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00403 : BrLaw.avaliar rem_norma_rev_00403_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00404 | LO 1205/1976 | Palavra repetida: "amem amem"
theorem rep_00404 : BrLaw.Texto.palavrasRepetidas ["amem", "amem"] = [0] := by decide +kernel

-- MCR-00405 | LO 1126/1975 | Remissão à norma revogada LO 1121/1974
def rem_norma_rev_00405_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00405 : BrLaw.avaliar rem_norma_rev_00405_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00406 | LO 781/1971 | Palavra repetida: "rena rena"
theorem rep_00406 : BrLaw.Texto.palavrasRepetidas ["rena", "rena"] = [0] := by decide +kernel

-- MCR-00407 | LO 727/1971 | Palavra repetida: "com com"
theorem rep_00407 : BrLaw.Texto.palavrasRepetidas ["com", "com"] = [0] := by decide +kernel

-- MCR-00408 | LO 594/1969 | Palavra repetida: "das das"
theorem rep_00408 : BrLaw.Texto.palavrasRepetidas ["das", "das"] = [0] := by decide +kernel

-- MCR-00409 | LO 527/1969 | Artigo duplicado: Art. 69
theorem dup_00409 : (BrLaw.duplicados [300, 600, 800, 900, 1000, 1300, 1500, 1800, 2300, 2500, 2700, 2800, 3400, 3600, 4000, 4200, 4400, 4700, 4900, 5100, 5200, 5300, 5600, 5700, 5900, 6000, 6400, 6900, 6900, 7000, 7600, 7900, 8000, 8100, 8300, 8500, 8900, 9000, 9700, 9900, 10100, 10300, 10400, 10500, 10600, 10700, 10900, 11400, 11500, 11600, 11700, 11900, 12200, 12300, 12500, 12700, 12800, 12900, 13400, 14300]).contains 6900 = true := by decide +kernel

-- MCR-00410 | LC 129/2021 | Cláusula genérica de revogação vedada após LC 107/2001 (20210629)
theorem rev_gen_00410 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20210629 = true := by decide +kernel

-- MCR-00411 | LC 124/2020 | Cláusula genérica de revogação vedada após LC 107/2001 (20201208)
theorem rev_gen_00411 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20201208 = true := by decide +kernel

-- MCR-00412 | LC 118/2019 | Cláusula genérica de revogação vedada após LC 107/2001 (20181219)
theorem rev_gen_00412 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20181219 = true := by decide +kernel

-- MCR-00413 | LC 117/2018 | Remissão à norma revogada LC 59/2008
def rem_norma_rev_00413_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00413 : BrLaw.avaliar rem_norma_rev_00413_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00414 | LC 111/2017 | Remissão à norma revogada LC 59/2008
def rem_norma_rev_00414_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00414 : BrLaw.avaliar rem_norma_rev_00414_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00415 | LC 108/2017 | Cláusula genérica de revogação vedada após LC 107/2001 (20170927)
theorem rev_gen_00415 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20170927 = true := by decide +kernel

-- MCR-00416 | LC 107/2017 | Cláusula genérica de revogação vedada após LC 107/2001 (20170913)
theorem rev_gen_00416 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20170913 = true := by decide +kernel

-- MCR-00417 | LC 102/2016 | Cláusula genérica de revogação vedada após LC 107/2001 (20160104)
theorem rev_gen_00417 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20160104 = true := by decide +kernel

-- MCR-00418 | LC 102/2016 | Remissão à norma revogada LO 4663/2014
def rem_norma_rev_00418_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00418 : BrLaw.avaliar rem_norma_rev_00418_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00419 | LC 101/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20151223)
theorem rev_gen_00419 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20151223 = true := by decide +kernel

-- MCR-00420 | LC 93/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20141218)
theorem rev_gen_00420 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20141218 = true := by decide +kernel

-- MCR-00421 | LC 90/2013 | Remissão à norma revogada LC 57/2008
def rem_norma_rev_00421_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00421 : BrLaw.avaliar rem_norma_rev_00421_alvo ⟨1, 1100, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00422 | LC 89/2013 | Remissão à norma revogada LC 57/2008
def rem_norma_rev_00422_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00422 : BrLaw.avaliar rem_norma_rev_00422_alvo ⟨1, 1100, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00423 | LC 87/2013 | Cláusula genérica de revogação vedada após LC 107/2001 (20130627)
theorem rev_gen_00423 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20130627 = true := by decide +kernel

-- MCR-00424 | LC 50/2007 | Cláusula genérica de revogação vedada após LC 107/2001 (20071008)
theorem rev_gen_00424 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20071008 = true := by decide +kernel

-- MCR-00425 | LC 49/2007 | Remissão à norma revogada LC 10/1996
def rem_norma_rev_00425_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00425 : BrLaw.avaliar rem_norma_rev_00425_alvo ⟨1, 3700, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00426 | LC 45/2006 | Remissão à norma revogada LC 11/1996
def rem_norma_rev_00426_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00426 : BrLaw.avaliar rem_norma_rev_00426_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00427 | LC 45/2006 | Remissão à norma revogada LC 11/1996
def rem_norma_rev_00427_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00427 : BrLaw.avaliar rem_norma_rev_00427_alvo ⟨1, 18200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00428 | LC 42/2005 | Cláusula genérica de revogação vedada após LC 107/2001 (20051208)
theorem rev_gen_00428 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20051208 = true := by decide +kernel

-- MCR-00429 | LC 41/2005 | Remissão à norma revogada LC 11/1996
def rem_norma_rev_00429_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00429 : BrLaw.avaliar rem_norma_rev_00429_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00430 | LC 39/2004 | Cláusula genérica de revogação vedada após LC 107/2001 (20040730)
theorem rev_gen_00430 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20040730 = true := by decide +kernel

-- MCR-00431 | LC 36/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20031222)
theorem rev_gen_00431 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20031222 = true := by decide +kernel

-- MCR-00432 | LC 33/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030829)
theorem rev_gen_00432 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030829 = true := by decide +kernel

-- MCR-00433 | LC 32/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030829)
theorem rev_gen_00433 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030829 = true := by decide +kernel

-- MCR-00434 | LC 31/2003 | Remissão à norma revogada LO 3045/1996
def rem_norma_rev_00434_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00434 : BrLaw.avaliar rem_norma_rev_00434_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00435 | LC 30/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030714)
theorem rev_gen_00435 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030714 = true := by decide +kernel

-- MCR-00436 | LC 29/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030711)
theorem rev_gen_00436 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030711 = true := by decide +kernel

-- MCR-00437 | LC 29/2003 | Remissão à norma revogada LC 11/1996
def rem_norma_rev_00437_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00437 : BrLaw.avaliar rem_norma_rev_00437_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00438 | LC 12/1997 | Remissão à norma revogada LC 10/1996
def rem_norma_rev_00438_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00438 : BrLaw.avaliar rem_norma_rev_00438_alvo ⟨1, 10700, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00439 | LC 1/1993 | Palavra repetida: "nana nana"
theorem rep_00439 : BrLaw.Texto.palavrasRepetidas ["nana", "nana"] = [0] := by decide +kernel

-- MCR-00440 | ELO 8/2004 | Artigo duplicado: Art. 17, Art. 4, Art. 5, Art. 6, Art. 8, Art. 13, Art. 14, Art. 15, Art. 16, Art. 18, Art. 19, Art. 20, Art. 22, Art. 23, Art. 24, Art. 26, Art. 28, Art. 29, Art. 30, Art. 31, Art. 35, Art. 36, Art. 37
theorem dup_00440 : (BrLaw.duplicados [200, 300, 400, 500, 600, 800, 1700, 1000, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2200, 2300, 2400, 2600, 2700, 2800, 2900, 3000, 3100, 3500, 3600, 3700, 400, 500, 600, 700, 800, 1700, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2200, 2300, 2400, 2600, 2800, 2900, 3000, 3100, 3500, 3600, 3700, 3800, 3900]).contains 1700 = true := by decide +kernel

end BrLaw.Achados.Mcr006
