import BrLaw.Model
import BrLaw.Texto
import BrLaw.Historico
import BrLaw.Regras

/-!
# BrLaw.Achados.Mcr005

Arquivo gerado automaticamente por `scripts/gen_lean.py`.
Cada achado possui um teorema verificado pelo kernel (`decide +kernel`).
-/
namespace BrLaw.Achados.Mcr005

-- MCR-00321 | LO 3494/2003 | Palavra repetida: "de de"
theorem rep_00321 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00322 | LO 3493/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030709)
theorem rev_gen_00322 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030709 = true := by decide +kernel

-- MCR-00323 | LO 3491/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030709)
theorem rev_gen_00323 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030709 = true := by decide +kernel

-- MCR-00324 | LO 3482/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030515)
theorem rev_gen_00324 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030515 = true := by decide +kernel

-- MCR-00325 | LO 3479/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030429)
theorem rev_gen_00325 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030429 = true := by decide +kernel

-- MCR-00326 | LO 3476/2003 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00326_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00326 : BrLaw.avaliar rem_norma_rev_00326_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00327 | LO 3473/2003 | Remissão à norma revogada LO 3439/2002
def rem_norma_rev_00327_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00327 : BrLaw.avaliar rem_norma_rev_00327_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00328 | LO 3473/2003 | Remissão à norma revogada LO 3439/2002
def rem_norma_rev_00328_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00328 : BrLaw.avaliar rem_norma_rev_00328_alvo ⟨1, 200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00329 | LO 3470/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030314)
theorem rev_gen_00329 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030314 = true := by decide +kernel

-- MCR-00330 | LO 3469/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030314)
theorem rev_gen_00330 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030314 = true := by decide +kernel

-- MCR-00331 | LO 3466/2003 | Cláusula genérica de revogação vedada após LC 107/2001 (20030217)
theorem rev_gen_00331 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030217 = true := by decide +kernel

-- MCR-00332 | LO 3464/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20030203)
theorem rev_gen_00332 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030203 = true := by decide +kernel

-- MCR-00333 | LO 3463/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20030203)
theorem rev_gen_00333 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030203 = true := by decide +kernel

-- MCR-00334 | LO 3462/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20021224)
theorem rev_gen_00334 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20021224 = true := by decide +kernel

-- MCR-00335 | LO 3460/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20021220)
theorem rev_gen_00335 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20021220 = true := by decide +kernel

-- MCR-00336 | LO 3455/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20021220)
theorem rev_gen_00336 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20021220 = true := by decide +kernel

-- MCR-00337 | LO 3452/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20021218)
theorem rev_gen_00337 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20021218 = true := by decide +kernel

-- MCR-00338 | LO 3452/2002 | Remissão à norma revogada LO 2463/1991
def rem_norma_rev_00338_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00338 : BrLaw.avaliar rem_norma_rev_00338_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00339 | LO 3461/2002 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00339_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00339 : BrLaw.avaliar rem_norma_rev_00339_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00340 | LO 3447/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20021213)
theorem rev_gen_00340 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20021213 = true := by decide +kernel

-- MCR-00341 | LO 3445/2002 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00341_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00341 : BrLaw.avaliar rem_norma_rev_00341_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00342 | LO 3443/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20021017)
theorem rev_gen_00342 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20021017 = true := by decide +kernel

-- MCR-00343 | LO 3441/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20021003)
theorem rev_gen_00343 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20021003 = true := by decide +kernel

-- MCR-00344 | LO 3440/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20021003)
theorem rev_gen_00344 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20021003 = true := by decide +kernel

-- MCR-00345 | LO 3439/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20021003)
theorem rev_gen_00345 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20021003 = true := by decide +kernel

-- MCR-00346 | LO 3438/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020925)
theorem rev_gen_00346 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020925 = true := by decide +kernel

-- MCR-00347 | LO 3436/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020911)
theorem rev_gen_00347 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020911 = true := by decide +kernel

-- MCR-00348 | LO 3429/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020906)
theorem rev_gen_00348 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020906 = true := by decide +kernel

-- MCR-00349 | LO 3427/2002 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00349_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00349 : BrLaw.avaliar rem_norma_rev_00349_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00350 | LO 3425/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020822)
theorem rev_gen_00350 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020822 = true := by decide +kernel

-- MCR-00351 | LO 3424/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020716)
theorem rev_gen_00351 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020716 = true := by decide +kernel

-- MCR-00352 | LO 3423/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020716)
theorem rev_gen_00352 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020716 = true := by decide +kernel

-- MCR-00353 | LO 3421/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020716)
theorem rev_gen_00353 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020716 = true := by decide +kernel

-- MCR-00354 | LO 3419/2002 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00354_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00354 : BrLaw.avaliar rem_norma_rev_00354_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00355 | LO 3418/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020711)
theorem rev_gen_00355 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020711 = true := by decide +kernel

-- MCR-00356 | LO 3416/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020704)
theorem rev_gen_00356 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020704 = true := by decide +kernel

-- MCR-00357 | LO 3413/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020701)
theorem rev_gen_00357 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020701 = true := by decide +kernel

-- MCR-00358 | LO 3412/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020628)
theorem rev_gen_00358 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020628 = true := by decide +kernel

-- MCR-00359 | LO 3406/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020611)
theorem rev_gen_00359 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020611 = true := by decide +kernel

