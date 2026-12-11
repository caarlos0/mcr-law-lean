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

-- MCR-00401 | ELO 8/2004 | Art. 15 declara Parágrafo único e parágrafo numerado (LC 95/1998, art. 10, II)
theorem par_conf_00401 : BrLaw.Regras.conflitoParagrafoUnico [1, 200] = true := by decide +kernel

end BrLaw.Achados.Mcr006
