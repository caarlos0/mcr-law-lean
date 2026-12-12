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

-- LC 138/2021 | verificada_no_kernel | Salto na numeração de incisos em Art. 26: I seguido de IV
private def salto_inc_90bd32388453ad76_c0 : String := "I - A implantação da edificação no lote e respeito aos recuos laterais e \nfrontais; \n11 - A testar que as obras estejam sendo executadas dentro das disposições \n"
private def salto_inc_90bd32388453ad76_c1 : String := "deste Código, demais Leis pertinentes e de acordo com o projeto aprovado;J \n( 12 \n\nMUNiCíPIO DE MARECHAL CÂNDIDO RONDON ESTADO DO PARANÁ \n"
private def salto_inc_90bd32388453ad76_c2 : String := "111 - As soluções propostas para o Esgotamento Sanitário; \nIV - O cumprimento da Taxa de Permeabilidade prevista e, caso seja "
def salto_inc_90bd32388453ad76_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2021-12-09;138", sourceId := 10492, snapshot := "txt/10492.txt", sha256 := "2fdf90c68ff83cd1c42fc7b5d2dc70f349a8b3fc21ec74de11bf12e9f897c057", trechoExato := "", inicio := 30912, fim := 31337, linhaInicio := 519, linhaFim := 527, ponteiroJson := "", trechoPartes := [salto_inc_90bd32388453ad76_c0, salto_inc_90bd32388453ad76_c1, salto_inc_90bd32388453ad76_c2] }
private def salto_inc_90bd32388453ad76_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 161, lineCount := 3, prevRefArt := false, prevRefSub := false }
private theorem salto_inc_90bd32388453ad76_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial salto_inc_90bd32388453ad76_c0 = some (salto_inc_90bd32388453ad76_s0, [(.cabecalho .inciso 100 false, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def salto_inc_90bd32388453ad76_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 299, lineCount := 7, prevRefArt := false, prevRefSub := false }
private theorem salto_inc_90bd32388453ad76_p1 : BrLaw.Evidencia.escanearParte salto_inc_90bd32388453ad76_s0 salto_inc_90bd32388453ad76_c1 = some (salto_inc_90bd32388453ad76_s1, [(.texto, false), (.texto, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def salto_inc_90bd32388453ad76_s2 : BrLaw.Evidencia.CursorScan := { curFragsRev := [[Char.ofNat 32, Char.ofNat 97, Char.ofNat 106, Char.ofNat 101, Char.ofNat 115, Char.ofNat 32, Char.ofNat 111, Char.ofNat 115, Char.ofNat 97, Char.ofNat 99, Char.ofNat 32, Char.ofNat 44, Char.ofNat 101, Char.ofNat 32, Char.ofNat 97, Char.ofNat 116, Char.ofNat 115, Char.ofNat 105, Char.ofNat 118, Char.ofNat 101, Char.ofNat 114, Char.ofNat 112, Char.ofNat 32, Char.ofNat 101, Char.ofNat 100, Char.ofNat 97, Char.ofNat 100, Char.ofNat 105, Char.ofNat 108, Char.ofNat 105, Char.ofNat 98, Char.ofNat 97, Char.ofNat 101, Char.ofNat 109, Char.ofNat 114, Char.ofNat 101, Char.ofNat 80, Char.ofNat 32, Char.ofNat 101, Char.ofNat 100, Char.ofNat 32, Char.ofNat 97, Char.ofNat 120, Char.ofNat 97, Char.ofNat 84, Char.ofNat 32, Char.ofNat 97, Char.ofNat 100, Char.ofNat 32, Char.ofNat 111, Char.ofNat 116, Char.ofNat 110, Char.ofNat 101, Char.ofNat 109, Char.ofNat 105, Char.ofNat 114, Char.ofNat 112, Char.ofNat 109, Char.ofNat 117, Char.ofNat 99, Char.ofNat 32, Char.ofNat 79, Char.ofNat 32, Char.ofNat 45, Char.ofNat 32, Char.ofNat 86, Char.ofNat 73]], charCount := 425, lineCount := 8, prevRefArt := false, prevRefSub := false }
private theorem salto_inc_90bd32388453ad76_p2 : BrLaw.Evidencia.escanearParte salto_inc_90bd32388453ad76_s1 salto_inc_90bd32388453ad76_c2 = some (salto_inc_90bd32388453ad76_s2, [(.texto, false)]) := by decide +kernel
private theorem salto_inc_90bd32388453ad76_fim : BrLaw.Evidencia.finalizarScan salto_inc_90bd32388453ad76_s2 = some (.cabecalho .inciso 400 false, false) := by decide +kernel
theorem salto_inc_90bd32388453ad76 : BrLaw.Evidencia.SaltoExtraidoConfere salto_inc_90bd32388453ad76_evidencia .inciso 100 400 := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_inc_90bd32388453ad76_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_inc_90bd32388453ad76_p1 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_inc_90bd32388453ad76_p2 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty salto_inc_90bd32388453ad76_s2))))
  exact BrLaw.Evidencia.saltoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 salto_inc_90bd32388453ad76_fim (by decide +kernel)

-- LO 5239/2021 | verificada_no_kernel | Salto na numeração de incisos em Art. 2: I seguido de III
private def salto_inc_fa9473d40bf40de2_c0 : String := "I - colaborar com os demais órgãos da administração pública municipal no\nplanejamento e na execução de políticas públicas referentes à mulher, especialmente\n"
private def salto_inc_fa9473d40bf40de2_c1 : String := "nas áreas de saúde, prevenção à violência, educação, habitação, cultura e trabalho;\n             III - estimular, apoiar e desenvolver estudos, debates e campanhas"
def salto_inc_fa9473d40bf40de2_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2021-04-27;5239", sourceId := 10303, snapshot := "txt/10303.txt", sha256 := "066cb790deaaf4b7cdbc6d925c1ad167e5dcc6b7b6aa1136f2fcfb5e87f08aa0", trechoExato := "", inicio := 1324, fim := 1644, linhaInicio := 33, linhaFim := 36, ponteiroJson := "", trechoPartes := [salto_inc_fa9473d40bf40de2_c0, salto_inc_fa9473d40bf40de2_c1] }
private def salto_inc_fa9473d40bf40de2_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 157, lineCount := 2, prevRefArt := false, prevRefSub := false }
private theorem salto_inc_fa9473d40bf40de2_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial salto_inc_fa9473d40bf40de2_c0 = some (salto_inc_fa9473d40bf40de2_s0, [(.cabecalho .inciso 100 false, false), (.texto, false)]) := by decide +kernel
private def salto_inc_fa9473d40bf40de2_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := [[Char.ofNat 115, Char.ofNat 97, Char.ofNat 104, Char.ofNat 110, Char.ofNat 97, Char.ofNat 112, Char.ofNat 109, Char.ofNat 97, Char.ofNat 99, Char.ofNat 32, Char.ofNat 101, Char.ofNat 32, Char.ofNat 115, Char.ofNat 101, Char.ofNat 116, Char.ofNat 97, Char.ofNat 98, Char.ofNat 101, Char.ofNat 100, Char.ofNat 32, Char.ofNat 44, Char.ofNat 115, Char.ofNat 111, Char.ofNat 100, Char.ofNat 117, Char.ofNat 116, Char.ofNat 115, Char.ofNat 101, Char.ofNat 32, Char.ofNat 114, Char.ofNat 101, Char.ofNat 118, Char.ofNat 108, Char.ofNat 111, Char.ofNat 118, Char.ofNat 110, Char.ofNat 101, Char.ofNat 115, Char.ofNat 101, Char.ofNat 100, Char.ofNat 32, Char.ofNat 101, Char.ofNat 32, Char.ofNat 114, Char.ofNat 97, Char.ofNat 105, Char.ofNat 111, Char.ofNat 112, Char.ofNat 97, Char.ofNat 32, Char.ofNat 44, Char.ofNat 114, Char.ofNat 97, Char.ofNat 108, Char.ofNat 117, Char.ofNat 109, Char.ofNat 105, Char.ofNat 116, Char.ofNat 115, Char.ofNat 101, Char.ofNat 32, Char.ofNat 45, Char.ofNat 32, Char.ofNat 73, Char.ofNat 73, Char.ofNat 73, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32]], charCount := 320, lineCount := 3, prevRefArt := false, prevRefSub := false }
private theorem salto_inc_fa9473d40bf40de2_p1 : BrLaw.Evidencia.escanearParte salto_inc_fa9473d40bf40de2_s0 salto_inc_fa9473d40bf40de2_c1 = some (salto_inc_fa9473d40bf40de2_s1, [(.texto, false)]) := by decide +kernel
private theorem salto_inc_fa9473d40bf40de2_fim : BrLaw.Evidencia.finalizarScan salto_inc_fa9473d40bf40de2_s1 = some (.cabecalho .inciso 300 false, false) := by decide +kernel
theorem salto_inc_fa9473d40bf40de2 : BrLaw.Evidencia.SaltoExtraidoConfere salto_inc_fa9473d40bf40de2_evidencia .inciso 100 300 := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_inc_fa9473d40bf40de2_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_inc_fa9473d40bf40de2_p1 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty salto_inc_fa9473d40bf40de2_s1)))
  exact BrLaw.Evidencia.saltoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 salto_inc_fa9473d40bf40de2_fim (by decide +kernel)

-- LO 5643/2025 | verificada_no_kernel | Salto na numeração de incisos em Art. 6: III seguido de V
def salto_inc_fb486d30f7226ebd_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2025-11-27;5643", sourceId := 11574, snapshot := "txt/11574.txt", sha256 := "a56c5f7d265ef027a4780d18b3eb4d84f4b3bded699870929a666e2ccb45efef", trechoExato := "III - da Estrutura das Diretrizes Orçamentárias;\nV - das Receitas;", inicio := 4573, fim := 4639, linhaInicio := 78, linhaFim := 79, ponteiroJson := "" }
theorem salto_inc_fb486d30f7226ebd : BrLaw.Evidencia.SaltoExtraidoConfere salto_inc_fb486d30f7226ebd_evidencia .inciso 300 500 := by decide +kernel

end BrLaw.Achados.Mcr
