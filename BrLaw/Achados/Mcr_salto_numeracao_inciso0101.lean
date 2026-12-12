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

-- LO 5072/2018 | nao_verificada | Salto na numeração de incisos em Art. 2: I seguido de III
def salto_inc_2f567152d8b883b4_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "inciso_anterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2018-09-20;5072", sourceId := 9546, snapshot := "txt/9546.txt", sha256 := "ded236c7eb97b899da935e9f360c7bba8b78bb7a991c7f13d1fefbeb3776ea73", trechoExato := "I - a proteção social, que visa à garantia da vida, à redução de danos e à", inicio := 757, fim := 831, linhaInicio := 18, linhaFim := 18, ponteiroJson := "" }, { papel := "inciso_posterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2018-09-20;5072", sourceId := 9546, snapshot := "txt/9546.txt", sha256 := "ded236c7eb97b899da935e9f360c7bba8b78bb7a991c7f13d1fefbeb3776ea73", trechoExato := "III - a defesa de direitos, que visa a garantir o pleno acesso aos direitos no", inicio := 1365, fim := 1443, linhaInicio := 29, linhaFim := 29, ponteiroJson := "" }]
theorem salto_inc_2f567152d8b883b4 : BrLaw.Evidencia.RegraSobreDadosExtraidos salto_inc_2f567152d8b883b4_evidencias ((BrLaw.saltos [100, 300, 400, 500, 600]).contains (100, 300) = true) := by decide +kernel

end BrLaw.Achados.Mcr
