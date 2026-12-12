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

-- LO 3750/2007 | verificada_no_kernel | Salto na numeração de artigos: Art. 2 seguido de Art. 4
private def salto_art_4aec2d34e496b029_c0 : String := "Art. 2º - O Chefe do Poder Executivo Municipal fica também autorizado\na celebrar o respectivo documento administrativo, onde estipulará as condições da\n"
private def salto_art_4aec2d34e496b029_c1 : String := "permissão e obrigações das partes, visando o bom desempenho do objetivo propos-\nto, assim como o cumprimento da legislação aplicável.\n\n"
private def salto_art_4aec2d34e496b029_c2 : String := "- Art. 3º - Esta Lei entra em vigor na data de sua publicação.\n\nArt. 4º - Revogam-se as disposições em contrário."
def salto_art_4aec2d34e496b029_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2007-04-19;3750", sourceId := 15762, snapshot := "txt/15762.txt", sha256 := "0f69bbedefe3c6ef267496a583b773e207c15984d35b0d545f596594cf31e1ef", trechoExato := "", inicio := 1121, fim := 1521, linhaInicio := 27, linhaFim := 34, ponteiroJson := "", trechoPartes := [salto_art_4aec2d34e496b029_c0, salto_art_4aec2d34e496b029_c1, salto_art_4aec2d34e496b029_c2] }
private def salto_art_4aec2d34e496b029_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 152, lineCount := 2, prevRefArt := true, prevRefSub := true }
private theorem salto_art_4aec2d34e496b029_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial salto_art_4aec2d34e496b029_c0 = some (salto_art_4aec2d34e496b029_s0, [(.cabecalho .artigo 200 false, false), (.texto, false)]) := by decide +kernel
private def salto_art_4aec2d34e496b029_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 287, lineCount := 5, prevRefArt := false, prevRefSub := false }
private theorem salto_art_4aec2d34e496b029_p1 : BrLaw.Evidencia.escanearParte salto_art_4aec2d34e496b029_s0 salto_art_4aec2d34e496b029_c1 = some (salto_art_4aec2d34e496b029_s1, [(.texto, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def salto_art_4aec2d34e496b029_s2 : BrLaw.Evidencia.CursorScan := { curFragsRev := [[Char.ofNat 46, Char.ofNat 111, Char.ofNat 105, Char.ofNat 114, Char.ofNat 225, Char.ofNat 114, Char.ofNat 116, Char.ofNat 110, Char.ofNat 111, Char.ofNat 99, Char.ofNat 32, Char.ofNat 109, Char.ofNat 101, Char.ofNat 32, Char.ofNat 115, Char.ofNat 101, Char.ofNat 245, Char.ofNat 231, Char.ofNat 105, Char.ofNat 115, Char.ofNat 111, Char.ofNat 112, Char.ofNat 115, Char.ofNat 105, Char.ofNat 100, Char.ofNat 32, Char.ofNat 115, Char.ofNat 97, Char.ofNat 32, Char.ofNat 101, Char.ofNat 115, Char.ofNat 45, Char.ofNat 109, Char.ofNat 97, Char.ofNat 103, Char.ofNat 111, Char.ofNat 118, Char.ofNat 101, Char.ofNat 82, Char.ofNat 32, Char.ofNat 45, Char.ofNat 32, Char.ofNat 186, Char.ofNat 52, Char.ofNat 32, Char.ofNat 46, Char.ofNat 116, Char.ofNat 114, Char.ofNat 65]], charCount := 400, lineCount := 7, prevRefArt := false, prevRefSub := false }
private theorem salto_art_4aec2d34e496b029_p2 : BrLaw.Evidencia.escanearParte salto_art_4aec2d34e496b029_s1 salto_art_4aec2d34e496b029_c2 = some (salto_art_4aec2d34e496b029_s2, [(.texto, false), (.texto, false)]) := by decide +kernel
private theorem salto_art_4aec2d34e496b029_fim : BrLaw.Evidencia.finalizarScan salto_art_4aec2d34e496b029_s2 = some (.cabecalho .artigo 400 false, false) := by decide +kernel
theorem salto_art_4aec2d34e496b029 : BrLaw.Evidencia.SaltoExtraidoConfere salto_art_4aec2d34e496b029_evidencia .artigo 200 400 := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_4aec2d34e496b029_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_4aec2d34e496b029_p1 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_4aec2d34e496b029_p2 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty salto_art_4aec2d34e496b029_s2))))
  exact BrLaw.Evidencia.saltoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 salto_art_4aec2d34e496b029_fim (by decide +kernel)

-- LO 4849/2016 | nao_verificada | Salto na numeração de artigos: Art. 4 seguido de Art. 6
def salto_art_9b5edaca5e621cb6_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_anterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2016-03-30;4849", sourceId := 1938, snapshot := "txt/1938.txt", sha256 := "03ff76e651a5562652cd6d2cd338997cc0116d6518b3479755a8832a75453798", trechoExato := "Art. 4º — À concessão será efetivada através de Termo apropriado, no qual", inicio := 1969, fim := 2042, linhaInicio := 39, linhaFim := 39, ponteiroJson := "" }, { papel := "artigo_posterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2016-03-30;4849", sourceId := 1938, snapshot := "txt/1938.txt", sha256 := "03ff76e651a5562652cd6d2cd338997cc0116d6518b3479755a8832a75453798", trechoExato := "Art. 6º - Esta Lei entrará em vigor na data de sua publicação, revogadas as", inicio := 2625, fim := 2700, linhaInicio := 57, linhaFim := 57, ponteiroJson := "" }]
theorem salto_art_9b5edaca5e621cb6 : BrLaw.Evidencia.RegraSobreDadosExtraidos salto_art_9b5edaca5e621cb6_evidencias ((BrLaw.saltos [100, 200, 300, 400, 600]).contains (400, 600) = true) := by decide +kernel

end BrLaw.Achados.Mcr
