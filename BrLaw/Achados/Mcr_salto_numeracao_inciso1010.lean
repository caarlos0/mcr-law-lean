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

-- LO 5632/2025 | verificada_no_kernel | Salto na numeração de incisos em Art. 8: III seguido de V
def salto_inc_127a9a606a9a6498_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2025-10-16;5632", sourceId := 11533, snapshot := "txt/11533.txt", sha256 := "5d1ce500acd9b8917cc6d671f87ed36a8494c50bb5ac7e3c958f61e6a4c6974b", trechoExato := "III - convocar as reuniões e sessões do Conselho;\nV - coordenar as sessões e reuniões do Conselho de acordo com a pauta;", inicio := 7548, fim := 7668, linhaInicio := 146, linhaFim := 147, ponteiroJson := "" }
theorem salto_inc_127a9a606a9a6498 : BrLaw.Evidencia.SaltoExtraidoConfere salto_inc_127a9a606a9a6498_evidencia .inciso 300 500 := by decide +kernel

-- LC 136/2021 | verificada_no_kernel | Salto na numeração de incisos em Art. 54, § 4º: III seguido de V
def salto_inc_234c056259af4fa3_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2021-12-09;136", sourceId := 10482, snapshot := "txt/10482.txt", sha256 := "c0a198fbeb44501e511e71f59d5fa18db3c50fbf8cdd4db9d82a357805fb4aae", trechoExato := "III - Certidão de inteiro teor do imóvel a ser loteado (30 dias);\nV - Certidão vintenária do imóvel a ser loteado;", inicio := 65022, fim := 65136, linhaInicio := 1115, linhaFim := 1116, ponteiroJson := "" }
theorem salto_inc_234c056259af4fa3 : BrLaw.Evidencia.SaltoExtraidoConfere salto_inc_234c056259af4fa3_evidencia .inciso 300 500 := by decide +kernel

-- LC 138/2021 | verificada_no_kernel | Salto na numeração de incisos em Art. 30: I seguido de III
def salto_inc_3e6048e2a2e4de2b_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2021-12-09;138", sourceId := 10492, snapshot := "txt/10492.txt", sha256 := "2fdf90c68ff83cd1c42fc7b5d2dc70f349a8b3fc21ec74de11bf12e9f897c057", trechoExato := "I - As partes existentes a conservar; \n11 - As partes a serem demolidas; \nIII - As partes a serem acrescidas; ", inicio := 47145, fim := 47255, linhaInicio := 796, linhaFim := 798, ponteiroJson := "" }
theorem salto_inc_3e6048e2a2e4de2b : BrLaw.Evidencia.SaltoExtraidoConfere salto_inc_3e6048e2a2e4de2b_evidencia .inciso 100 300 := by decide +kernel

