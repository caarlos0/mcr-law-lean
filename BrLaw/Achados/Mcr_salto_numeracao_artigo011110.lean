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

-- LO 3155/1998 | verificada_no_kernel | Salto na numeração de artigos: Art. 4 seguido de Art. 6
private def salto_art_81b80beae0b25c2f_c0 : String := "Artigo  4° -  Orçamento do Município de Marechal\nCândido Rondon, abrigará obrigatoriamente,  recursos  destinados\nao pagamento do serviço da dívida municipal.\nSEÇÃO II\n"
private def salto_art_81b80beae0b25c2f_c1 : String := "DAS RECEITAS MUNICIPAIS\nArtigo  - Constituem as receitas do Município de Ma-\nrechal  Cândido Rondon, as provenientes de:\nI - tributos de sua competência;\n"
private def salto_art_81b80beae0b25c2f_c2 : String := "II - atividades econômicas,  que possam vir a ser\nexecutadas;\nIII - transferências por força da Constituição;\nIV - convênios firmados com entidades governamentais e\n"
private def salto_art_81b80beae0b25c2f_c3 : String := "privadas, no âmbito estadual e federal;\nV - auxílios recebidos de entidades governamentais ou\nprivadas;\nVI - empréstimos e financiamentos para a execução de obras\n"
private def salto_art_81b80beae0b25c2f_c4 : String := "ou antecipação de receita de algum tributo ou serviço da administra-\nção municipal.\nArtigo 6º - Na estimativa das receitas considerar-se-á:"
def salto_art_81b80beae0b25c2f_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-06-09;3155", sourceId := 14566, snapshot := "txt/14566.txt", sha256 := "ac640691be9171316f588f1db8e8e38f9094b8bb8de1e591b0c7a1647c72f4dd", trechoExato := "", inicio := 1946, fim := 2735, linhaInicio := 46, linhaFim := 64, ponteiroJson := "", trechoPartes := [salto_art_81b80beae0b25c2f_c0, salto_art_81b80beae0b25c2f_c1, salto_art_81b80beae0b25c2f_c2, salto_art_81b80beae0b25c2f_c3, salto_art_81b80beae0b25c2f_c4] }
private def salto_art_81b80beae0b25c2f_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 168, lineCount := 4, prevRefArt := false, prevRefSub := false }
private theorem salto_art_81b80beae0b25c2f_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial salto_art_81b80beae0b25c2f_c0 = some (salto_art_81b80beae0b25c2f_s0, [(.cabecalho .artigo 400 false, false), (.texto, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def salto_art_81b80beae0b25c2f_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 322, lineCount := 8, prevRefArt := false, prevRefSub := false }
private theorem salto_art_81b80beae0b25c2f_p1 : BrLaw.Evidencia.escanearParte salto_art_81b80beae0b25c2f_s0 salto_art_81b80beae0b25c2f_c1 = some (salto_art_81b80beae0b25c2f_s1, [(.texto, false), (.texto, false), (.texto, false), (.cabecalho .inciso 100 false, false)]) := by decide +kernel
private def salto_art_81b80beae0b25c2f_s2 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 487, lineCount := 12, prevRefArt := true, prevRefSub := false }
private theorem salto_art_81b80beae0b25c2f_p2 : BrLaw.Evidencia.escanearParte salto_art_81b80beae0b25c2f_s1 salto_art_81b80beae0b25c2f_c2 = some (salto_art_81b80beae0b25c2f_s2, [(.cabecalho .inciso 200 false, false), (.texto, false), (.cabecalho .inciso 300 false, false), (.cabecalho .inciso 400 false, false)]) := by decide +kernel
private def salto_art_81b80beae0b25c2f_s3 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 650, lineCount := 16, prevRefArt := false, prevRefSub := false }
private theorem salto_art_81b80beae0b25c2f_p3 : BrLaw.Evidencia.escanearParte salto_art_81b80beae0b25c2f_s2 salto_art_81b80beae0b25c2f_c3 = some (salto_art_81b80beae0b25c2f_s3, [(.texto, false), (.cabecalho .inciso 500 false, false), (.texto, false), (.cabecalho .inciso 600 false, false)]) := by decide +kernel
private def salto_art_81b80beae0b25c2f_s4 : BrLaw.Evidencia.CursorScan := { curFragsRev := [[Char.ofNat 58, Char.ofNat 225, Char.ofNat 45, Char.ofNat 101, Char.ofNat 115, Char.ofNat 45, Char.ofNat 114, Char.ofNat 97, Char.ofNat 114, Char.ofNat 101, Char.ofNat 100, Char.ofNat 105, Char.ofNat 115, Char.ofNat 110, Char.ofNat 111, Char.ofNat 99, Char.ofNat 32, Char.ofNat 115, Char.ofNat 97, Char.ofNat 116, Char.ofNat 105, Char.ofNat 101, Char.ofNat 99, Char.ofNat 101, Char.ofNat 114, Char.ofNat 32, Char.ofNat 115, Char.ofNat 97, Char.ofNat 100, Char.ofNat 32, Char.ofNat 97, Char.ofNat 118, Char.ofNat 105, Char.ofNat 116, Char.ofNat 97, Char.ofNat 109, Char.ofNat 105, Char.ofNat 116, Char.ofNat 115, Char.ofNat 101, Char.ofNat 32, Char.ofNat 97, Char.ofNat 78, Char.ofNat 32, Char.ofNat 45, Char.ofNat 32, Char.ofNat 186, Char.ofNat 54, Char.ofNat 32, Char.ofNat 111, Char.ofNat 103, Char.ofNat 105, Char.ofNat 116, Char.ofNat 114, Char.ofNat 65]], charCount := 789, lineCount := 18, prevRefArt := false, prevRefSub := false }
private theorem salto_art_81b80beae0b25c2f_p4 : BrLaw.Evidencia.escanearParte salto_art_81b80beae0b25c2f_s3 salto_art_81b80beae0b25c2f_c4 = some (salto_art_81b80beae0b25c2f_s4, [(.texto, false), (.texto, false)]) := by decide +kernel
private theorem salto_art_81b80beae0b25c2f_fim : BrLaw.Evidencia.finalizarScan salto_art_81b80beae0b25c2f_s4 = some (.cabecalho .artigo 600 false, false) := by decide +kernel
theorem salto_art_81b80beae0b25c2f : BrLaw.Evidencia.SaltoExtraidoConfere salto_art_81b80beae0b25c2f_evidencia .artigo 400 600 := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_81b80beae0b25c2f_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_81b80beae0b25c2f_p1 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_81b80beae0b25c2f_p2 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_81b80beae0b25c2f_p3 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_81b80beae0b25c2f_p4 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty salto_art_81b80beae0b25c2f_s4))))))
  exact BrLaw.Evidencia.saltoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 salto_art_81b80beae0b25c2f_fim (by decide +kernel)

