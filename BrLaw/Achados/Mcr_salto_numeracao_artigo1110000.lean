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

-- LO 4890/2016 | verificada_no_kernel | Salto na numeração de artigos: Art. 24 seguido de Art. 26
private def salto_art_1af2e6eb1593b42d_c0 : String := "Art. 24 - As famílias acolhedoras cadastradas no Programa Família\nAcolhedora,  têm a garantia do recebimento de subsídio financeiro, por criança ou\n"
private def salto_art_1af2e6eb1593b42d_c1 : String := "adolescente em acolhimento, bolsa auxilio conforme previsto na Lei do Programa.\n"
private def salto_art_1af2e6eb1593b42d_c2 : String := "adolescente às famílias acolhedoras durante o período de acolhimento sendo  Art. 25 - O subsídio financeiro será repassado por criança ou\n"
private def salto_art_1af2e6eb1593b42d_c3 : String := "subsidiado pela Secretaria Municipal de Assistência Social do Município de Marechal\nCândido Rondon.  . Quando a criança e/ou adolescente necessitar de cuidados\n"
private def salto_art_1af2e6eb1593b42d_c4 : String := "especiais, receberá o valor de 1 e ½ (uma e meia) bolsa auxílio, considerando as  § 1°\nseguintes situações:\n1 - Portadoras do vírus com HIV;\nII - Portadoras de neoplasia (Câncer);\n"
private def salto_art_1af2e6eb1593b42d_c5 : String := "III - pessoa com deficiência que não tenham condições de desenvolver\nas atividades da vida diária com autonomia;\n"
private def salto_art_1af2e6eb1593b42d_c6 : String := "IV - excepcionalmente, a critério da equipe interdisciplinar do Serviço,\ncrianças e adolescentes que convivem com doenças graves, degenerativas e\n"
private def salto_art_1af2e6eb1593b42d_c7 : String := "psiquiátricas.  § 2º. As situações elencadas nos Incisos do Art. 25 do § 1°, serão\ncomprovadas através de atestado expedido por médico especialista;\n"
private def salto_art_1af2e6eb1593b42d_c8 : String := "§ 3º. O pagamento do subsídio financeiro será feito mensalmente de\nacordo com as normas e procedimentos legais da Lei do Bolsa Auxílio, por meio de  da família\n"
private def salto_art_1af2e6eb1593b42d_c9 : String := "depósito bancário em conta corrente ou poupança em nome\nacolhedora, aberta para esse fim exclusivo.  § 4º. A prestação de subsídio financeiro se encerrará ao final do\nacolhimento.\n"
private def salto_art_1af2e6eb1593b42d_c10 : String := "Art. 26 - Os acolhidos que recebem o Benefício de Prestação"
def salto_art_1af2e6eb1593b42d_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2016-11-22;4890", sourceId := 8843, snapshot := "txt/8843.txt", sha256 := "cf6395f4e076ebc8fdb972264ffbc3aae4fd40011e36ff10ccc08d412e8467cb", trechoExato := "", inicio := 13479, fim := 14992, linhaInicio := 193, linhaFim := 214, ponteiroJson := "", trechoPartes := [salto_art_1af2e6eb1593b42d_c0, salto_art_1af2e6eb1593b42d_c1, salto_art_1af2e6eb1593b42d_c2, salto_art_1af2e6eb1593b42d_c3, salto_art_1af2e6eb1593b42d_c4, salto_art_1af2e6eb1593b42d_c5, salto_art_1af2e6eb1593b42d_c6, salto_art_1af2e6eb1593b42d_c7, salto_art_1af2e6eb1593b42d_c8, salto_art_1af2e6eb1593b42d_c9, salto_art_1af2e6eb1593b42d_c10] }
private def salto_art_1af2e6eb1593b42d_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 148, lineCount := 2, prevRefArt := false, prevRefSub := false }
private theorem salto_art_1af2e6eb1593b42d_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial salto_art_1af2e6eb1593b42d_c0 = some (salto_art_1af2e6eb1593b42d_s0, [(.cabecalho .artigo 2400 false, false), (.texto, false)]) := by decide +kernel
private def salto_art_1af2e6eb1593b42d_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 228, lineCount := 3, prevRefArt := false, prevRefSub := false }
private theorem salto_art_1af2e6eb1593b42d_p1 : BrLaw.Evidencia.escanearParte salto_art_1af2e6eb1593b42d_s0 salto_art_1af2e6eb1593b42d_c1 = some (salto_art_1af2e6eb1593b42d_s1, [(.texto, false)]) := by decide +kernel
private def salto_art_1af2e6eb1593b42d_s2 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 366, lineCount := 4, prevRefArt := false, prevRefSub := false }
private theorem salto_art_1af2e6eb1593b42d_p2 : BrLaw.Evidencia.escanearParte salto_art_1af2e6eb1593b42d_s1 salto_art_1af2e6eb1593b42d_c2 = some (salto_art_1af2e6eb1593b42d_s2, [(.texto, false)]) := by decide +kernel
private def salto_art_1af2e6eb1593b42d_s3 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 526, lineCount := 6, prevRefArt := false, prevRefSub := false }
private theorem salto_art_1af2e6eb1593b42d_p3 : BrLaw.Evidencia.escanearParte salto_art_1af2e6eb1593b42d_s2 salto_art_1af2e6eb1593b42d_c3 = some (salto_art_1af2e6eb1593b42d_s3, [(.texto, false), (.texto, false)]) := by decide +kernel
private def salto_art_1af2e6eb1593b42d_s4 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 706, lineCount := 10, prevRefArt := false, prevRefSub := false }
private theorem salto_art_1af2e6eb1593b42d_p4 : BrLaw.Evidencia.escanearParte salto_art_1af2e6eb1593b42d_s3 salto_art_1af2e6eb1593b42d_c4 = some (salto_art_1af2e6eb1593b42d_s4, [(.texto, false), (.texto, false), (.texto, false), (.cabecalho .inciso 200 false, false)]) := by decide +kernel
private def salto_art_1af2e6eb1593b42d_s5 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 819, lineCount := 12, prevRefArt := false, prevRefSub := false }
private theorem salto_art_1af2e6eb1593b42d_p5 : BrLaw.Evidencia.escanearParte salto_art_1af2e6eb1593b42d_s4 salto_art_1af2e6eb1593b42d_c5 = some (salto_art_1af2e6eb1593b42d_s5, [(.cabecalho .inciso 300 false, false), (.texto, false)]) := by decide +kernel
private def salto_art_1af2e6eb1593b42d_s6 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 965, lineCount := 14, prevRefArt := true, prevRefSub := false }
private theorem salto_art_1af2e6eb1593b42d_p6 : BrLaw.Evidencia.escanearParte salto_art_1af2e6eb1593b42d_s5 salto_art_1af2e6eb1593b42d_c6 = some (salto_art_1af2e6eb1593b42d_s6, [(.cabecalho .inciso 400 false, false), (.texto, false)]) := by decide +kernel
private def salto_art_1af2e6eb1593b42d_s7 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 1114, lineCount := 16, prevRefArt := false, prevRefSub := false }
private theorem salto_art_1af2e6eb1593b42d_p7 : BrLaw.Evidencia.escanearParte salto_art_1af2e6eb1593b42d_s6 salto_art_1af2e6eb1593b42d_c7 = some (salto_art_1af2e6eb1593b42d_s7, [(.texto, false), (.texto, false)]) := by decide +kernel
private def salto_art_1af2e6eb1593b42d_s8 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 1274, lineCount := 18, prevRefArt := false, prevRefSub := false }
private theorem salto_art_1af2e6eb1593b42d_p8 : BrLaw.Evidencia.escanearParte salto_art_1af2e6eb1593b42d_s7 salto_art_1af2e6eb1593b42d_c8 = some (salto_art_1af2e6eb1593b42d_s8, [(.cabecalho .paragrafo 300 false, false), (.texto, false)]) := by decide +kernel
private def salto_art_1af2e6eb1593b42d_s9 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 1454, lineCount := 21, prevRefArt := false, prevRefSub := false }
private theorem salto_art_1af2e6eb1593b42d_p9 : BrLaw.Evidencia.escanearParte salto_art_1af2e6eb1593b42d_s8 salto_art_1af2e6eb1593b42d_c9 = some (salto_art_1af2e6eb1593b42d_s9, [(.texto, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def salto_art_1af2e6eb1593b42d_f10 : List Char := [Char.ofNat 111, Char.ofNat 227, Char.ofNat 231, Char.ofNat 97, Char.ofNat 116, Char.ofNat 115, Char.ofNat 101, Char.ofNat 114, Char.ofNat 80, Char.ofNat 32, Char.ofNat 101, Char.ofNat 100, Char.ofNat 32, Char.ofNat 111, Char.ofNat 105, Char.ofNat 99, Char.ofNat 237, Char.ofNat 102, Char.ofNat 101, Char.ofNat 110, Char.ofNat 101, Char.ofNat 66, Char.ofNat 32, Char.ofNat 111, Char.ofNat 32, Char.ofNat 109, Char.ofNat 101, Char.ofNat 98, Char.ofNat 101, Char.ofNat 99, Char.ofNat 101, Char.ofNat 114, Char.ofNat 32, Char.ofNat 101, Char.ofNat 117, Char.ofNat 113, Char.ofNat 32, Char.ofNat 115, Char.ofNat 111, Char.ofNat 100, Char.ofNat 105, Char.ofNat 104, Char.ofNat 108, Char.ofNat 111, Char.ofNat 99, Char.ofNat 97, Char.ofNat 32, Char.ofNat 115, Char.ofNat 79, Char.ofNat 32, Char.ofNat 45, Char.ofNat 32, Char.ofNat 54, Char.ofNat 50, Char.ofNat 32, Char.ofNat 46, Char.ofNat 116, Char.ofNat 114, Char.ofNat 65]
private def salto_art_1af2e6eb1593b42d_s10 : BrLaw.Evidencia.CursorScan := { curFragsRev := salto_art_1af2e6eb1593b42d_f10 :: salto_art_1af2e6eb1593b42d_s9.curFragsRev, charCount := 1513, lineCount := 21, prevRefArt := false, prevRefSub := false }
private theorem salto_art_1af2e6eb1593b42d_p10 : BrLaw.Evidencia.escanearParte salto_art_1af2e6eb1593b42d_s9 salto_art_1af2e6eb1593b42d_c10 = some (salto_art_1af2e6eb1593b42d_s10, []) :=
  BrLaw.Evidencia.escanearParte_sem_quebra (st := salto_art_1af2e6eb1593b42d_s9) (p := salto_art_1af2e6eb1593b42d_c10) (frag := salto_art_1af2e6eb1593b42d_f10) (n := 59) (by decide +kernel) rfl (by decide)
private theorem salto_art_1af2e6eb1593b42d_fim : BrLaw.Evidencia.finalizarScan salto_art_1af2e6eb1593b42d_s10 = some (.cabecalho .artigo 2600 false, false) := by decide +kernel
theorem salto_art_1af2e6eb1593b42d : BrLaw.Evidencia.SaltoExtraidoConfere salto_art_1af2e6eb1593b42d_evidencia .artigo 2400 2600 := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_1af2e6eb1593b42d_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_1af2e6eb1593b42d_p1 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_1af2e6eb1593b42d_p2 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_1af2e6eb1593b42d_p3 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_1af2e6eb1593b42d_p4 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_1af2e6eb1593b42d_p5 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_1af2e6eb1593b42d_p6 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_1af2e6eb1593b42d_p7 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_1af2e6eb1593b42d_p8 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_1af2e6eb1593b42d_p9 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_1af2e6eb1593b42d_p10 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty salto_art_1af2e6eb1593b42d_s10))))))))))))
  exact BrLaw.Evidencia.saltoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 salto_art_1af2e6eb1593b42d_fim (by decide +kernel)

end BrLaw.Achados.Mcr
