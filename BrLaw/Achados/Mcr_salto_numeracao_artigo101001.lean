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

-- LO 4819/2015 | nao_verificada | Salto na numeração de artigos: Art. 7 seguido de Art. 10
def salto_art_396e321d2ceb64c6_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_anterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2015-11-24;4819", sourceId := 1897, snapshot := "txt/1897.txt", sha256 := "62acbd763d7a6d027027be954021001f7f8c91273a9bf894f9129d66f2807d8d", trechoExato := "Art. 7° - São instrumentos da Política Municipal de Residuos Sólidos:", inicio := 11524, fim := 11593, linhaInicio := 166, linhaFim := 166, ponteiroJson := "" }, { papel := "artigo_posterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2015-11-24;4819", sourceId := 1897, snapshot := "txt/1897.txt", sha256 := "62acbd763d7a6d027027be954021001f7f8c91273a9bf894f9129d66f2807d8d", trechoExato := "Art.  10  - Observadas as diretrizes e demais determinações", inicio := 13969, fim := 14028, linhaInicio := 201, linhaFim := 201, ponteiroJson := "" }]
theorem salto_art_396e321d2ceb64c6 : BrLaw.Evidencia.RegraSobreDadosExtraidos salto_art_396e321d2ceb64c6_evidencias ((BrLaw.saltos [100, 200, 300, 500, 600, 700, 1000, 1300, 1400, 1500, 1600, 1800, 2300, 2400, 2500, 2600, 2700, 2800, 2900, 3200, 3300, 3700, 3800, 4400, 4500, 4600, 4700, 5000]).contains (700, 1000) = true) := by decide +kernel

-- LO 5551/2024 | nao_verificada | Salto na numeração de artigos: Art. 33 seguido de Art. 36
def salto_art_7c3a025dec276ad4_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_anterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2024-12-18;5551", sourceId := 11296, snapshot := "txt/11296.txt", sha256 := "d68a22b6f0a0b2cd1d834ec2c4f62c764aa284b638b3d668fa1d282f184aef41", trechoExato := "Art. 33. A Família Acolhedora que tenha recebido o subsídio financeiro e não", inicio := 18960, fim := 19036, linhaInicio := 336, linhaFim := 336, ponteiroJson := "" }, { papel := "artigo_posterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2024-12-18;5551", sourceId := 11296, snapshot := "txt/11296.txt", sha256 := "d68a22b6f0a0b2cd1d834ec2c4f62c764aa284b638b3d668fa1d282f184aef41", trechoExato := "Art. 36.  A Secretaria Municipal de Assistência Social promoverá", inicio := 19888, fim := 19952, linhaInicio := 347, linhaFim := 347, ponteiroJson := "" }]
theorem salto_art_7c3a025dec276ad4 : BrLaw.Evidencia.RegraSobreDadosExtraidos salto_art_7c3a025dec276ad4_evidencias ((BrLaw.saltos [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300, 2400, 2500, 2600, 2700, 2800, 2900, 3000, 3100, 3200, 3300, 3600, 3700, 3800]).contains (3300, 3600) = true) := by decide +kernel

end BrLaw.Achados.Mcr
