import BrLaw.Model
import BrLaw.Texto
import BrLaw.Historico

/-!
# BrLaw.Achados.Mcr003

Arquivo gerado automaticamente por `scripts/gen_lean.py`.
Cada achado possui um teorema verificado pelo kernel (`decide +kernel`).
-/
namespace BrLaw.Achados.Mcr003

-- MCR-00161 | LO 3544/2004 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00161_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00161 : BrLaw.avaliar rem_norma_rev_00161_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00162 | LO 3530/2004 | Palavra repetida: "do do"
theorem rep_00162 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00163 | LO 3520/2003 | Remissão à norma revogada LO 3216/1999
def rem_norma_rev_00163_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00163 : BrLaw.avaliar rem_norma_rev_00163_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00164 | LO 3520/2003 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00164_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00164 : BrLaw.avaliar rem_norma_rev_00164_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00165 | LO 3494/2003 | Artigo duplicado: Art. 12
theorem dup_00165 : (BrLaw.duplicados [300, 515, 1200, 615, 701, 815, 900, 1000, 1100, 1200, 1200, 1400, 1600, 1700, 1800, 1900, 2100, 2300, 2500, 3015, 3100, 3200, 3300, 3400, 3900, 4100, 4300, 4400, 4500]).contains 1200 = true := by decide +kernel

-- MCR-00166 | LO 3494/2003 | Palavra repetida: "de de"
theorem rep_00166 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00167 | LO 3476/2003 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00167_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00167 : BrLaw.avaliar rem_norma_rev_00167_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00168 | LO 3473/2003 | Remissão à norma revogada LO 3439/2002
def rem_norma_rev_00168_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00168 : BrLaw.avaliar rem_norma_rev_00168_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00169 | LO 3473/2003 | Remissão à norma revogada LO 3439/2002
def rem_norma_rev_00169_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00169 : BrLaw.avaliar rem_norma_rev_00169_alvo ⟨1, 200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00170 | LO 3452/2002 | Remissão à norma revogada LO 2463/1991
def rem_norma_rev_00170_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00170 : BrLaw.avaliar rem_norma_rev_00170_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00171 | LO 3461/2002 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00171_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00171 : BrLaw.avaliar rem_norma_rev_00171_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00172 | LO 3445/2002 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00172_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00172 : BrLaw.avaliar rem_norma_rev_00172_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00173 | LO 3427/2002 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00173_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00173 : BrLaw.avaliar rem_norma_rev_00173_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00174 | LO 3419/2002 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00174_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00174 : BrLaw.avaliar rem_norma_rev_00174_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00175 | LO 3402/2002 | Palavra repetida: "do do"
theorem rep_00175 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00176 | LO 3392/2002 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00176_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00176 : BrLaw.avaliar rem_norma_rev_00176_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00177 | LO 3372/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00177_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00177 : BrLaw.avaliar rem_norma_rev_00177_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00178 | LO 3370/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00178_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00178 : BrLaw.avaliar rem_norma_rev_00178_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00179 | LO 3366/2001 | Palavra repetida: "ssbs ssbs"
theorem rep_00179 : BrLaw.Texto.palavrasRepetidas ["ssbs", "ssbs"] = [0] := by decide +kernel

-- MCR-00180 | LO 3366/2001 | Palavra repetida: "ojos ojos"
theorem rep_00180 : BrLaw.Texto.palavrasRepetidas ["ojos", "ojos"] = [0] := by decide +kernel

