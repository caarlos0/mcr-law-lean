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

-- LO 4890/2016 | nao_verificada | Salto na numeração de artigos: Art. 14 seguido de Art. 16
def salto_art_333394493e29d0b9_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_anterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2016-11-22;4890", sourceId := 8843, snapshot := "txt/8843.txt", sha256 := "cf6395f4e076ebc8fdb972264ffbc3aae4fd40011e36ff10ccc08d412e8467cb", trechoExato := "Art. 14 - As famílias cadastradas receberão acompanhamento e  sobre", inicio := 9886, fim := 9953, linhaInicio := 142, linhaFim := 142, ponteiroJson := "" }, { papel := "artigo_posterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2016-11-22;4890", sourceId := 8843, snapshot := "txt/8843.txt", sha256 := "cf6395f4e076ebc8fdb972264ffbc3aae4fd40011e36ff10ccc08d412e8467cb", trechoExato := "Art. 16 - A família acolhedora poderá acolher apenas uma criança ou", inicio := 10343, fim := 10410, linhaInicio := 147, linhaFim := 147, ponteiroJson := "" }]
theorem salto_art_333394493e29d0b9 : BrLaw.Evidencia.RegraSobreDadosExtraidos salto_art_333394493e29d0b9_evidencias ((BrLaw.saltos [100, 200, 300, 400, 500, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1600, 1700, 1800, 2100, 2200, 2300, 2400, 2600, 2700, 2800, 2900, 3000]).contains (1400, 1600) = true) := by decide +kernel

