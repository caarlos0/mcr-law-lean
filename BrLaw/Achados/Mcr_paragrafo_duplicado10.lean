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

-- LO 5103/2018 | nao_verificada | Parágrafo duplicado em Art. 8: § 1º, § 2º
def par_dup_a0ec4227b1ef20eb_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "paragrafo_duplicado_1", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2018-12-21;5103", sourceId := 9662, snapshot := "txt/9662.txt", sha256 := "d7e1d4cb0a672ad7df5dcc78f4820b9584551218eaa779e141206a5de8057b84", trechoExato := "§ 1° A receita será realizada mediante arrecadação de rendas e", inicio := 12219, fim := 12281, linhaInicio := 286, linhaFim := 286, ponteiroJson := "" }, { papel := "paragrafo_duplicado_2", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2018-12-21;5103", sourceId := 9662, snapshot := "txt/9662.txt", sha256 := "d7e1d4cb0a672ad7df5dcc78f4820b9584551218eaa779e141206a5de8057b84", trechoExato := "§ 1° A utilização dos recursos da Reserva de Contingência será feita por ato", inicio := 13960, fim := 14036, linhaInicio := 329, linhaFim := 329, ponteiroJson := "" }]
theorem par_dup_a0ec4227b1ef20eb : BrLaw.Evidencia.RegraSobreDadosExtraidos par_dup_a0ec4227b1ef20eb_evidencias (BrLaw.todosDuplicados [100, 200, 100, 200, 300] [100, 200] = true) := by decide +kernel

end BrLaw.Achados.Mcr