-- MCR-00181 | LO 3366/2001 | Palavra repetida: "do do"
theorem rep_00181 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00182 | LO 3359/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00182_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00182 : BrLaw.avaliar rem_norma_rev_00182_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00183 | LO 3358/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00183_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00183 : BrLaw.avaliar rem_norma_rev_00183_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00184 | LO 3341/2001 | Remissão à norma revogada LO 3025/1996
def rem_norma_rev_00184_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00184 : BrLaw.avaliar rem_norma_rev_00184_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00185 | LO 3340/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00185_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00185 : BrLaw.avaliar rem_norma_rev_00185_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00186 | LO 3338/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00186_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00186 : BrLaw.avaliar rem_norma_rev_00186_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00187 | LO 3332/2001 | Palavra repetida: "do do"
theorem rep_00187 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00188 | LO 3321/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00188_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00188 : BrLaw.avaliar rem_norma_rev_00188_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00189 | LO 3316/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00189_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00189 : BrLaw.avaliar rem_norma_rev_00189_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00190 | LO 3315/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00190_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00190 : BrLaw.avaliar rem_norma_rev_00190_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00191 | LO 3314/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00191_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00191 : BrLaw.avaliar rem_norma_rev_00191_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00192 | LO 3313/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00192_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00192 : BrLaw.avaliar rem_norma_rev_00192_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00193 | LO 3312/2001 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00193_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00193 : BrLaw.avaliar rem_norma_rev_00193_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00194 | LO 3263/2000 | Palavra repetida: "do do"
theorem rep_00194 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00195 | LO 3253/2000 | Artigo duplicado: Art. 3
theorem dup_00195 : (BrLaw.duplicados [100, 200, 300, 300]).contains 300 = true := by decide +kernel

-- MCR-00196 | LO 3223/1999 | Remissão à norma revogada LO 3577/2004
def rem_norma_rev_00196_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00196 : BrLaw.avaliar rem_norma_rev_00196_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00197 | LO 3215/1999 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00197_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00197 : BrLaw.avaliar rem_norma_rev_00197_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00198 | LO 3197/1999 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00198_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00198 : BrLaw.avaliar rem_norma_rev_00198_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00199 | LO 3183/1998 | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_00199_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00199 : BrLaw.avaliar rem_norma_rev_00199_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00200 | LO 3174/1998 | Remissão à norma revogada LO 3088/1997
def rem_norma_rev_00200_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00200 : BrLaw.avaliar rem_norma_rev_00200_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00201 | LO 3174/1998 | Remissão à norma revogada LO 3088/1997
def rem_norma_rev_00201_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00201 : BrLaw.avaliar rem_norma_rev_00201_alvo ⟨1, 300, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00202 | LO 3131/1997 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00202_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00202 : BrLaw.avaliar rem_norma_rev_00202_alvo ⟨1, 200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00203 | LO 3121/1997 | Palavra repetida: "do do"
theorem rep_00203 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00204 | LO 3120/1997 | Palavra repetida: "do do"
theorem rep_00204 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00205 | LO 3111/1997 | Remissão à norma revogada LO 2981/1995
def rem_norma_rev_00205_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00205 : BrLaw.avaliar rem_norma_rev_00205_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00206 | LO 3107/1997 | Palavra repetida: "do do"
theorem rep_00206 : BrLaw.Texto.palavrasRepetidas ["do", "do"] = [0] := by decide +kernel