-- LC 138/2021 | verificada_no_kernel | Salto na numeração de incisos em Art. 68: I seguido de IV
private def salto_inc_67508d6dfd8fed5a_c0 : String := "I - Tipo de corrente: intermitente ou pulsante; \n11- Energia máxima: 5 (cinco) joules; \nIII-Intervalo dos impulsos elétricos (média): 50 (cinquenta) impulsos/minuto; \n"
private def salto_inc_67508d6dfd8fed5a_c1 : String := "IV - Duração dos impulsos elétricos: menor que 0,001 segundos (10 "
def salto_inc_67508d6dfd8fed5a_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2021-12-09;138", sourceId := 10492, snapshot := "txt/10492.txt", sha256 := "2fdf90c68ff83cd1c42fc7b5d2dc70f349a8b3fc21ec74de11bf12e9f897c057", trechoExato := "", inicio := 73508, fim := 73741, linhaInicio := 1223, linhaFim := 1226, ponteiroJson := "", trechoPartes := [salto_inc_67508d6dfd8fed5a_c0, salto_inc_67508d6dfd8fed5a_c1] }
private def salto_inc_67508d6dfd8fed5a_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 167, lineCount := 3, prevRefArt := false, prevRefSub := false }
private theorem salto_inc_67508d6dfd8fed5a_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial salto_inc_67508d6dfd8fed5a_c0 = some (salto_inc_67508d6dfd8fed5a_s0, [(.cabecalho .inciso 100 false, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def salto_inc_67508d6dfd8fed5a_f1 : List Char := [Char.ofNat 32, Char.ofNat 48, Char.ofNat 49, Char.ofNat 40, Char.ofNat 32, Char.ofNat 115, Char.ofNat 111, Char.ofNat 100, Char.ofNat 110, Char.ofNat 117, Char.ofNat 103, Char.ofNat 101, Char.ofNat 115, Char.ofNat 32, Char.ofNat 49, Char.ofNat 48, Char.ofNat 48, Char.ofNat 44, Char.ofNat 48, Char.ofNat 32, Char.ofNat 101, Char.ofNat 117, Char.ofNat 113, Char.ofNat 32, Char.ofNat 114, Char.ofNat 111, Char.ofNat 110, Char.ofNat 101, Char.ofNat 109, Char.ofNat 32, Char.ofNat 58, Char.ofNat 115, Char.ofNat 111, Char.ofNat 99, Char.ofNat 105, Char.ofNat 114, Char.ofNat 116, Char.ofNat 233, Char.ofNat 108, Char.ofNat 101, Char.ofNat 32, Char.ofNat 115, Char.ofNat 111, Char.ofNat 115, Char.ofNat 108, Char.ofNat 117, Char.ofNat 112, Char.ofNat 109, Char.ofNat 105, Char.ofNat 32, Char.ofNat 115, Char.ofNat 111, Char.ofNat 100, Char.ofNat 32, Char.ofNat 111, Char.ofNat 227, Char.ofNat 231, Char.ofNat 97, Char.ofNat 114, Char.ofNat 117, Char.ofNat 68, Char.ofNat 32, Char.ofNat 45, Char.ofNat 32, Char.ofNat 86, Char.ofNat 73]
private def salto_inc_67508d6dfd8fed5a_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := salto_inc_67508d6dfd8fed5a_f1 :: salto_inc_67508d6dfd8fed5a_s0.curFragsRev, charCount := 233, lineCount := 3, prevRefArt := false, prevRefSub := false }
private theorem salto_inc_67508d6dfd8fed5a_p1 : BrLaw.Evidencia.escanearParte salto_inc_67508d6dfd8fed5a_s0 salto_inc_67508d6dfd8fed5a_c1 = some (salto_inc_67508d6dfd8fed5a_s1, []) :=
  BrLaw.Evidencia.escanearParte_sem_quebra (st := salto_inc_67508d6dfd8fed5a_s0) (p := salto_inc_67508d6dfd8fed5a_c1) (frag := salto_inc_67508d6dfd8fed5a_f1) (n := 66) (by decide +kernel) rfl (by decide)
private theorem salto_inc_67508d6dfd8fed5a_fim : BrLaw.Evidencia.finalizarScan salto_inc_67508d6dfd8fed5a_s1 = some (.cabecalho .inciso 400 false, false) := by decide +kernel
theorem salto_inc_67508d6dfd8fed5a : BrLaw.Evidencia.SaltoExtraidoConfere salto_inc_67508d6dfd8fed5a_evidencia .inciso 100 400 := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_inc_67508d6dfd8fed5a_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_inc_67508d6dfd8fed5a_p1 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty salto_inc_67508d6dfd8fed5a_s1)))
  exact BrLaw.Evidencia.saltoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 salto_inc_67508d6dfd8fed5a_fim (by decide +kernel)

-- LO 5720/2026 | verificada_no_kernel | Salto na numeração de incisos em Art. 64: III seguido de V
def salto_inc_7507ec5e2a7c5665_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2026-10-27;5720", sourceId := 15098, snapshot := "txt/15098.txt", sha256 := "458d043c9cd6c8de18d804ce90689041b9b33abe3dec0864ef3681918bdd134c", trechoExato := "III - a Lei Municipal n° 4.240, de 22 de dezembro de 2010; e\nV - as disposições normativas incompatíveis com esta Lei relativas à", inicio := 41465, fim := 41594, linhaInicio := 725, linhaFim := 726, ponteiroJson := "" }
theorem salto_inc_7507ec5e2a7c5665 : BrLaw.Evidencia.SaltoExtraidoConfere salto_inc_7507ec5e2a7c5665_evidencia .inciso 300 500 := by decide +kernel

