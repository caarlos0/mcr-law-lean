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

-- LO 5486/2023 | verificada_no_kernel | Salto na numeração de artigos: Art. 1 seguido de Art. 3
private def salto_art_5f33cabae929f36a_c0 : String := "Art. 1º Fica o Chefe do Poder Executivo autorizado a ceder em uso, para o\nCentro Ornitológico Oeste Paranaense, inscrito no CNPJ sob nº 13.734.382/0001-29, pelo\n"
private def salto_art_5f33cabae929f36a_c1 : String := "prazo de 20 (vinte) anos, os lotes abaixo especificados, sem benfeitorias, para uso exclusivo\ne permanente das atividades da associação:\n\n"
private def salto_art_5f33cabae929f36a_c2 : String := "|- Lote Urbano nº 12, da Quadra nº 03, no Loteamento Sabiá, com área\nde 624,48 m? (seiscentos e vinte e quatro metros quadrados e quarenta e oito decímetros\n"
private def salto_art_5f33cabae929f36a_c3 : String := "quadrados), matriculada junto ao CRI deste Município, sob o nº 41.358, Ficha nº 01, Livro nº\n02, com as seguintes confrontações: NORDESTE com o Lote Urbano nº 02, numa extensão\n"
private def salto_art_5f33cabae929f36a_c4 : String := "de 12,00 metros lineares; SUDESTE com o Lote Urbano nº 11, numa extensão de 52,04 metros\nlineares; SUDOESTE com a Rua Américo Vespúcio, numa extensão de 12,00 metros lineares;\n"
private def salto_art_5f33cabae929f36a_c5 : String := "NOROESTE com o Lote Urbano nº 13, numa extensão de 52,04 metros lineares.\n\nH- Lote Urbano nº 13, da Quadra nº 03, no Loteamento Sabiá, com área\n"
private def salto_art_5f33cabae929f36a_c6 : String := "de 624,48 m? (seiscentos e vinte e quatro metros quadrados e quarenta e oito decímetros\nquadrados), matriculada junto ao CRI deste Município, sob o nº 41.359, Ficha nº 01, Livro nº\n"
private def salto_art_5f33cabae929f36a_c7 : String := "02, com as seguintes confrontações: NORDESTE com o Lote Urbano nº 01, numa extensão\nde 12,00 metros lineares; SUDESTE com o Lote Urbano nº 12, numa extensão de 52,04 metros\n"
private def salto_art_5f33cabae929f36a_c8 : String := "lineares; SUDOESTE com a Rua Américo Vespúcio, numa extensão de 12,00 metros lineares;\nNOROESTE com a Chácara nº 15, numa extensão de 52,04 metros lineares.\n\n"
private def salto_art_5f33cabae929f36a_c9 : String := "Ar. 2º O imóvel a que se refere o Artigo anterior destina-se para o fim\nespecífico de construção do salão de eventos, visando o desenvolvimento das atividades\n"
private def salto_art_5f33cabae929f36a_c10 : String := "correlatas a associação, conforme Estatuto Social, vedada qualquer outra utilização.\n\nParágrafo único. O início da construção deverá se dar em até 02 (dois) anos,\n"
private def salto_art_5f33cabae929f36a_c11 : String := "a contar da data da assinatura do Termo, podendo ser prorrogado por igual período, a\ncritério da administração municipal, mediante solicitação prévia.\n\n"
private def salto_art_5f33cabae929f36a_c12 : String := "Art. 3º A cessão será efetivada através de Termo apropriado, no qual"
def salto_art_5f33cabae929f36a_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2023-12-19;5486", sourceId := 11068, snapshot := "txt/11068.txt", sha256 := "5c543065f95131e2f066174036d455e2d6c1e8255acdc17e13fecd3082edea28", trechoExato := "", inicio := 331, fim := 2338, linhaInicio := 12, linhaFim := 41, ponteiroJson := "", trechoPartes := [salto_art_5f33cabae929f36a_c0, salto_art_5f33cabae929f36a_c1, salto_art_5f33cabae929f36a_c2, salto_art_5f33cabae929f36a_c3, salto_art_5f33cabae929f36a_c4, salto_art_5f33cabae929f36a_c5, salto_art_5f33cabae929f36a_c6, salto_art_5f33cabae929f36a_c7, salto_art_5f33cabae929f36a_c8, salto_art_5f33cabae929f36a_c9, salto_art_5f33cabae929f36a_c10, salto_art_5f33cabae929f36a_c11, salto_art_5f33cabae929f36a_c12] }
private def salto_art_5f33cabae929f36a_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 161, lineCount := 2, prevRefArt := true, prevRefSub := true }
private theorem salto_art_5f33cabae929f36a_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial salto_art_5f33cabae929f36a_c0 = some (salto_art_5f33cabae929f36a_s0, [(.cabecalho .artigo 100 false, false), (.texto, false)]) := by decide +kernel
private def salto_art_5f33cabae929f36a_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 299, lineCount := 5, prevRefArt := false, prevRefSub := false }
private theorem salto_art_5f33cabae929f36a_p1 : BrLaw.Evidencia.escanearParte salto_art_5f33cabae929f36a_s0 salto_art_5f33cabae929f36a_c1 = some (salto_art_5f33cabae929f36a_s1, [(.texto, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def salto_art_5f33cabae929f36a_s2 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 456, lineCount := 7, prevRefArt := false, prevRefSub := false }
private theorem salto_art_5f33cabae929f36a_p2 : BrLaw.Evidencia.escanearParte salto_art_5f33cabae929f36a_s1 salto_art_5f33cabae929f36a_c2 = some (salto_art_5f33cabae929f36a_s2, [(.texto, false), (.texto, false)]) := by decide +kernel
private def salto_art_5f33cabae929f36a_s3 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 633, lineCount := 9, prevRefArt := false, prevRefSub := false }
private theorem salto_art_5f33cabae929f36a_p3 : BrLaw.Evidencia.escanearParte salto_art_5f33cabae929f36a_s2 salto_art_5f33cabae929f36a_c3 = some (salto_art_5f33cabae929f36a_s3, [(.texto, false), (.texto, false)]) := by decide +kernel
private def salto_art_5f33cabae929f36a_s4 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 809, lineCount := 11, prevRefArt := false, prevRefSub := false }
private theorem salto_art_5f33cabae929f36a_p4 : BrLaw.Evidencia.escanearParte salto_art_5f33cabae929f36a_s3 salto_art_5f33cabae929f36a_c4 = some (salto_art_5f33cabae929f36a_s4, [(.texto, false), (.texto, false)]) := by decide +kernel
private def salto_art_5f33cabae929f36a_s5 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 953, lineCount := 14, prevRefArt := false, prevRefSub := false }
private theorem salto_art_5f33cabae929f36a_p5 : BrLaw.Evidencia.escanearParte salto_art_5f33cabae929f36a_s4 salto_art_5f33cabae929f36a_c5 = some (salto_art_5f33cabae929f36a_s5, [(.texto, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def salto_art_5f33cabae929f36a_s6 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 1134, lineCount := 16, prevRefArt := false, prevRefSub := false }
private theorem salto_art_5f33cabae929f36a_p6 : BrLaw.Evidencia.escanearParte salto_art_5f33cabae929f36a_s5 salto_art_5f33cabae929f36a_c6 = some (salto_art_5f33cabae929f36a_s6, [(.texto, false), (.texto, false)]) := by decide +kernel
private def salto_art_5f33cabae929f36a_s7 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 1307, lineCount := 18, prevRefArt := false, prevRefSub := false }
private theorem salto_art_5f33cabae929f36a_p7 : BrLaw.Evidencia.escanearParte salto_art_5f33cabae929f36a_s6 salto_art_5f33cabae929f36a_c7 = some (salto_art_5f33cabae929f36a_s7, [(.texto, false), (.texto, false)]) := by decide +kernel
private def salto_art_5f33cabae929f36a_s8 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 1465, lineCount := 21, prevRefArt := false, prevRefSub := false }
private theorem salto_art_5f33cabae929f36a_p8 : BrLaw.Evidencia.escanearParte salto_art_5f33cabae929f36a_s7 salto_art_5f33cabae929f36a_c8 = some (salto_art_5f33cabae929f36a_s8, [(.texto, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def salto_art_5f33cabae929f36a_s9 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 1624, lineCount := 23, prevRefArt := false, prevRefSub := false }
private theorem salto_art_5f33cabae929f36a_p9 : BrLaw.Evidencia.escanearParte salto_art_5f33cabae929f36a_s8 salto_art_5f33cabae929f36a_c9 = some (salto_art_5f33cabae929f36a_s9, [(.texto, false), (.texto, false)]) := by decide +kernel
private def salto_art_5f33cabae929f36a_s10 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 1787, lineCount := 26, prevRefArt := true, prevRefSub := false }
private theorem salto_art_5f33cabae929f36a_p10 : BrLaw.Evidencia.escanearParte salto_art_5f33cabae929f36a_s9 salto_art_5f33cabae929f36a_c10 = some (salto_art_5f33cabae929f36a_s10, [(.texto, false), (.texto, false), (.cabecalho .paragrafo 1 false, false)]) := by decide +kernel
private def salto_art_5f33cabae929f36a_s11 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 1939, lineCount := 29, prevRefArt := false, prevRefSub := false }
private theorem salto_art_5f33cabae929f36a_p11 : BrLaw.Evidencia.escanearParte salto_art_5f33cabae929f36a_s10 salto_art_5f33cabae929f36a_c11 = some (salto_art_5f33cabae929f36a_s11, [(.texto, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def salto_art_5f33cabae929f36a_f12 : List Char := [Char.ofNat 108, Char.ofNat 97, Char.ofNat 117, Char.ofNat 113, Char.ofNat 32, Char.ofNat 111, Char.ofNat 110, Char.ofNat 32, Char.ofNat 44, Char.ofNat 111, Char.ofNat 100, Char.ofNat 97, Char.ofNat 105, Char.ofNat 114, Char.ofNat 112, Char.ofNat 111, Char.ofNat 114, Char.ofNat 112, Char.ofNat 97, Char.ofNat 32, Char.ofNat 111, Char.ofNat 109, Char.ofNat 114, Char.ofNat 101, Char.ofNat 84, Char.ofNat 32, Char.ofNat 101, Char.ofNat 100, Char.ofNat 32, Char.ofNat 115, Char.ofNat 233, Char.ofNat 118, Char.ofNat 97, Char.ofNat 114, Char.ofNat 116, Char.ofNat 97, Char.ofNat 32, Char.ofNat 97, Char.ofNat 100, Char.ofNat 97, Char.ofNat 118, Char.ofNat 105, Char.ofNat 116, Char.ofNat 101, Char.ofNat 102, Char.ofNat 101, Char.ofNat 32, Char.ofNat 225, Char.ofNat 114, Char.ofNat 101, Char.ofNat 115, Char.ofNat 32, Char.ofNat 111, Char.ofNat 227, Char.ofNat 115, Char.ofNat 115, Char.ofNat 101, Char.ofNat 99, Char.ofNat 32, Char.ofNat 65, Char.ofNat 32, Char.ofNat 186, Char.ofNat 51, Char.ofNat 32, Char.ofNat 46, Char.ofNat 116, Char.ofNat 114, Char.ofNat 65]
private def salto_art_5f33cabae929f36a_s12 : BrLaw.Evidencia.CursorScan := { curFragsRev := salto_art_5f33cabae929f36a_f12 :: salto_art_5f33cabae929f36a_s11.curFragsRev, charCount := 2007, lineCount := 29, prevRefArt := false, prevRefSub := false }
private theorem salto_art_5f33cabae929f36a_p12 : BrLaw.Evidencia.escanearParte salto_art_5f33cabae929f36a_s11 salto_art_5f33cabae929f36a_c12 = some (salto_art_5f33cabae929f36a_s12, []) :=
  BrLaw.Evidencia.escanearParte_sem_quebra (st := salto_art_5f33cabae929f36a_s11) (p := salto_art_5f33cabae929f36a_c12) (frag := salto_art_5f33cabae929f36a_f12) (n := 68) (by decide +kernel) rfl (by decide)
private theorem salto_art_5f33cabae929f36a_fim : BrLaw.Evidencia.finalizarScan salto_art_5f33cabae929f36a_s12 = some (.cabecalho .artigo 300 false, false) := by decide +kernel
theorem salto_art_5f33cabae929f36a : BrLaw.Evidencia.SaltoExtraidoConfere salto_art_5f33cabae929f36a_evidencia .artigo 100 300 := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_5f33cabae929f36a_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_5f33cabae929f36a_p1 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_5f33cabae929f36a_p2 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_5f33cabae929f36a_p3 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_5f33cabae929f36a_p4 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_5f33cabae929f36a_p5 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_5f33cabae929f36a_p6 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_5f33cabae929f36a_p7 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_5f33cabae929f36a_p8 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_5f33cabae929f36a_p9 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_5f33cabae929f36a_p10 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_5f33cabae929f36a_p11 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_5f33cabae929f36a_p12 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty salto_art_5f33cabae929f36a_s12))))))))))))))
  exact BrLaw.Evidencia.saltoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 salto_art_5f33cabae929f36a_fim (by decide +kernel)

end BrLaw.Achados.Mcr
