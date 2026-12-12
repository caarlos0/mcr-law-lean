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

-- LO 4467/2012 | verificada_no_kernel | Salto na numeração de artigos: Art. 18 seguido de Art. 21
private def salto_art_8e6fb737493b130b_c0 : String := "Art. 18 - O valor das diárias dos vereadores e servidores serão aqueles\nprevistos no Anexo I da presente Lei.\n"
private def salto_art_8e6fb737493b130b_c1 : String := "serão acrescidas de 40% quando o deslocamento ocorrer para as Capitais, Distrito  Parágrafo Único - O valor da diária atribuída aos vereadores e servidores\n"
private def salto_art_8e6fb737493b130b_c2 : String := "Federal e em viagens Internacionais.\n"
private def salto_art_8e6fb737493b130b_c3 : String := "Rondon autorizado a reajustar anualmente os valores constantes do Anexo I, no mês de  Art. 19 - Fica o Presidente da Câmara Municipal de Marechal Cândido\n"
private def salto_art_8e6fb737493b130b_c4 : String := "março, considerando o menor índice oficial apurado para o período compreendido nos  12 (doze) meses anteriores.\n"
private def salto_art_8e6fb737493b130b_c5 : String := "autorização e concessão de diárias e passagens, de acordo com as normas  Art. 20 - Ato do Presidente do Poder Legislativo regulamentará a solicitação,\nestabelecidas nesta Lei.\n"
private def salto_art_8e6fb737493b130b_c6 : String := "Art. 21 - Esta Lei entra em vigor na data da sua publicação."
def salto_art_8e6fb737493b130b_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2012-06-22;4467", sourceId := 1527, snapshot := "txt/1527.txt", sha256 := "636b30090c5f02f61b20aa64d71aada98036dec979bc1a33cb3161934c015885", trechoExato := "", inicio := 8794, fim := 9599, linhaInicio := 149, linhaFim := 157, ponteiroJson := "", trechoPartes := [salto_art_8e6fb737493b130b_c0, salto_art_8e6fb737493b130b_c1, salto_art_8e6fb737493b130b_c2, salto_art_8e6fb737493b130b_c3, salto_art_8e6fb737493b130b_c4, salto_art_8e6fb737493b130b_c5, salto_art_8e6fb737493b130b_c6] }
private def salto_art_8e6fb737493b130b_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 110, lineCount := 2, prevRefArt := false, prevRefSub := false }
private theorem salto_art_8e6fb737493b130b_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial salto_art_8e6fb737493b130b_c0 = some (salto_art_8e6fb737493b130b_s0, [(.cabecalho .artigo 1800 false, false), (.texto, false)]) := by decide +kernel
private def salto_art_8e6fb737493b130b_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 266, lineCount := 3, prevRefArt := false, prevRefSub := false }
private theorem salto_art_8e6fb737493b130b_p1 : BrLaw.Evidencia.escanearParte salto_art_8e6fb737493b130b_s0 salto_art_8e6fb737493b130b_c1 = some (salto_art_8e6fb737493b130b_s1, [(.texto, false)]) := by decide +kernel
private def salto_art_8e6fb737493b130b_s2 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 303, lineCount := 4, prevRefArt := false, prevRefSub := false }
private theorem salto_art_8e6fb737493b130b_p2 : BrLaw.Evidencia.escanearParte salto_art_8e6fb737493b130b_s1 salto_art_8e6fb737493b130b_c2 = some (salto_art_8e6fb737493b130b_s2, [(.texto, false)]) := by decide +kernel
private def salto_art_8e6fb737493b130b_s3 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 457, lineCount := 5, prevRefArt := false, prevRefSub := false }
private theorem salto_art_8e6fb737493b130b_p3 : BrLaw.Evidencia.escanearParte salto_art_8e6fb737493b130b_s2 salto_art_8e6fb737493b130b_c3 = some (salto_art_8e6fb737493b130b_s3, [(.texto, false)]) := by decide +kernel
private def salto_art_8e6fb737493b130b_s4 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 569, lineCount := 6, prevRefArt := false, prevRefSub := false }
private theorem salto_art_8e6fb737493b130b_p4 : BrLaw.Evidencia.escanearParte salto_art_8e6fb737493b130b_s3 salto_art_8e6fb737493b130b_c4 = some (salto_art_8e6fb737493b130b_s4, [(.texto, false)]) := by decide +kernel
private def salto_art_8e6fb737493b130b_s5 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 745, lineCount := 8, prevRefArt := false, prevRefSub := false }
private theorem salto_art_8e6fb737493b130b_p5 : BrLaw.Evidencia.escanearParte salto_art_8e6fb737493b130b_s4 salto_art_8e6fb737493b130b_c5 = some (salto_art_8e6fb737493b130b_s5, [(.texto, false), (.texto, false)]) := by decide +kernel
private def salto_art_8e6fb737493b130b_f6 : List Char := [Char.ofNat 46, Char.ofNat 111, Char.ofNat 227, Char.ofNat 231, Char.ofNat 97, Char.ofNat 99, Char.ofNat 105, Char.ofNat 108, Char.ofNat 98, Char.ofNat 117, Char.ofNat 112, Char.ofNat 32, Char.ofNat 97, Char.ofNat 117, Char.ofNat 115, Char.ofNat 32, Char.ofNat 97, Char.ofNat 100, Char.ofNat 32, Char.ofNat 97, Char.ofNat 116, Char.ofNat 97, Char.ofNat 100, Char.ofNat 32, Char.ofNat 97, Char.ofNat 110, Char.ofNat 32, Char.ofNat 114, Char.ofNat 111, Char.ofNat 103, Char.ofNat 105, Char.ofNat 118, Char.ofNat 32, Char.ofNat 109, Char.ofNat 101, Char.ofNat 32, Char.ofNat 97, Char.ofNat 114, Char.ofNat 116, Char.ofNat 110, Char.ofNat 101, Char.ofNat 32, Char.ofNat 105, Char.ofNat 101, Char.ofNat 76, Char.ofNat 32, Char.ofNat 97, Char.ofNat 116, Char.ofNat 115, Char.ofNat 69, Char.ofNat 32, Char.ofNat 45, Char.ofNat 32, Char.ofNat 49, Char.ofNat 50, Char.ofNat 32, Char.ofNat 46, Char.ofNat 116, Char.ofNat 114, Char.ofNat 65]
private def salto_art_8e6fb737493b130b_s6 : BrLaw.Evidencia.CursorScan := { curFragsRev := salto_art_8e6fb737493b130b_f6 :: salto_art_8e6fb737493b130b_s5.curFragsRev, charCount := 805, lineCount := 8, prevRefArt := false, prevRefSub := false }
private theorem salto_art_8e6fb737493b130b_p6 : BrLaw.Evidencia.escanearParte salto_art_8e6fb737493b130b_s5 salto_art_8e6fb737493b130b_c6 = some (salto_art_8e6fb737493b130b_s6, []) :=
  BrLaw.Evidencia.escanearParte_sem_quebra (st := salto_art_8e6fb737493b130b_s5) (p := salto_art_8e6fb737493b130b_c6) (frag := salto_art_8e6fb737493b130b_f6) (n := 60) (by decide +kernel) rfl (by decide)
