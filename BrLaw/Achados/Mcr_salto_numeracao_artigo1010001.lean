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

-- LO 4620/2013 | verificada_no_kernel | Salto na numeração de artigos: Art. 12 seguido de Art. 14
private def salto_art_68ca527ca48846f8_c0 : String := "Art. 12 - A função de membro do Conselho Municipal dos Direitos da\nCriança e do Adolescente é considerada de interesse público relevante e não será\nremunerada.\nSEÇÃO IV\n"
private def salto_art_68ca527ca48846f8_c1 : String := "Do Mandato dos Conselheiros Municipais do CMDCA\nArt. 14 - Os Conselheiros e seus respectivos suplentes terão mandato de 02"
def salto_art_68ca527ca48846f8_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2013-12-13;4620", sourceId := 1660, snapshot := "txt/1660.txt", sha256 := "e0bfe27d96550829d51b3edf9983ecd5f8f8c839b94d2d3844f773ca7c12deb7", trechoExato := "", inicio := 12628, fim := 12919, linhaInicio := 230, linhaFim := 235, ponteiroJson := "", trechoPartes := [salto_art_68ca527ca48846f8_c0, salto_art_68ca527ca48846f8_c1] }
private def salto_art_68ca527ca48846f8_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 169, lineCount := 4, prevRefArt := false, prevRefSub := false }
private theorem salto_art_68ca527ca48846f8_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial salto_art_68ca527ca48846f8_c0 = some (salto_art_68ca527ca48846f8_s0, [(.cabecalho .artigo 1200 false, false), (.texto, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def salto_art_68ca527ca48846f8_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := [[Char.ofNat 50, Char.ofNat 48, Char.ofNat 32, Char.ofNat 101, Char.ofNat 100, Char.ofNat 32, Char.ofNat 111, Char.ofNat 116, Char.ofNat 97, Char.ofNat 100, Char.ofNat 110, Char.ofNat 97, Char.ofNat 109, Char.ofNat 32, Char.ofNat 111, Char.ofNat 227, Char.ofNat 114, Char.ofNat 101, Char.ofNat 116, Char.ofNat 32, Char.ofNat 115, Char.ofNat 101, Char.ofNat 116, Char.ofNat 110, Char.ofNat 101, Char.ofNat 108, Char.ofNat 112, Char.ofNat 117, Char.ofNat 115, Char.ofNat 32, Char.ofNat 115, Char.ofNat 111, Char.ofNat 118, Char.ofNat 105, Char.ofNat 116, Char.ofNat 99, Char.ofNat 101, Char.ofNat 112, Char.ofNat 115, Char.ofNat 101, Char.ofNat 114, Char.ofNat 32, Char.ofNat 115, Char.ofNat 117, Char.ofNat 101, Char.ofNat 115, Char.ofNat 32, Char.ofNat 101, Char.ofNat 32, Char.ofNat 115, Char.ofNat 111, Char.ofNat 114, Char.ofNat 105, Char.ofNat 101, Char.ofNat 104, Char.ofNat 108, Char.ofNat 101, Char.ofNat 115, Char.ofNat 110, Char.ofNat 111, Char.ofNat 67, Char.ofNat 32, Char.ofNat 115, Char.ofNat 79, Char.ofNat 32, Char.ofNat 45, Char.ofNat 32, Char.ofNat 52, Char.ofNat 49, Char.ofNat 32, Char.ofNat 46, Char.ofNat 116, Char.ofNat 114, Char.ofNat 65]], charCount := 291, lineCount := 5, prevRefArt := false, prevRefSub := false }
private theorem salto_art_68ca527ca48846f8_p1 : BrLaw.Evidencia.escanearParte salto_art_68ca527ca48846f8_s0 salto_art_68ca527ca48846f8_c1 = some (salto_art_68ca527ca48846f8_s1, [(.texto, false)]) := by decide +kernel
private theorem salto_art_68ca527ca48846f8_fim : BrLaw.Evidencia.finalizarScan salto_art_68ca527ca48846f8_s1 = some (.cabecalho .artigo 1400 false, false) := by decide +kernel
theorem salto_art_68ca527ca48846f8 : BrLaw.Evidencia.SaltoExtraidoConfere salto_art_68ca527ca48846f8_evidencia .artigo 1200 1400 := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_68ca527ca48846f8_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_68ca527ca48846f8_p1 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty salto_art_68ca527ca48846f8_s1)))
  exact BrLaw.Evidencia.saltoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 salto_art_68ca527ca48846f8_fim (by decide +kernel)

-- LO 5525/2024 | nao_verificada | Salto na numeração de artigos: Art. 1 seguido de Art. 3
def salto_art_dbf306125d77e1b7_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_anterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2024-06-27;5525", sourceId := 11211, snapshot := "txt/11211.txt", sha256 := "ee657a0f625251d899e0cafe509925f66303eb0eee3974f7b402e0fcb5e3e7f0", trechoExato := "Art. 1º Ficam renomeadas as seguintes funções, constantes do Anexo Único,", inicio := 370, fim := 443, linhaInicio := 12, linhaFim := 12, ponteiroJson := "" }, { papel := "artigo_posterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2024-06-27;5525", sourceId := 11211, snapshot := "txt/11211.txt", sha256 := "ee657a0f625251d899e0cafe509925f66303eb0eee3974f7b402e0fcb5e3e7f0", trechoExato := "Art. 3º Esta Lei entra em vigor na data de sua publicação.", inicio := 1252, fim := 1310, linhaInicio := 30, linhaFim := 30, ponteiroJson := "" }]
theorem salto_art_dbf306125d77e1b7 : BrLaw.Evidencia.RegraSobreDadosExtraidos salto_art_dbf306125d77e1b7_evidencias ((BrLaw.saltos [100, 300]).contains (100, 300) = true) := by decide +kernel

end BrLaw.Achados.Mcr
