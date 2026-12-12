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

-- LC 97/2015 | nao_verificada | Parágrafo duplicado em Art. 26: § 4º
def par_dup_9677ca7158bec00f_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "paragrafo_duplicado_1", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2015-06-11;97", sourceId := 1837, snapshot := "txt/1837.txt", sha256 := "c6b794beae68458beccd269c18ea87cf534a965ae29adf3f31ab8d2ff0373f4f", trechoExato := "§ 4° - (...)", inicio := 11057, fim := 11069, linhaInicio := 240, linhaFim := 240, ponteiroJson := "" }, { papel := "paragrafo_duplicado_2", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2015-06-11;97", sourceId := 1837, snapshot := "txt/1837.txt", sha256 := "c6b794beae68458beccd269c18ea87cf534a965ae29adf3f31ab8d2ff0373f4f", trechoExato := "§ 4° - Para os lotes pertencentes aos loteamentos aprovados até", inicio := 11233, fim := 11296, linhaInicio := 247, linhaFim := 247, ponteiroJson := "" }]
theorem par_dup_9677ca7158bec00f : BrLaw.Evidencia.RegraSobreDadosExtraidos par_dup_9677ca7158bec00f_evidencias (BrLaw.todosDuplicados [400, 400] [400] = true) := by decide +kernel

end BrLaw.Achados.Mcr