private theorem salto_art_8e6fb737493b130b_fim : BrLaw.Evidencia.finalizarScan salto_art_8e6fb737493b130b_s6 = some (.cabecalho .artigo 2100 false, false) := by decide +kernel
theorem salto_art_8e6fb737493b130b : BrLaw.Evidencia.SaltoExtraidoConfere salto_art_8e6fb737493b130b_evidencia .artigo 1800 2100 := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_8e6fb737493b130b_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_8e6fb737493b130b_p1 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_8e6fb737493b130b_p2 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_8e6fb737493b130b_p3 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_8e6fb737493b130b_p4 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_8e6fb737493b130b_p5 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_8e6fb737493b130b_p6 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty salto_art_8e6fb737493b130b_s6))))))))
  exact BrLaw.Evidencia.saltoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 salto_art_8e6fb737493b130b_fim (by decide +kernel)

-- LC 139/2021 | verificada_no_kernel | Salto na numeração de artigos: Art. 36 seguido de Art. 38
private def salto_art_dbf35506b3be37e3_c0 : String := "Art. 36. A limpeza de passeio fronteiriços a residências ou estabelecimentos\nserá de responsabilidade de seus proprietários ou ocupantes.\n\n"
private def salto_art_dbf35506b3be37e3_c1 : String := "Parágrafo único. A lavagem ou a varredura de passeios e sarjetas deverá ser\nefetuada em horário conveniente e de pouco trânsito.\n\n"
private def salto_art_dbf35506b3be37e3_c2 : String := "Ar. 37. É proibido, sob qualquer pretexto, impedir ou dificultar o livre\nescoamento das águas pelos canos, valas, sarjetas ou canais das vias públicas,\n"
private def salto_art_dbf35506b3be37e3_c3 : String := "danificando ou destruindo as referidas servidões.\n\n- 1\nSeção III |\n| 5 N\n\ndk Nel 17 4 A\ndA um, MUNICIPIO DE MARECHAL CÂNDIDO RONDON\nVe “2: 3 ESTADO DO PARANÁ\n\n"
private def salto_art_dbf35506b3be37e3_c4 : String := "Da Higiene das Habitações e Terrenos\n\nArt. 38. Todo o morador ou proprietário é obrigado a observar nas suas"
def salto_art_dbf35506b3be37e3_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2021-12-09;139", sourceId := 10486, snapshot := "txt/10486.txt", sha256 := "4b8086e29d3a70a8a6c050904711d866cd35dc2475f0953dacdfaba07f1773a6", trechoExato := "", inicio := 14347, fim := 15035, linhaInicio := 357, linhaFim := 377, ponteiroJson := "", trechoPartes := [salto_art_dbf35506b3be37e3_c0, salto_art_dbf35506b3be37e3_c1, salto_art_dbf35506b3be37e3_c2, salto_art_dbf35506b3be37e3_c3, salto_art_dbf35506b3be37e3_c4] }
private def salto_art_dbf35506b3be37e3_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 139, lineCount := 3, prevRefArt := false, prevRefSub := false }
private theorem salto_art_dbf35506b3be37e3_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial salto_art_dbf35506b3be37e3_c0 = some (salto_art_dbf35506b3be37e3_s0, [(.cabecalho .artigo 3600 false, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def salto_art_dbf35506b3be37e3_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 269, lineCount := 6, prevRefArt := false, prevRefSub := false }
private theorem salto_art_dbf35506b3be37e3_p1 : BrLaw.Evidencia.escanearParte salto_art_dbf35506b3be37e3_s0 salto_art_dbf35506b3be37e3_c1 = some (salto_art_dbf35506b3be37e3_s1, [(.cabecalho .paragrafo 1 false, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def salto_art_dbf35506b3be37e3_s2 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 421, lineCount := 8, prevRefArt := true, prevRefSub := false }
private theorem salto_art_dbf35506b3be37e3_p2 : BrLaw.Evidencia.escanearParte salto_art_dbf35506b3be37e3_s1 salto_art_dbf35506b3be37e3_c2 = some (salto_art_dbf35506b3be37e3_s2, [(.texto, false), (.texto, false)]) := by decide +kernel
private def salto_art_dbf35506b3be37e3_s3 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 580, lineCount := 18, prevRefArt := false, prevRefSub := false }
private theorem salto_art_dbf35506b3be37e3_p3 : BrLaw.Evidencia.escanearParte salto_art_dbf35506b3be37e3_s2 salto_art_dbf35506b3be37e3_c3 = some (salto_art_dbf35506b3be37e3_s3, [(.texto, false), (.texto, false), (.texto, false), (.texto, false), (.texto, false), (.texto, false), (.texto, false), (.texto, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def salto_art_dbf35506b3be37e3_s4 : BrLaw.Evidencia.CursorScan := { curFragsRev := [[Char.ofNat 115, Char.ofNat 97, Char.ofNat 117, Char.ofNat 115, Char.ofNat 32, Char.ofNat 115, Char.ofNat 97, Char.ofNat 110, Char.ofNat 32, Char.ofNat 114, Char.ofNat 97, Char.ofNat 118, Char.ofNat 114, Char.ofNat 101, Char.ofNat 115, Char.ofNat 98, Char.ofNat 111, Char.ofNat 32, Char.ofNat 97, Char.ofNat 32, Char.ofNat 111, Char.ofNat 100, Char.ofNat 97, Char.ofNat 103, Char.ofNat 105, Char.ofNat 114, Char.ofNat 98, Char.ofNat 111, Char.ofNat 32, Char.ofNat 233, Char.ofNat 32, Char.ofNat 111, Char.ofNat 105, Char.ofNat 114, Char.ofNat 225, Char.ofNat 116, Char.ofNat 101, Char.ofNat 105, Char.ofNat 114, Char.ofNat 112, Char.ofNat 111, Char.ofNat 114, Char.ofNat 112, Char.ofNat 32, Char.ofNat 117, Char.ofNat 111, Char.ofNat 32, Char.ofNat 114, Char.ofNat 111, Char.ofNat 100, Char.ofNat 97, Char.ofNat 114, Char.ofNat 111, Char.ofNat 109, Char.ofNat 32, Char.ofNat 111, Char.ofNat 32, Char.ofNat 111, Char.ofNat 100, Char.ofNat 111, Char.ofNat 84, Char.ofNat 32, Char.ofNat 46, Char.ofNat 56, Char.ofNat 51, Char.ofNat 32, Char.ofNat 46, Char.ofNat 116, Char.ofNat 114, Char.ofNat 65]], charCount := 688, lineCount := 20, prevRefArt := false, prevRefSub := false }
private theorem salto_art_dbf35506b3be37e3_p4 : BrLaw.Evidencia.escanearParte salto_art_dbf35506b3be37e3_s3 salto_art_dbf35506b3be37e3_c4 = some (salto_art_dbf35506b3be37e3_s4, [(.texto, false), (.texto, false)]) := by decide +kernel
private theorem salto_art_dbf35506b3be37e3_fim : BrLaw.Evidencia.finalizarScan salto_art_dbf35506b3be37e3_s4 = some (.cabecalho .artigo 3800 false, false) := by decide +kernel
theorem salto_art_dbf35506b3be37e3 : BrLaw.Evidencia.SaltoExtraidoConfere salto_art_dbf35506b3be37e3_evidencia .artigo 3600 3800 := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_dbf35506b3be37e3_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_dbf35506b3be37e3_p1 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_dbf35506b3be37e3_p2 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_dbf35506b3be37e3_p3 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_dbf35506b3be37e3_p4 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty salto_art_dbf35506b3be37e3_s4))))))
  exact BrLaw.Evidencia.saltoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 salto_art_dbf35506b3be37e3_fim (by decide +kernel)

end BrLaw.Achados.Mcr
