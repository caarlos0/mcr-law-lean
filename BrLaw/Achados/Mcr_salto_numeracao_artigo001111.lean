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

-- LC 139/2021 | verificada_no_kernel | Salto na numeração de artigos: Art. 77 seguido de Art. 79
private def salto_art_b4352ce22a20484b_c0 : String := "Art. 77. É proibida a utilização do interior do veículo como dormitório.\n\nArt, 78. É proibido, em veículo de transporte e comércio de substâncias,\n"
private def salto_art_b4352ce22a20484b_c1 : String := "conduzir materiais ou alimentos não autorizados.\n\nArt. 79. É proibida a existência no local de preparo de alimentos ou no"
def salto_art_b4352ce22a20484b_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2021-12-09;139", sourceId := 10486, snapshot := "txt/10486.txt", sha256 := "4b8086e29d3a70a8a6c050904711d866cd35dc2475f0953dacdfaba07f1773a6", trechoExato := "", inicio := 26546, fim := 26814, linhaInicio := 653, linhaFim := 658, ponteiroJson := "", trechoPartes := [salto_art_b4352ce22a20484b_c0, salto_art_b4352ce22a20484b_c1] }
private def salto_art_b4352ce22a20484b_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 147, lineCount := 3, prevRefArt := true, prevRefSub := false }
private theorem salto_art_b4352ce22a20484b_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial salto_art_b4352ce22a20484b_c0 = some (salto_art_b4352ce22a20484b_s0, [(.cabecalho .artigo 7700 false, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def salto_art_b4352ce22a20484b_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := [[Char.ofNat 111, Char.ofNat 110, Char.ofNat 32, Char.ofNat 117, Char.ofNat 111, Char.ofNat 32, Char.ofNat 115, Char.ofNat 111, Char.ofNat 116, Char.ofNat 110, Char.ofNat 101, Char.ofNat 109, Char.ofNat 105, Char.ofNat 108, Char.ofNat 97, Char.ofNat 32, Char.ofNat 101, Char.ofNat 100, Char.ofNat 32, Char.ofNat 111, Char.ofNat 114, Char.ofNat 97, Char.ofNat 112, Char.ofNat 101, Char.ofNat 114, Char.ofNat 112, Char.ofNat 32, Char.ofNat 101, Char.ofNat 100, Char.ofNat 32, Char.ofNat 108, Char.ofNat 97, Char.ofNat 99, Char.ofNat 111, Char.ofNat 108, Char.ofNat 32, Char.ofNat 111, Char.ofNat 110, Char.ofNat 32, Char.ofNat 97, Char.ofNat 105, Char.ofNat 99, Char.ofNat 110, Char.ofNat 234, Char.ofNat 116, Char.ofNat 115, Char.ofNat 105, Char.ofNat 120, Char.ofNat 101, Char.ofNat 32, Char.ofNat 97, Char.ofNat 32, Char.ofNat 97, Char.ofNat 100, Char.ofNat 105, Char.ofNat 98, Char.ofNat 105, Char.ofNat 111, Char.ofNat 114, Char.ofNat 112, Char.ofNat 32, Char.ofNat 201, Char.ofNat 32, Char.ofNat 46, Char.ofNat 57, Char.ofNat 55, Char.ofNat 32, Char.ofNat 46, Char.ofNat 116, Char.ofNat 114, Char.ofNat 65]], charCount := 268, lineCount := 5, prevRefArt := false, prevRefSub := false }
private theorem salto_art_b4352ce22a20484b_p1 : BrLaw.Evidencia.escanearParte salto_art_b4352ce22a20484b_s0 salto_art_b4352ce22a20484b_c1 = some (salto_art_b4352ce22a20484b_s1, [(.texto, false), (.texto, false)]) := by decide +kernel
private theorem salto_art_b4352ce22a20484b_fim : BrLaw.Evidencia.finalizarScan salto_art_b4352ce22a20484b_s1 = some (.cabecalho .artigo 7900 false, false) := by decide +kernel
theorem salto_art_b4352ce22a20484b : BrLaw.Evidencia.SaltoExtraidoConfere salto_art_b4352ce22a20484b_evidencia .artigo 7700 7900 := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_b4352ce22a20484b_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_b4352ce22a20484b_p1 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty salto_art_b4352ce22a20484b_s1)))
  exact BrLaw.Evidencia.saltoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 salto_art_b4352ce22a20484b_fim (by decide +kernel)

-- LO 5346/2022 | nao_verificada | Salto na numeração de artigos: Art. 10 seguido de Art. 12
def salto_art_bb0459fe4bffd51c_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_anterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2022-06-06;5346", sourceId := 10642, snapshot := "txt/10642.txt", sha256 := "8f86390d72cb6d4f4de9de4285ece05643075ed8e334b087a0715f4ddfd5dd77", trechoExato := "Art. 10. O descumprimento de quaisquer das normas insertas nesta Lei impli-", inicio := 9423, fim := 9498, linhaInicio := 151, linhaFim := 151, ponteiroJson := "" }, { papel := "artigo_posterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2022-06-06;5346", sourceId := 10642, snapshot := "txt/10642.txt", sha256 := "8f86390d72cb6d4f4de9de4285ece05643075ed8e334b087a0715f4ddfd5dd77", trechoExato := "Art. 12. Revogam-se as disposições em contrário, em especial a Lei Municipal", inicio := 13380, fim := 13456, linhaInicio := 216, linhaFim := 216, ponteiroJson := "" }]
theorem salto_art_bb0459fe4bffd51c : BrLaw.Evidencia.RegraSobreDadosExtraidos salto_art_bb0459fe4bffd51c_evidencias ((BrLaw.saltos [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1200, 1300]).contains (1000, 1200) = true) := by decide +kernel

end BrLaw.Achados.Mcr
