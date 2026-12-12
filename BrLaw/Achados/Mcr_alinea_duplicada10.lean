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

-- LC 138/2021 | verificada_no_kernel | Alínea duplicada em Art. 62, inciso I: a), b)
private def ali_dup_be7f3fbc34b3008f_c0 : String := "a) em caso de acessos separados para entrada e saída, cada rebaixo do \nmeio-fio será de no mínimo 3,00m (três metros) e no máximo 4,00m (quatro metros) de \n"
private def ali_dup_be7f3fbc34b3008f_c1 : String := "comprimento, com espaçamento mínimo de 4,00m (quatro metros) entre si; \nb) em caso de acessos conjugados para entrada e saída, cada rebaixo de \n"
private def ali_dup_be7f3fbc34b3008f_c2 : String := "meio-fio será de no mínimo 3,00m (três metros) e no máximo 7,00m (sete metros) de \ncomprimento. \n11 - Para veículos de carga e ônibus: \n"
private def ali_dup_be7f3fbc34b3008f_c3 : String := "a) em caso de acessos separados para entrada e saída, cada rebaixo no \nmeio-fio será de no mínimo 5,00m (cinco metros) e no máximo 10,00m (dez metros) de \n"
private def ali_dup_be7f3fbc34b3008f_c4 : String := "comprimento, com espaçamento mínimo de 4,00m (quatro metros) entre si; \nb) em caso de acessos conjugados de entrada e saída, cada rebaixo no "
def ali_dup_be7f3fbc34b3008f_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2021-12-09;138", sourceId := 10492, snapshot := "txt/10492.txt", sha256 := "2fdf90c68ff83cd1c42fc7b5d2dc70f349a8b3fc21ec74de11bf12e9f897c057", trechoExato := "", inicio := 69050, fim := 69782, linhaInicio := 1152, linhaFim := 1162, ponteiroJson := "", trechoPartes := [ali_dup_be7f3fbc34b3008f_c0, ali_dup_be7f3fbc34b3008f_c1, ali_dup_be7f3fbc34b3008f_c2, ali_dup_be7f3fbc34b3008f_c3, ali_dup_be7f3fbc34b3008f_c4] }
private def ali_dup_be7f3fbc34b3008f_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 156, lineCount := 2, prevRefArt := false, prevRefSub := false }
private theorem ali_dup_be7f3fbc34b3008f_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial ali_dup_be7f3fbc34b3008f_c0 = some (ali_dup_be7f3fbc34b3008f_s0, [(.cabecalho .alinea 100 false, false), (.texto, false)]) := by decide +kernel
private def ali_dup_be7f3fbc34b3008f_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 300, lineCount := 4, prevRefArt := false, prevRefSub := false }
private theorem ali_dup_be7f3fbc34b3008f_p1 : BrLaw.Evidencia.escanearParte ali_dup_be7f3fbc34b3008f_s0 ali_dup_be7f3fbc34b3008f_c1 = some (ali_dup_be7f3fbc34b3008f_s1, [(.texto, false), (.cabecalho .alinea 200 false, false)]) := by decide +kernel
private def ali_dup_be7f3fbc34b3008f_s2 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 436, lineCount := 7, prevRefArt := false, prevRefSub := false }
private theorem ali_dup_be7f3fbc34b3008f_p2 : BrLaw.Evidencia.escanearParte ali_dup_be7f3fbc34b3008f_s1 ali_dup_be7f3fbc34b3008f_c2 = some (ali_dup_be7f3fbc34b3008f_s2, [(.texto, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def ali_dup_be7f3fbc34b3008f_s3 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 591, lineCount := 9, prevRefArt := false, prevRefSub := false }
private theorem ali_dup_be7f3fbc34b3008f_p3 : BrLaw.Evidencia.escanearParte ali_dup_be7f3fbc34b3008f_s2 ali_dup_be7f3fbc34b3008f_c3 = some (ali_dup_be7f3fbc34b3008f_s3, [(.cabecalho .alinea 100 false, false), (.texto, false)]) := by decide +kernel
private def ali_dup_be7f3fbc34b3008f_s4 : BrLaw.Evidencia.CursorScan := { curFragsRev := [[Char.ofNat 32, Char.ofNat 111, Char.ofNat 110, Char.ofNat 32, Char.ofNat 111, Char.ofNat 120, Char.ofNat 105, Char.ofNat 97, Char.ofNat 98, Char.ofNat 101, Char.ofNat 114, Char.ofNat 32, Char.ofNat 97, Char.ofNat 100, Char.ofNat 97, Char.ofNat 99, Char.ofNat 32, Char.ofNat 44, Char.ofNat 97, Char.ofNat 100, Char.ofNat 237, Char.ofNat 97, Char.ofNat 115, Char.ofNat 32, Char.ofNat 101, Char.ofNat 32, Char.ofNat 97, Char.ofNat 100, Char.ofNat 97, Char.ofNat 114, Char.ofNat 116, Char.ofNat 110, Char.ofNat 101, Char.ofNat 32, Char.ofNat 101, Char.ofNat 100, Char.ofNat 32, Char.ofNat 115, Char.ofNat 111, Char.ofNat 100, Char.ofNat 97, Char.ofNat 103, Char.ofNat 117, Char.ofNat 106, Char.ofNat 110, Char.ofNat 111, Char.ofNat 99, Char.ofNat 32, Char.ofNat 115, Char.ofNat 111, Char.ofNat 115, Char.ofNat 115, Char.ofNat 101, Char.ofNat 99, Char.ofNat 97, Char.ofNat 32, Char.ofNat 101, Char.ofNat 100, Char.ofNat 32, Char.ofNat 111, Char.ofNat 115, Char.ofNat 97, Char.ofNat 99, Char.ofNat 32, Char.ofNat 109, Char.ofNat 101, Char.ofNat 32, Char.ofNat 41, Char.ofNat 98]], charCount := 732, lineCount := 10, prevRefArt := false, prevRefSub := false }
private theorem ali_dup_be7f3fbc34b3008f_p4 : BrLaw.Evidencia.escanearParte ali_dup_be7f3fbc34b3008f_s3 ali_dup_be7f3fbc34b3008f_c4 = some (ali_dup_be7f3fbc34b3008f_s4, [(.texto, false)]) := by decide +kernel
private theorem ali_dup_be7f3fbc34b3008f_fim : BrLaw.Evidencia.finalizarScan ali_dup_be7f3fbc34b3008f_s4 = some (.cabecalho .alinea 200 false, false) := by decide +kernel
theorem ali_dup_be7f3fbc34b3008f : BrLaw.Evidencia.DuplicadoExtraidoConfere ali_dup_be7f3fbc34b3008f_evidencia .alinea [100, 200] := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty ali_dup_be7f3fbc34b3008f_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty ali_dup_be7f3fbc34b3008f_p1 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty ali_dup_be7f3fbc34b3008f_p2 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty ali_dup_be7f3fbc34b3008f_p3 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty ali_dup_be7f3fbc34b3008f_p4 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty ali_dup_be7f3fbc34b3008f_s4))))))
  exact BrLaw.Evidencia.duplicadoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 ali_dup_be7f3fbc34b3008f_fim (by decide +kernel)