-- LO 5720/2026 | verificada_no_kernel | Salto na numeração de incisos em Art. 9: III seguido de V
private def salto_inc_bf9ae549d1c927fd_c0 : String := "III - destinar recursos próprios ao FMAS e executar os recursos recebidos dos\ndemais entes, conforme plano, orçamento e deliberação do CMAS, quando exigível;\n"
private def salto_inc_bf9ae549d1c927fd_c1 : String := "V - custear e conceder benefícios eventuais, segundo esta  Lei,"
def salto_inc_bf9ae549d1c927fd_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2026-10-27;5720", sourceId := 15098, snapshot := "txt/15098.txt", sha256 := "458d043c9cd6c8de18d804ce90689041b9b33abe3dec0864ef3681918bdd134c", trechoExato := "", inicio := 6916, fim := 7137, linhaInicio := 133, linhaFim := 135, ponteiroJson := "", trechoPartes := [salto_inc_bf9ae549d1c927fd_c0, salto_inc_bf9ae549d1c927fd_c1] }
private def salto_inc_bf9ae549d1c927fd_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 158, lineCount := 2, prevRefArt := false, prevRefSub := false }
private theorem salto_inc_bf9ae549d1c927fd_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial salto_inc_bf9ae549d1c927fd_c0 = some (salto_inc_bf9ae549d1c927fd_s0, [(.cabecalho .inciso 300 false, false), (.texto, false)]) := by decide +kernel
private def salto_inc_bf9ae549d1c927fd_f1 : List Char := [Char.ofNat 44, Char.ofNat 105, Char.ofNat 101, Char.ofNat 76, Char.ofNat 32, Char.ofNat 32, Char.ofNat 97, Char.ofNat 116, Char.ofNat 115, Char.ofNat 101, Char.ofNat 32, Char.ofNat 111, Char.ofNat 100, Char.ofNat 110, Char.ofNat 117, Char.ofNat 103, Char.ofNat 101, Char.ofNat 115, Char.ofNat 32, Char.ofNat 44, Char.ofNat 115, Char.ofNat 105, Char.ofNat 97, Char.ofNat 117, Char.ofNat 116, Char.ofNat 110, Char.ofNat 101, Char.ofNat 118, Char.ofNat 101, Char.ofNat 32, Char.ofNat 115, Char.ofNat 111, Char.ofNat 105, Char.ofNat 99, Char.ofNat 237, Char.ofNat 102, Char.ofNat 101, Char.ofNat 110, Char.ofNat 101, Char.ofNat 98, Char.ofNat 32, Char.ofNat 114, Char.ofNat 101, Char.ofNat 100, Char.ofNat 101, Char.ofNat 99, Char.ofNat 110, Char.ofNat 111, Char.ofNat 99, Char.ofNat 32, Char.ofNat 101, Char.ofNat 32, Char.ofNat 114, Char.ofNat 97, Char.ofNat 101, Char.ofNat 116, Char.ofNat 115, Char.ofNat 117, Char.ofNat 99, Char.ofNat 32, Char.ofNat 45, Char.ofNat 32, Char.ofNat 86]
private def salto_inc_bf9ae549d1c927fd_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := salto_inc_bf9ae549d1c927fd_f1 :: salto_inc_bf9ae549d1c927fd_s0.curFragsRev, charCount := 221, lineCount := 2, prevRefArt := false, prevRefSub := false }
private theorem salto_inc_bf9ae549d1c927fd_p1 : BrLaw.Evidencia.escanearParte salto_inc_bf9ae549d1c927fd_s0 salto_inc_bf9ae549d1c927fd_c1 = some (salto_inc_bf9ae549d1c927fd_s1, []) :=
  BrLaw.Evidencia.escanearParte_sem_quebra (st := salto_inc_bf9ae549d1c927fd_s0) (p := salto_inc_bf9ae549d1c927fd_c1) (frag := salto_inc_bf9ae549d1c927fd_f1) (n := 63) (by decide +kernel) rfl (by decide)
private theorem salto_inc_bf9ae549d1c927fd_fim : BrLaw.Evidencia.finalizarScan salto_inc_bf9ae549d1c927fd_s1 = some (.cabecalho .inciso 500 false, false) := by decide +kernel
theorem salto_inc_bf9ae549d1c927fd : BrLaw.Evidencia.SaltoExtraidoConfere salto_inc_bf9ae549d1c927fd_evidencia .inciso 300 500 := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_inc_bf9ae549d1c927fd_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_inc_bf9ae549d1c927fd_p1 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty salto_inc_bf9ae549d1c927fd_s1)))
  exact BrLaw.Evidencia.saltoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 salto_inc_bf9ae549d1c927fd_fim (by decide +kernel)