-- LO 5023/2018 | verificada_no_kernel | Salto na numeração de artigos: Art. 52 seguido de Art. 54
private def salto_art_4b9ee25c22bed47c_c0 : String := "Art. 52. Os membros dos Conselhos Tutelares serão eleitos em sufrágio\nuniversal e direto, facultativo e secreto dos membros da comunidade local com domicílio\n"
private def salto_art_4b9ee25c22bed47c_c1 : String := "Processo Eleitoral do Conselho Municipal de Direitos da Criança e do Adolescente -  eleitoral no Município, em eleição realizada sob a coordenação da Comissão do\n"
private def salto_art_4b9ee25c22bed47c_c2 : String := "CMDCA, com apoio da Justiça Eleitoral e fiscalização do Ministério Público.\n"
private def salto_art_4b9ee25c22bed47c_c3 : String := "do Adolescente a definição dos locais de votação.  Parágrafo único - Cabe ao Conselho Municipal dos Direitos da Criança e\n"
private def salto_art_4b9ee25c22bed47c_c4 : String := "subsequente ao da eleição presidencial.  Art. 53. A eleição ocorrerá no primeiro domingo do mês de outubro do ano\n"
private def salto_art_4b9ee25c22bed47c_c5 : String := "Art. 54. A propaganda eleitoral será objeto de regulamentação específica"
def salto_art_4b9ee25c22bed47c_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2018-03-16;5023", sourceId := 9326, snapshot := "txt/9326.txt", sha256 := "1e3e54eb001b90c1edae13da5a30a0c1fcbb67cff661b07400591f627acf8870", trechoExato := "", inicio := 49231, fim := 49935, linhaInicio := 799, linhaFim := 805, ponteiroJson := "", trechoPartes := [salto_art_4b9ee25c22bed47c_c0, salto_art_4b9ee25c22bed47c_c1, salto_art_4b9ee25c22bed47c_c2, salto_art_4b9ee25c22bed47c_c3, salto_art_4b9ee25c22bed47c_c4, salto_art_4b9ee25c22bed47c_c5] }
private def salto_art_4b9ee25c22bed47c_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 158, lineCount := 2, prevRefArt := false, prevRefSub := false }
private theorem salto_art_4b9ee25c22bed47c_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial salto_art_4b9ee25c22bed47c_c0 = some (salto_art_4b9ee25c22bed47c_s0, [(.cabecalho .artigo 5200 false, false), (.texto, false)]) := by decide +kernel
private def salto_art_4b9ee25c22bed47c_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 320, lineCount := 3, prevRefArt := true, prevRefSub := true }
private theorem salto_art_4b9ee25c22bed47c_p1 : BrLaw.Evidencia.escanearParte salto_art_4b9ee25c22bed47c_s0 salto_art_4b9ee25c22bed47c_c1 = some (salto_art_4b9ee25c22bed47c_s1, [(.texto, false)]) := by decide +kernel
private def salto_art_4b9ee25c22bed47c_s2 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 396, lineCount := 4, prevRefArt := false, prevRefSub := false }
private theorem salto_art_4b9ee25c22bed47c_p2 : BrLaw.Evidencia.escanearParte salto_art_4b9ee25c22bed47c_s1 salto_art_4b9ee25c22bed47c_c2 = some (salto_art_4b9ee25c22bed47c_s2, [(.texto, false)]) := by decide +kernel
private def salto_art_4b9ee25c22bed47c_s3 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 518, lineCount := 5, prevRefArt := true, prevRefSub := false }
private theorem salto_art_4b9ee25c22bed47c_p3 : BrLaw.Evidencia.escanearParte salto_art_4b9ee25c22bed47c_s2 salto_art_4b9ee25c22bed47c_c3 = some (salto_art_4b9ee25c22bed47c_s3, [(.texto, false)]) := by decide +kernel
private def salto_art_4b9ee25c22bed47c_s4 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 632, lineCount := 6, prevRefArt := false, prevRefSub := false }
private theorem salto_art_4b9ee25c22bed47c_p4 : BrLaw.Evidencia.escanearParte salto_art_4b9ee25c22bed47c_s3 salto_art_4b9ee25c22bed47c_c4 = some (salto_art_4b9ee25c22bed47c_s4, [(.texto, false)]) := by decide +kernel
private def salto_art_4b9ee25c22bed47c_f5 : List Char := [Char.ofNat 97, Char.ofNat 99, Char.ofNat 105, Char.ofNat 102, Char.ofNat 237, Char.ofNat 99, Char.ofNat 101, Char.ofNat 112, Char.ofNat 115, Char.ofNat 101, Char.ofNat 32, Char.ofNat 111, Char.ofNat 227, Char.ofNat 231, Char.ofNat 97, Char.ofNat 116, Char.ofNat 110, Char.ofNat 101, Char.ofNat 109, Char.ofNat 97, Char.ofNat 108, Char.ofNat 117, Char.ofNat 103, Char.ofNat 101, Char.ofNat 114, Char.ofNat 32, Char.ofNat 101, Char.ofNat 100, Char.ofNat 32, Char.ofNat 111, Char.ofNat 116, Char.ofNat 101, Char.ofNat 106, Char.ofNat 98, Char.ofNat 111, Char.ofNat 32, Char.ofNat 225, Char.ofNat 114, Char.ofNat 101, Char.ofNat 115, Char.ofNat 32, Char.ofNat 108, Char.ofNat 97, Char.ofNat 114, Char.ofNat 111, Char.ofNat 116, Char.ofNat 105, Char.ofNat 101, Char.ofNat 108, Char.ofNat 101, Char.ofNat 32, Char.ofNat 97, Char.ofNat 100, Char.ofNat 110, Char.ofNat 97, Char.ofNat 103, Char.ofNat 97, Char.ofNat 112, Char.ofNat 111, Char.ofNat 114, Char.ofNat 112, Char.ofNat 32, Char.ofNat 65, Char.ofNat 32, Char.ofNat 46, Char.ofNat 52, Char.ofNat 53, Char.ofNat 32, Char.ofNat 46, Char.ofNat 116, Char.ofNat 114, Char.ofNat 65]
private def salto_art_4b9ee25c22bed47c_s5 : BrLaw.Evidencia.CursorScan := { curFragsRev := salto_art_4b9ee25c22bed47c_f5 :: salto_art_4b9ee25c22bed47c_s4.curFragsRev, charCount := 704, lineCount := 6, prevRefArt := false, prevRefSub := false }
private theorem salto_art_4b9ee25c22bed47c_p5 : BrLaw.Evidencia.escanearParte salto_art_4b9ee25c22bed47c_s4 salto_art_4b9ee25c22bed47c_c5 = some (salto_art_4b9ee25c22bed47c_s5, []) :=
  BrLaw.Evidencia.escanearParte_sem_quebra (st := salto_art_4b9ee25c22bed47c_s4) (p := salto_art_4b9ee25c22bed47c_c5) (frag := salto_art_4b9ee25c22bed47c_f5) (n := 72) (by decide +kernel) rfl (by decide)
private theorem salto_art_4b9ee25c22bed47c_fim : BrLaw.Evidencia.finalizarScan salto_art_4b9ee25c22bed47c_s5 = some (.cabecalho .artigo 5400 false, false) := by decide +kernel
theorem salto_art_4b9ee25c22bed47c : BrLaw.Evidencia.SaltoExtraidoConfere salto_art_4b9ee25c22bed47c_evidencia .artigo 5200 5400 := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_4b9ee25c22bed47c_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_4b9ee25c22bed47c_p1 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_4b9ee25c22bed47c_p2 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_4b9ee25c22bed47c_p3 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_4b9ee25c22bed47c_p4 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_4b9ee25c22bed47c_p5 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty salto_art_4b9ee25c22bed47c_s5)))))))
  exact BrLaw.Evidencia.saltoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 salto_art_4b9ee25c22bed47c_fim (by decide +kernel)

end BrLaw.Achados.Mcr