-- LO 5720/2026 | verificada_no_kernel | Alínea duplicada em Art. 13, inciso I: a)
private def ali_dup_c73eb4189487faeb_c0 : String := "a) Serviço de Proteção e Atendimento Especializado a Famílias e Indivíduos\n- PAEFI;\nb) Serviço Especializado de Abordagem Social;\n"
private def ali_dup_c73eb4189487faeb_c1 : String := "c) Serviço de Proteção Social a Adolescentes em Cumprimento de Medida\nSocioeducativa de Liberdade Assistida e de Prestação de Serviços à Comunidade;\n"
private def ali_dup_c73eb4189487faeb_c2 : String := "a) Serviço de Proteção Social Especial para Pessoas com Deficiência, Idosas"
def ali_dup_c73eb4189487faeb_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2026-10-27;5720", sourceId := 15098, snapshot := "txt/15098.txt", sha256 := "458d043c9cd6c8de18d804ce90689041b9b33abe3dec0864ef3681918bdd134c", trechoExato := "", inicio := 11086, fim := 11440, linhaInicio := 206, linhaFim := 211, ponteiroJson := "", trechoPartes := [ali_dup_c73eb4189487faeb_c0, ali_dup_c73eb4189487faeb_c1, ali_dup_c73eb4189487faeb_c2] }
private def ali_dup_c73eb4189487faeb_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 130, lineCount := 3, prevRefArt := false, prevRefSub := false }
private theorem ali_dup_c73eb4189487faeb_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial ali_dup_c73eb4189487faeb_c0 = some (ali_dup_c73eb4189487faeb_s0, [(.cabecalho .alinea 100 false, false), (.texto, false), (.cabecalho .alinea 200 false, false)]) := by decide +kernel
private def ali_dup_c73eb4189487faeb_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 279, lineCount := 5, prevRefArt := false, prevRefSub := false }
private theorem ali_dup_c73eb4189487faeb_p1 : BrLaw.Evidencia.escanearParte ali_dup_c73eb4189487faeb_s0 ali_dup_c73eb4189487faeb_c1 = some (ali_dup_c73eb4189487faeb_s1, [(.cabecalho .alinea 300 false, false), (.texto, false)]) := by decide +kernel
private def ali_dup_c73eb4189487faeb_f2 : List Char := [Char.ofNat 115, Char.ofNat 97, Char.ofNat 115, Char.ofNat 111, Char.ofNat 100, Char.ofNat 73, Char.ofNat 32, Char.ofNat 44, Char.ofNat 97, Char.ofNat 105, Char.ofNat 99, Char.ofNat 110, Char.ofNat 234, Char.ofNat 105, Char.ofNat 99, Char.ofNat 105, Char.ofNat 102, Char.ofNat 101, Char.ofNat 68, Char.ofNat 32, Char.ofNat 109, Char.ofNat 111, Char.ofNat 99, Char.ofNat 32, Char.ofNat 115, Char.ofNat 97, Char.ofNat 111, Char.ofNat 115, Char.ofNat 115, Char.ofNat 101, Char.ofNat 80, Char.ofNat 32, Char.ofNat 97, Char.ofNat 114, Char.ofNat 97, Char.ofNat 112, Char.ofNat 32, Char.ofNat 108, Char.ofNat 97, Char.ofNat 105, Char.ofNat 99, Char.ofNat 101, Char.ofNat 112, Char.ofNat 115, Char.ofNat 69, Char.ofNat 32, Char.ofNat 108, Char.ofNat 97, Char.ofNat 105, Char.ofNat 99, Char.ofNat 111, Char.ofNat 83, Char.ofNat 32, Char.ofNat 111, Char.ofNat 227, Char.ofNat 231, Char.ofNat 101, Char.ofNat 116, Char.ofNat 111, Char.ofNat 114, Char.ofNat 80, Char.ofNat 32, Char.ofNat 101, Char.ofNat 100, Char.ofNat 32, Char.ofNat 111, Char.ofNat 231, Char.ofNat 105, Char.ofNat 118, Char.ofNat 114, Char.ofNat 101, Char.ofNat 83, Char.ofNat 32, Char.ofNat 41, Char.ofNat 97]
private def ali_dup_c73eb4189487faeb_s2 : BrLaw.Evidencia.CursorScan := { curFragsRev := ali_dup_c73eb4189487faeb_f2 :: ali_dup_c73eb4189487faeb_s1.curFragsRev, charCount := 354, lineCount := 5, prevRefArt := false, prevRefSub := false }
private theorem ali_dup_c73eb4189487faeb_p2 : BrLaw.Evidencia.escanearParte ali_dup_c73eb4189487faeb_s1 ali_dup_c73eb4189487faeb_c2 = some (ali_dup_c73eb4189487faeb_s2, []) :=
  BrLaw.Evidencia.escanearParte_sem_quebra (st := ali_dup_c73eb4189487faeb_s1) (p := ali_dup_c73eb4189487faeb_c2) (frag := ali_dup_c73eb4189487faeb_f2) (n := 75) (by decide +kernel) rfl (by decide)
private theorem ali_dup_c73eb4189487faeb_fim : BrLaw.Evidencia.finalizarScan ali_dup_c73eb4189487faeb_s2 = some (.cabecalho .alinea 100 false, false) := by decide +kernel
theorem ali_dup_c73eb4189487faeb : BrLaw.Evidencia.DuplicadoExtraidoConfere ali_dup_c73eb4189487faeb_evidencia .alinea [100] := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty ali_dup_c73eb4189487faeb_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty ali_dup_c73eb4189487faeb_p1 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty ali_dup_c73eb4189487faeb_p2 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty ali_dup_c73eb4189487faeb_s2))))
  exact BrLaw.Evidencia.duplicadoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 ali_dup_c73eb4189487faeb_fim (by decide +kernel)

end BrLaw.Achados.Mcr
