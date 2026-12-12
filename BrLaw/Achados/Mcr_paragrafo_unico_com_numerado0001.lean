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

-- LO 4819/2015 | nao_verificada | Art. 38 declara Parágrafo único e parágrafo numerado (LC 95/1998, art. 10, II)
def par_conf_8c712d83413b9f9f_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_conflitante", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2015-11-24;4819", sourceId := 1897, snapshot := "txt/1897.txt", sha256 := "62acbd763d7a6d027027be954021001f7f8c91273a9bf894f9129d66f2807d8d", trechoExato := "Art. 38 - O município poderá fazer a coleta dos resíduos da", inicio := 47101, fim := 47160, linhaInicio := 677, linhaFim := 677, ponteiroJson := "" }, { papel := "paragrafo_unico", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2015-11-24;4819", sourceId := 1897, snapshot := "txt/1897.txt", sha256 := "62acbd763d7a6d027027be954021001f7f8c91273a9bf894f9129d66f2807d8d", trechoExato := "Parágrafo Único - A coleta dos resíduos mencionados no caput", inicio := 47841, fim := 47901, linhaInicio := 690, linhaFim := 690, ponteiroJson := "" }, { papel := "paragrafo_numerado", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2015-11-24;4819", sourceId := 1897, snapshot := "txt/1897.txt", sha256 := "62acbd763d7a6d027027be954021001f7f8c91273a9bf894f9129d66f2807d8d", trechoExato := "§ 1° - A coleta dos resíduos mencionados no caput deste artigo será", inicio := 47341, fim := 47408, linhaInicio := 681, linhaFim := 681, ponteiroJson := "" }, { papel := "paragrafo_numerado", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2015-11-24;4819", sourceId := 1897, snapshot := "txt/1897.txt", sha256 := "62acbd763d7a6d027027be954021001f7f8c91273a9bf894f9129d66f2807d8d", trechoExato := "§ 2° - Os beneficiados deste programa deverão cumprir as seguintes", inicio := 47590, fim := 47656, linhaInicio := 685, linhaFim := 685, ponteiroJson := "" }]
theorem par_conf_8c712d83413b9f9f : BrLaw.Evidencia.RegraSobreDadosExtraidos par_conf_8c712d83413b9f9f_evidencias (BrLaw.Regras.conflitoParagrafoUnico [1, 101, 200] = true) := by decide +kernel

end BrLaw.Achados.Mcr
