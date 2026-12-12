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

-- LO 4822/2015 | nao_verificada | Salto na numeração de artigos: Art. 6 seguido de Art. 10
def salto_art_6c060d7bff02156f_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_anterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2015-12-16;4822", sourceId := 1909, snapshot := "txt/1909.txt", sha256 := "40b200b51d5b088ce27a53f372840f292a7944748a32dc2be35bc69e95679059", trechoExato := "Art. 6.° Para quitação ou parcelamento de débitos já ajuizados, deverá o in-", inicio := 7584, fim := 7660, linhaInicio := 117, linhaFim := 117, ponteiroJson := "" }, { papel := "artigo_posterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2015-12-16;4822", sourceId := 1909, snapshot := "txt/1909.txt", sha256 := "40b200b51d5b088ce27a53f372840f292a7944748a32dc2be35bc69e95679059", trechoExato := "Art. 10 O não pagamento de 06 (seis) prestações, consecutivas ou não, ou", inicio := 11251, fim := 11323, linhaInicio := 161, linhaFim := 161, ponteiroJson := "" }]
theorem salto_art_6c060d7bff02156f : BrLaw.Evidencia.RegraSobreDadosExtraidos salto_art_6c060d7bff02156f_evidencias ((BrLaw.saltos [100, 200, 300, 400, 500, 600, 1000, 1100, 1200, 1300, 1400, 1500]).contains (600, 1000) = true) := by decide +kernel

end BrLaw.Achados.Mcr