-- MCR-00207 | LO 3101/1997 | Remissão à norma revogada LO 2463/1991
def rem_norma_rev_00207_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00207 : BrLaw.avaliar rem_norma_rev_00207_alvo ⟨1, 800, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00208 | LO 3075/1996 | Remissão à norma revogada LO 2981/1995
def rem_norma_rev_00208_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00208 : BrLaw.avaliar rem_norma_rev_00208_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00209 | LO 3063/1996 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00209_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00209 : BrLaw.avaliar rem_norma_rev_00209_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00210 | LO 3056/1996 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00210_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00210 : BrLaw.avaliar rem_norma_rev_00210_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00211 | LO 3051/1996 | Remissão à norma revogada LO 2621/1992
def rem_norma_rev_00211_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00211 : BrLaw.avaliar rem_norma_rev_00211_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00212 | LO 3040/1996 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00212_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00212 : BrLaw.avaliar rem_norma_rev_00212_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00213 | LO 2999/1995 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00213_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00213 : BrLaw.avaliar rem_norma_rev_00213_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00214 | LO 2939/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00214_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00214 : BrLaw.avaliar rem_norma_rev_00214_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00215 | LO 2937/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00215_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00215 : BrLaw.avaliar rem_norma_rev_00215_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00216 | LO 2934/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00216_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00216 : BrLaw.avaliar rem_norma_rev_00216_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00217 | LO 2931/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00217_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00217 : BrLaw.avaliar rem_norma_rev_00217_alvo ⟨1, 3900, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00218 | LO 2922/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00218_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00218 : BrLaw.avaliar rem_norma_rev_00218_alvo ⟨1, 3800, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00219 | LO 2921/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00219_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00219 : BrLaw.avaliar rem_norma_rev_00219_alvo ⟨1, 3900, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00220 | LO 2917/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00220_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00220 : BrLaw.avaliar rem_norma_rev_00220_alvo ⟨1, 3800, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00221 | LO 2915/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00221_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00221 : BrLaw.avaliar rem_norma_rev_00221_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00222 | LO 2907/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00222_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00222 : BrLaw.avaliar rem_norma_rev_00222_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00223 | LO 2891/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00223_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00223 : BrLaw.avaliar rem_norma_rev_00223_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00224 | LO 2882/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00224_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00224 : BrLaw.avaliar rem_norma_rev_00224_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00225 | LO 2868/1994 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00225_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00225 : BrLaw.avaliar rem_norma_rev_00225_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00226 | LO 2859/1993 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00226_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00226 : BrLaw.avaliar rem_norma_rev_00226_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00227 | LO 2851/1993 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00227_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00227 : BrLaw.avaliar rem_norma_rev_00227_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00228 | LO 2851/1993 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00228_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00228 : BrLaw.avaliar rem_norma_rev_00228_alvo ⟨1, 4200, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00229 | LO 2808/1993 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00229_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00229 : BrLaw.avaliar rem_norma_rev_00229_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00230 | LO 2796/1993 | Remissão à norma revogada LO 1358/1980
def rem_norma_rev_00230_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00230 : BrLaw.avaliar rem_norma_rev_00230_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00231 | LO 2795/1993 | Artigo duplicado: Art. 40
theorem dup_00231 : (BrLaw.duplicados [4000, 9900, 4000]).contains 4000 = true := by decide +kernel

-- MCR-00232 | LO 2770/1992 | Palavra repetida: "em em"
theorem rep_00232 : BrLaw.Texto.palavrasRepetidas ["em", "em"] = [0] := by decide +kernel

-- MCR-00233 | LO 2736/1992 | Palavra repetida: "de de"
theorem rep_00233 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00234 | LO 2730/1992 | Artigo duplicado: Art. 48
theorem dup_00234 : (BrLaw.duplicados [4800, 4800]).contains 4800 = true := by decide +kernel

-- MCR-00235 | LO 2716/1992 | Palavra repetida: "da da"
theorem rep_00235 : BrLaw.Texto.palavrasRepetidas ["da", "da"] = [0] := by decide +kernel

-- MCR-00236 | LO 2698/1992 | Palavra repetida: "de de"
theorem rep_00236 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00237 | LO 2671/1992 | Palavra repetida: "de de"
theorem rep_00237 : BrLaw.Texto.palavrasRepetidas ["de", "de"] = [0] := by decide +kernel

-- MCR-00238 | LO 2667/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00238_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00238 : BrLaw.avaliar rem_norma_rev_00238_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00239 | LO 2663/1992 | Palavra repetida: "em em"
theorem rep_00239 : BrLaw.Texto.palavrasRepetidas ["em", "em"] = [0] := by decide +kernel

-- MCR-00240 | LO 2661/1992 | Remissão à norma revogada LO 1494/1984
def rem_norma_rev_00240_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00240 : BrLaw.avaliar rem_norma_rev_00240_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

end BrLaw.Achados.Mcr003
