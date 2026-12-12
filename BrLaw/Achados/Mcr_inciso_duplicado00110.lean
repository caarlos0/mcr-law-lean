import BrLaw.Evidencia.Base
import BrLaw.Evidencia.Estrutura

/-!
# BrLaw.Achados.Mcr

Arquivo gerado automaticamente por `scripts/gen_lean.py`.
Cada achado gera uma proposição para checagem pelo kernel (`decide +kernel`),
distinguindo decodificação verificada no kernel (testemunhas em `BrLaw.Evidencia`) de
regras sobre dados extraídos sem prova da extração (`RegraSobreDadosExtraidos`).
-/
namespace BrLaw.Achados.Mcr

-- LO 5072/2018 | verificada_no_kernel | Inciso duplicado em Art. 18, § 1º: V
def inc_dup_b61b2d0da497fdab_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2018-09-20;5072", sourceId := 9546, snapshot := "txt/9546.txt", sha256 := "ded236c7eb97b899da935e9f360c7bba8b78bb7a991c7f13d1fefbeb3776ea73", trechoExato := "V - ações estratégicas para sua implementação;\nV - metas estabelecidas;", inicio := 24536, fim := 24607, linhaInicio := 448, linhaFim := 449, ponteiroJson := "" }
theorem inc_dup_b61b2d0da497fdab : BrLaw.Evidencia.DuplicadoExtraidoConfere inc_dup_b61b2d0da497fdab_evidencia .inciso [500] := by decide +kernel

end BrLaw.Achados.Mcr
