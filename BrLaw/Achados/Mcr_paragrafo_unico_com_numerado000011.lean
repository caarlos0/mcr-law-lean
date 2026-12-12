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

-- LO 5523/2024 | verificada_no_kernel | Art. 23 declara Parágrafo único e parágrafo numerado (LC 95/1998, art. 10, II)
private def par_conf_330fa143382496bb_c0 : String := "Art. 23. São vedados quaisquer procedimentos pelos ordenadores de\ndespesa sem que exista dotação orçamentária e recursos financeiros previstos na\n"
private def par_conf_330fa143382496bb_c1 : String := "programação de desembolso, e a inscrição de Restos a Pagar estará limitada ao\nmontante das disponibilidades de caixa.\n"
private def par_conf_330fa143382496bb_c2 : String := "Parágrafo único. A contabilidade registrará os atos e fatos relativos à Gestão\nOrçamentário-Financeira efetivamente ocorrida, sem prejuízo das responsabilidades e\n"
private def par_conf_330fa143382496bb_c3 : String := "orovidências derivadas da inobservância do caput deste artigo.\n. Art. 24. Os projetos e atividades priorizados na Lei Orçamentária com\n"
private def par_conf_330fa143382496bb_c4 : String := "dotações vinculadas a fontes de recursos oriundos de transferências voluntárias,\noperações de crédito, alienação de bens e outros extraordinários, só serão executados e\n"
private def par_conf_330fa143382496bb_c5 : String := "utilizados a qualquer título, se ocorrer ou estiver garantido o seu ingresso no fluxo de caixa\nrespeitando ainda o montante ingressado ou garantido (Art. 8°, parágrafo único e Art. 50,\n"
private def par_conf_330fa143382496bb_c6 : String := "inciso I, da LRF).\n§ 1° O excesso de arrecadação de que trata o Art. 43, § 3° da Lei Federal n°\n4.320, de 17 de março de 1964 será apurado em cada fonte de recursos para fins de\n"
private def par_conf_330fa143382496bb_c7 : String := "abertura de créditos adicionais suplementares e especiais, conforme exigência contida\nnos Art. 8°, parágrafo único e Art. 50, inciso I, da LRF.\n"
private def par_conf_330fa143382496bb_c8 : String := "§ 2° Na Lei Orçamentária Anual os Orçamentos da Receita e da Despesa\nidentificarão com codificação adequada cada uma das fontes de recursos, de forma que\n"
private def par_conf_330fa143382496bb_c9 : String := "o controle da execução observe o disposto no caput deste artigo (Art. 8°, parágrafo único\ne art. 50, inciso I, da LRF)."
def par_conf_330fa143382496bb_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2024-06-04;5523", sourceId := 11197, snapshot := "txt/11197.txt", sha256 := "5e8f33f66d07faab4b75256d2ecbe336622fa3f4e5469dc0fafd04ebf63d635d", trechoExato := "", inicio := 14607, fim := 16118, linhaInicio := 266, linhaFim := 286, ponteiroJson := "", trechoPartes := [par_conf_330fa143382496bb_c0, par_conf_330fa143382496bb_c1, par_conf_330fa143382496bb_c2, par_conf_330fa143382496bb_c3, par_conf_330fa143382496bb_c4, par_conf_330fa143382496bb_c5, par_conf_330fa143382496bb_c6, par_conf_330fa143382496bb_c7, par_conf_330fa143382496bb_c8, par_conf_330fa143382496bb_c9] }
private def par_conf_330fa143382496bb_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 146, lineCount := 2, prevRefArt := true, prevRefSub := true }
private theorem par_conf_330fa143382496bb_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial par_conf_330fa143382496bb_c0 = some (par_conf_330fa143382496bb_s0, [(.cabecalho .artigo 2300 false, false), (.texto, false)]) := by decide +kernel
private def par_conf_330fa143382496bb_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 264, lineCount := 4, prevRefArt := false, prevRefSub := false }
private theorem par_conf_330fa143382496bb_p1 : BrLaw.Evidencia.escanearParte par_conf_330fa143382496bb_s0 par_conf_330fa143382496bb_c1 = some (par_conf_330fa143382496bb_s1, [(.texto, false), (.texto, false)]) := by decide +kernel
private def par_conf_330fa143382496bb_s2 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 427, lineCount := 6, prevRefArt := true, prevRefSub := false }
private theorem par_conf_330fa143382496bb_p2 : BrLaw.Evidencia.escanearParte par_conf_330fa143382496bb_s1 par_conf_330fa143382496bb_c2 = some (par_conf_330fa143382496bb_s2, [(.cabecalho .paragrafo 1 false, false), (.texto, false)]) := by decide +kernel
private def par_conf_330fa143382496bb_s3 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 562, lineCount := 8, prevRefArt := false, prevRefSub := false }
private theorem par_conf_330fa143382496bb_p3 : BrLaw.Evidencia.escanearParte par_conf_330fa143382496bb_s2 par_conf_330fa143382496bb_c3 = some (par_conf_330fa143382496bb_s3, [(.texto, false), (.texto, false)]) := by decide +kernel
private def par_conf_330fa143382496bb_s4 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 731, lineCount := 10, prevRefArt := true, prevRefSub := false }
private theorem par_conf_330fa143382496bb_p4 : BrLaw.Evidencia.escanearParte par_conf_330fa143382496bb_s3 par_conf_330fa143382496bb_c4 = some (par_conf_330fa143382496bb_s4, [(.texto, false), (.texto, false)]) := by decide +kernel
private def par_conf_330fa143382496bb_s5 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 916, lineCount := 12, prevRefArt := true, prevRefSub := false }
private theorem par_conf_330fa143382496bb_p5 : BrLaw.Evidencia.escanearParte par_conf_330fa143382496bb_s4 par_conf_330fa143382496bb_c5 = some (par_conf_330fa143382496bb_s5, [(.texto, false), (.texto, false)]) := by decide +kernel
private def par_conf_330fa143382496bb_s6 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 1094, lineCount := 15, prevRefArt := false, prevRefSub := false }
private theorem par_conf_330fa143382496bb_p6 : BrLaw.Evidencia.escanearParte par_conf_330fa143382496bb_s5 par_conf_330fa143382496bb_c6 = some (par_conf_330fa143382496bb_s6, [(.texto, false), (.cabecalho .paragrafo 100 false, false), (.texto, false)]) := by decide +kernel
private def par_conf_330fa143382496bb_s7 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 1238, lineCount := 17, prevRefArt := false, prevRefSub := false }
private theorem par_conf_330fa143382496bb_p7 : BrLaw.Evidencia.escanearParte par_conf_330fa143382496bb_s6 par_conf_330fa143382496bb_c7 = some (par_conf_330fa143382496bb_s7, [(.texto, false), (.texto, false)]) := by decide +kernel
private def par_conf_330fa143382496bb_s8 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 1392, lineCount := 19, prevRefArt := false, prevRefSub := false }
private theorem par_conf_330fa143382496bb_p8 : BrLaw.Evidencia.escanearParte par_conf_330fa143382496bb_s7 par_conf_330fa143382496bb_c8 = some (par_conf_330fa143382496bb_s8, [(.cabecalho .paragrafo 200 false, false), (.texto, false)]) := by decide +kernel
private def par_conf_330fa143382496bb_s9 : BrLaw.Evidencia.CursorScan := { curFragsRev := [[Char.ofNat 46, Char.ofNat 41, Char.ofNat 70, Char.ofNat 82, Char.ofNat 76, Char.ofNat 32, Char.ofNat 97, Char.ofNat 100, Char.ofNat 32, Char.ofNat 44, Char.ofNat 73, Char.ofNat 32, Char.ofNat 111, Char.ofNat 115, Char.ofNat 105, Char.ofNat 99, Char.ofNat 110, Char.ofNat 105, Char.ofNat 32, Char.ofNat 44, Char.ofNat 48, Char.ofNat 53, Char.ofNat 32, Char.ofNat 46, Char.ofNat 116, Char.ofNat 114, Char.ofNat 97, Char.ofNat 32, Char.ofNat 101]], charCount := 1511, lineCount := 20, prevRefArt := false, prevRefSub := false }
private theorem par_conf_330fa143382496bb_p9 : BrLaw.Evidencia.escanearParte par_conf_330fa143382496bb_s8 par_conf_330fa143382496bb_c9 = some (par_conf_330fa143382496bb_s9, [(.texto, false)]) := by decide +kernel
private theorem par_conf_330fa143382496bb_fim : BrLaw.Evidencia.finalizarScan par_conf_330fa143382496bb_s9 = some (.texto, false) := by decide +kernel
theorem par_conf_330fa143382496bb : BrLaw.Evidencia.CoexistenciaParagrafoUnicoConfere par_conf_330fa143382496bb_evidencia [1, 100, 200] := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_330fa143382496bb_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_330fa143382496bb_p1 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_330fa143382496bb_p2 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_330fa143382496bb_p3 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_330fa143382496bb_p4 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_330fa143382496bb_p5 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_330fa143382496bb_p6 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_330fa143382496bb_p7 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_330fa143382496bb_p8 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_330fa143382496bb_p9 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty par_conf_330fa143382496bb_s9)))))))))))
  exact BrLaw.Evidencia.coexistenciaParagrafoUnicoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 par_conf_330fa143382496bb_fim (by decide +kernel)

end BrLaw.Achados.Mcr
