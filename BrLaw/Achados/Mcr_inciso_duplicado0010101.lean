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

-- LO 4980/2017 | nao_verificada | Inciso duplicado em Art. 1: IV
def inc_dup_c8b733b4d324293e_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "inciso_duplicado_1", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2017-10-02;4980", sourceId := 9169, snapshot := "txt/9169.txt", sha256 := "24fd393a6a5d06d2ac9141ebbda30ec0fcc70f32c556d2d456b7964d95f80714", trechoExato := "IV - nome e número do registro no referido conselho dos demais profissionais", inicio := 1094, fim := 1170, linhaInicio := 23, linhaFim := 23, ponteiroJson := "" }, { papel := "inciso_duplicado_2", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2017-10-02;4980", sourceId := 9169, snapshot := "txt/9169.txt", sha256 := "24fd393a6a5d06d2ac9141ebbda30ec0fcc70f32c556d2d456b7964d95f80714", trechoExato := "IV — horário de início e término do plantão de cada profissional.", inicio := 1525, fim := 1590, linhaInicio := 30, linhaFim := 30, ponteiroJson := "" }]
theorem inc_dup_c8b733b4d324293e : BrLaw.Evidencia.RegraSobreDadosExtraidos inc_dup_c8b733b4d324293e_evidencias (BrLaw.todosDuplicados [400, 400] [400] = true) := by decide +kernel

end BrLaw.Achados.Mcr