-- LO 5186/2020 | nao_verificada | Salto na numeração de artigos: Art. 2 seguido de Art. 4
def salto_art_a498a83aa1760abd_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_anterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-07-21;5186", sourceId := 10077, snapshot := "txt/10077.txt", sha256 := "3b948e00de55299780b0e34fbb3f79e750540521d3d5da68741bdd5998c61f39", trechoExato := "Art. 2º Durante o acesso à base de dados deverão constar, para fins de", inicio := 662, fim := 732, linhaInicio := 22, linhaFim := 22, ponteiroJson := "" }, { papel := "artigo_posterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-07-21;5186", sourceId := 10077, snapshot := "txt/10077.txt", sha256 := "3b948e00de55299780b0e34fbb3f79e750540521d3d5da68741bdd5998c61f39", trechoExato := "Art. 4º Esta Lei entra em vigor na data da sua publicação.", inicio := 1529, fim := 1587, linhaInicio := 49, linhaFim := 49, ponteiroJson := "" }]
theorem salto_art_a498a83aa1760abd : BrLaw.Evidencia.RegraSobreDadosExtraidos salto_art_a498a83aa1760abd_evidencias ((BrLaw.saltos [100, 200, 400]).contains (200, 400) = true) := by decide +kernel

end BrLaw.Achados.Mcr
