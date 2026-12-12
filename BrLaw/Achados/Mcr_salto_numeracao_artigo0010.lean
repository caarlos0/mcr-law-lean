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

-- LO 5656/2025 | nao_verificada | Salto na numeração de artigos: Art. 2 seguido de Art. 4
def salto_art_0925439edfd886c5_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_anterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2025-12-16;5656", sourceId := 11593, snapshot := "txt/11593.txt", sha256 := "9f3c5757db6a0e7cbfda22ec7bee717ded14802252772fae01ecae856f9a9f1b", trechoExato := "Art. 2º A concessão administrativa de uso deverá ser formalizada mediante", inicio := 1166, fim := 1239, linhaInicio := 30, linhaFim := 30, ponteiroJson := "" }, { papel := "artigo_posterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2025-12-16;5656", sourceId := 11593, snapshot := "txt/11593.txt", sha256 := "9f3c5757db6a0e7cbfda22ec7bee717ded14802252772fae01ecae856f9a9f1b", trechoExato := "Art. 4º Esta lei entra em vigor na data de sua publicação.", inicio := 1527, fim := 1585, linhaInicio := 38, linhaFim := 38, ponteiroJson := "" }]
theorem salto_art_0925439edfd886c5 : BrLaw.Evidencia.RegraSobreDadosExtraidos salto_art_0925439edfd886c5_evidencias ((BrLaw.saltos [100, 200, 400]).contains (200, 400) = true) := by decide +kernel

-- LO 5187/2020 | nao_verificada | Salto na numeração de artigos: Art. 5 seguido de Art. 7
def salto_art_229f30ba549daeba_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_anterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-07-24;5187", sourceId := 10080, snapshot := "txt/10080.txt", sha256 := "766b48cb076787a0e1503b4496e5379846b6398ec0b8321bedea5fcc8bbed545", trechoExato := "Art. 5° O SAAE deverá dar ampla publicidade, através de mensagem em", inicio := 5180, fim := 5247, linhaInicio := 94, linhaFim := 94, ponteiroJson := "" }, { papel := "artigo_posterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-07-24;5187", sourceId := 10080, snapshot := "txt/10080.txt", sha256 := "766b48cb076787a0e1503b4496e5379846b6398ec0b8321bedea5fcc8bbed545", trechoExato := "Art. 7° As despesas decorrentes da execução desta Lei correrão por conta das", inicio := 5653, fim := 5729, linhaInicio := 105, linhaFim := 105, ponteiroJson := "" }]
theorem salto_art_229f30ba549daeba : BrLaw.Evidencia.RegraSobreDadosExtraidos salto_art_229f30ba549daeba_evidencias ((BrLaw.saltos [100, 200, 300, 400, 500, 700, 800]).contains (500, 700) = true) := by decide +kernel

-- LO 4953/2017 | nao_verificada | Salto na numeração de artigos: Art. 4 seguido de Art. 7
def salto_art_a73e36fc766824b7_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_anterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2017-07-10;4953", sourceId := 9126, snapshot := "txt/9126.txt", sha256 := "c3dd1e0211ce5cac6eb2111bc5fe5889424b917e495dc945d3d5a37bed2fc6de", trechoExato := "Art. 4°  . As áreas urbanas com possibilidade de integração ao", inicio := 3328, fim := 3390, linhaInicio := 50, linhaFim := 50, ponteiroJson := "" }, { papel := "artigo_posterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2017-07-10;4953", sourceId := 9126, snapshot := "txt/9126.txt", sha256 := "c3dd1e0211ce5cac6eb2111bc5fe5889424b917e495dc945d3d5a37bed2fc6de", trechoExato := "Art. 7°  . O excedente de produção das hortas poderá ser", inicio := 5166, fim := 5222, linhaInicio := 74, linhaFim := 74, ponteiroJson := "" }]
theorem salto_art_a73e36fc766824b7 : BrLaw.Evidencia.RegraSobreDadosExtraidos salto_art_a73e36fc766824b7_evidencias ((BrLaw.saltos [100, 200, 400, 700]).contains (400, 700) = true) := by decide +kernel

end BrLaw.Achados.Mcr