-- LO 5239/2021 | verificada_no_kernel | Salto na numeração de incisos em Art. 11: I seguido de IV
private def salto_inc_c8b3f5d3d45f8e22_c0 : String := "I - renúncia;\n              I1 - ausência imotivada em 03 (três) reuniões consecutivas ou 05 (cinco)\nalternadas;\n"
private def salto_inc_c8b3f5d3d45f8e22_c1 : String := "              111- comportamento incompatível com a dignidade da função pública;\n              IV - grave ofensa às disposiçõesregimentais do órgão."
def salto_inc_c8b3f5d3d45f8e22_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2021-04-27;5239", sourceId := 10303, snapshot := "txt/10303.txt", sha256 := "066cb790deaaf4b7cdbc6d925c1ad167e5dcc6b7b6aa1136f2fcfb5e87f08aa0", trechoExato := "", inicio := 9797, fim := 10058, linhaInicio := 203, linhaFim := 207, ponteiroJson := "", trechoPartes := [salto_inc_c8b3f5d3d45f8e22_c0, salto_inc_c8b3f5d3d45f8e22_c1] }
private def salto_inc_c8b3f5d3d45f8e22_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 113, lineCount := 3, prevRefArt := false, prevRefSub := false }
private theorem salto_inc_c8b3f5d3d45f8e22_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial salto_inc_c8b3f5d3d45f8e22_c0 = some (salto_inc_c8b3f5d3d45f8e22_s0, [(.cabecalho .inciso 100 false, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def salto_inc_c8b3f5d3d45f8e22_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := [[Char.ofNat 46, Char.ofNat 111, Char.ofNat 227, Char.ofNat 103, Char.ofNat 114, Char.ofNat 243, Char.ofNat 32, Char.ofNat 111, Char.ofNat 100, Char.ofNat 32, Char.ofNat 115, Char.ofNat 105, Char.ofNat 97, Char.ofNat 116, Char.ofNat 110, Char.ofNat 101, Char.ofNat 109, Char.ofNat 105, Char.ofNat 103, Char.ofNat 101, Char.ofNat 114, Char.ofNat 115, Char.ofNat 101, Char.ofNat 245, Char.ofNat 231, Char.ofNat 105, Char.ofNat 115, Char.ofNat 111, Char.ofNat 112, Char.ofNat 115, Char.ofNat 105, Char.ofNat 100, Char.ofNat 32, Char.ofNat 115, Char.ofNat 224, Char.ofNat 32, Char.ofNat 97, Char.ofNat 115, Char.ofNat 110, Char.ofNat 101, Char.ofNat 102, Char.ofNat 111, Char.ofNat 32, Char.ofNat 101, Char.ofNat 118, Char.ofNat 97, Char.ofNat 114, Char.ofNat 103, Char.ofNat 32, Char.ofNat 45, Char.ofNat 32, Char.ofNat 86, Char.ofNat 73, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32]], charCount := 261, lineCount := 4, prevRefArt := false, prevRefSub := false }
private theorem salto_inc_c8b3f5d3d45f8e22_p1 : BrLaw.Evidencia.escanearParte salto_inc_c8b3f5d3d45f8e22_s0 salto_inc_c8b3f5d3d45f8e22_c1 = some (salto_inc_c8b3f5d3d45f8e22_s1, [(.texto, false)]) := by decide +kernel
private theorem salto_inc_c8b3f5d3d45f8e22_fim : BrLaw.Evidencia.finalizarScan salto_inc_c8b3f5d3d45f8e22_s1 = some (.cabecalho .inciso 400 false, false) := by decide +kernel
theorem salto_inc_c8b3f5d3d45f8e22 : BrLaw.Evidencia.SaltoExtraidoConfere salto_inc_c8b3f5d3d45f8e22_evidencia .inciso 100 400 := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_inc_c8b3f5d3d45f8e22_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_inc_c8b3f5d3d45f8e22_p1 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty salto_inc_c8b3f5d3d45f8e22_s1)))
  exact BrLaw.Evidencia.saltoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 salto_inc_c8b3f5d3d45f8e22_fim (by decide +kernel)

-- LC 135/2021 | nao_verificada | Salto na numeração de incisos em Art. 17, parágrafo único: I seguido de III
def salto_inc_defe1ee32ce50828_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "inciso_anterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2021-12-09;135", sourceId := 10478, snapshot := "txt/10478.txt", sha256 := "b50107359bfb98514a9461c209cdb34821b2002f030c6743e398fda5b3fb17dc", trechoExato := "I - Constituir áreas de menor densidade populacional de modo a atenuar o", inicio := 12546, fim := 12618, linhaInicio := 221, linhaFim := 221, ponteiroJson := "" }, { papel := "inciso_posterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2021-12-09;135", sourceId := 10478, snapshot := "txt/10478.txt", sha256 := "b50107359bfb98514a9461c209cdb34821b2002f030c6743e398fda5b3fb17dc", trechoExato := "III - Estar associado às Vias Coletoras e Vias Locais.", inicio := 12795, fim := 12849, linhaInicio := 225, linhaFim := 225, ponteiroJson := "" }]
theorem salto_inc_defe1ee32ce50828 : BrLaw.Evidencia.RegraSobreDadosExtraidos salto_inc_defe1ee32ce50828_evidencias ((BrLaw.saltos [100, 300]).contains (100, 300) = true) := by decide +kernel

end BrLaw.Achados.Mcr