-- MCR-00360 | LO 3405/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020610)
theorem rev_gen_00360 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020610 = true := by decide +kernel

-- MCR-00361 | LO 3404/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020610)
theorem rev_gen_00361 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020610 = true := by decide +kernel

-- MCR-00362 | LO 3402/2002 | Palavra repetida: "do do"
theorem rep_00362 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00363 | LO 3399/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020522)
theorem rev_gen_00363 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020522 = true := by decide +kernel

-- MCR-00364 | LO 3397/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020522)
theorem rev_gen_00364 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020522 = true := by decide +kernel

-- MCR-00365 | LO 3396/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020520)
theorem rev_gen_00365 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020520 = true := by decide +kernel

-- MCR-00366 | LO 3394/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020517)
theorem rev_gen_00366 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020517 = true := by decide +kernel

-- MCR-00367 | LO 3392/2002 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00367_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00367 : BrLaw.avaliar rem_norma_rev_00367_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00368 | LO 3389/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020419)
theorem rev_gen_00368 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020419 = true := by decide +kernel

-- MCR-00369 | LO 3385/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020401)
theorem rev_gen_00369 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020401 = true := by decide +kernel

-- MCR-00370 | LO 3384/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020401)
theorem rev_gen_00370 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020401 = true := by decide +kernel

-- MCR-00371 | LO 3382/2002 | Cláusula genérica de revogação vedada após LC 107/2001 (20020302)
theorem rev_gen_00371 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020302 = true := by decide +kernel

-- MCR-00372 | LO 3376/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20020114)
theorem rev_gen_00372 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20020114 = true := by decide +kernel

-- MCR-00373 | LO 3375/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20011221)
theorem rev_gen_00373 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20011221 = true := by decide +kernel

-- MCR-00374 | LO 3372/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20011221)
theorem rev_gen_00374 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20011221 = true := by decide +kernel

-- MCR-00375 | LO 3372/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00375_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00375 : BrLaw.avaliar rem_norma_rev_00375_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00376 | LO 3371/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20011221)
theorem rev_gen_00376 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20011221 = true := by decide +kernel

-- MCR-00377 | LO 3370/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20011220)
theorem rev_gen_00377 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20011220 = true := by decide +kernel

-- MCR-00378 | LO 3370/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00378_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00378 : BrLaw.avaliar rem_norma_rev_00378_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00379 | LO 3369/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20011220)
theorem rev_gen_00379 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20011220 = true := by decide +kernel

-- MCR-00380 | LO 3368/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20011220)
theorem rev_gen_00380 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20011220 = true := by decide +kernel

-- MCR-00381 | LO 3366/2001 | Palavra repetida: "ssbs ssbs"
theorem rep_00381 : BrLaw.Texto.palavrasRepetidas ["ssbs", "ssbs"] = [0] := by decide +kernel

-- MCR-00382 | LO 3366/2001 | Palavra repetida: "ojos ojos"
theorem rep_00382 : BrLaw.Texto.palavrasRepetidas ["ojos", "ojos"] = [0] := by decide +kernel

-- MCR-00383 | LO 3366/2001 | Palavra repetida: "do do"
theorem rep_00383 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00384 | LO 3359/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20011213)
theorem rev_gen_00384 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20011213 = true := by decide +kernel

-- MCR-00385 | LO 3359/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00385_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00385 : BrLaw.avaliar rem_norma_rev_00385_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00386 | LO 3358/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20011213)
theorem rev_gen_00386 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20011213 = true := by decide +kernel

-- MCR-00387 | LO 3358/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00387_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00387 : BrLaw.avaliar rem_norma_rev_00387_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00388 | LO 3352/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20011122)
theorem rev_gen_00388 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20011122 = true := by decide +kernel

-- MCR-00389 | LO 3351/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20011109)
theorem rev_gen_00389 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20011109 = true := by decide +kernel

-- MCR-00390 | LO 3350/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20011109)
theorem rev_gen_00390 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20011109 = true := by decide +kernel

-- MCR-00391 | LO 3348/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20011029)
theorem rev_gen_00391 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20011029 = true := by decide +kernel

-- MCR-00392 | LO 3347/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20011026)
theorem rev_gen_00392 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20011026 = true := by decide +kernel

-- MCR-00393 | LO 3344/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010927)
theorem rev_gen_00393 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010927 = true := by decide +kernel

-- MCR-00394 | LO 3343/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010927)
theorem rev_gen_00394 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010927 = true := by decide +kernel

-- MCR-00395 | LO 3342/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010927)
theorem rev_gen_00395 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010927 = true := by decide +kernel

-- MCR-00396 | LO 3341/2001 | Remissão à norma revogada LO 3025/1996
def rem_norma_rev_00396_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00396 : BrLaw.avaliar rem_norma_rev_00396_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00397 | LO 3340/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010906)
theorem rev_gen_00397 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010906 = true := by decide +kernel

-- MCR-00398 | LO 3340/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00398_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00398 : BrLaw.avaliar rem_norma_rev_00398_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00399 | LO 3339/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010906)
theorem rev_gen_00399 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010906 = true := by decide +kernel

-- MCR-00400 | LO 3338/2001 | Cláusula genérica de revogação vedada após LC 107/2001 (20010906)
theorem rev_gen_00400 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20010906 = true := by decide +kernel

end BrLaw.Achados.Mcr005
