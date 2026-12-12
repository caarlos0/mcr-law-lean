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

-- ELO 8/2004 | nao_verificada | Art. 15 declara Parágrafo único e parágrafo numerado (LC 95/1998, art. 10, II)
def par_conf_56a92d47403aa682_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_conflitante", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:emenda.lei.organica:2004-06-14;8", sourceId := 15506, snapshot := "txt/15506.txt", sha256 := "68eab09523a891d46749e0a5f46e7d3dc8f8daf6633dcb8d9a83b4ddaf50059b", trechoExato := "Art. 15..", inicio := 2431, fim := 2440, linhaInicio := 58, linhaFim := 58, ponteiroJson := "" }, { papel := "paragrafo_unico", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:emenda.lei.organica:2004-06-14;8", sourceId := 15506, snapshot := "txt/15506.txt", sha256 := "68eab09523a891d46749e0a5f46e7d3dc8f8daf6633dcb8d9a83b4ddaf50059b", trechoExato := "parágrafo único.", inicio := 6313, fim := 6329, linhaInicio := 130, linhaFim := 130, ponteiroJson := "" }, { papel := "paragrafo_numerado", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:emenda.lei.organica:2004-06-14;8", sourceId := 15506, snapshot := "txt/15506.txt", sha256 := "68eab09523a891d46749e0a5f46e7d3dc8f8daf6633dcb8d9a83b4ddaf50059b", trechoExato := "§ 2° - Quando o parecer do Tribunal de Contas do Estado for contrário", inicio := 3121, fim := 3190, linhaInicio := 73, linhaFim := 73, ponteiroJson := "" }]
theorem par_conf_56a92d47403aa682 : BrLaw.Evidencia.RegraSobreDadosExtraidos par_conf_56a92d47403aa682_evidencias (BrLaw.Regras.conflitoParagrafoUnico [1, 200] = true) := by decide +kernel

end BrLaw.Achados.Mcr
