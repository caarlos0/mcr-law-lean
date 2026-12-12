import BrLaw.Evidencia.Base
import BrLaw.Evidencia.Valores

/-!
# BrLaw.Achados.Mcr

Arquivo gerado automaticamente por `scripts/gen_lean.py`.
Cada achado gera uma proposição para checagem pelo kernel (`decide +kernel`),
distinguindo decodificação verificada no kernel (testemunhas em `BrLaw.Evidencia`) de
regras sobre dados extraídos sem prova da extração (`RegraSobreDadosExtraidos`).
-/
namespace BrLaw.Achados.Mcr

-- LO 2157/1989 | verificada_no_kernel | Data inexistente: 31/11/1989
def data_imp_96df5c871d7ff8a4_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "data_citada", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1989-11-30;2157", sourceId := 12952, snapshot := "txt/12952.txt", sha256 := "ece34b8a1f07fc07c98a832c16310745df4607b73d51728624e18c6ff6f3a201", trechoExato := "31 de novembro de 1989", inicio := 5651, fim := 5673, linhaInicio := 145, linhaFim := 145, ponteiroJson := "" }
theorem data_imp_96df5c871d7ff8a4 : BrLaw.Evidencia.DataExtraidaConfere data_imp_96df5c871d7ff8a4_evidencia 31 11 1989 := by decide +kernel

end BrLaw.Achados.Mcr
