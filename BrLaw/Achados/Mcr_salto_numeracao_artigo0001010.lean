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

-- LO 5531/2024 | verificada_no_kernel | Salto na numeração de artigos: Art. 1 seguido de Art. 4
private def salto_art_26268cfbce90c7d4_c0 : String := "Art. 1º Fica o Chefe do Executivo Municipal autorizado a alterar a programação\nconstante dos Anexos | e Il, do Plano Plurianual, o Anexo da Lei de Diretrizes Orçamentárias —\n"
private def salto_art_26268cfbce90c7d4_c1 : String := "LDO e o cronograma de desembolso, para o corrente exercício.\n\nArt, 2º Fica igualmente o Chefe do Executivo Municipal autorizado a abrir, no\n"
private def salto_art_26268cfbce90c7d4_c2 : String := "corrente exercício, um Crédito Adicional Especial, no valor de até R$ 40.000,00 (quarenta mil\nreais), de acordo com a seguinte classificação:\n\n02.000 — PODER EXECUTIVO\n"
private def salto_art_26268cfbce90c7d4_c3 : String := "02.007 - Secretaria Municipal de Esporte e Lazer\n02.007.27.811.0020.2023 —- Promover e participar de competições oficiais,\namadoras e atividades de lazer\n"
private def salto_art_26268cfbce90c7d4_c4 : String := "4.0.00.00.0000 — DESPESAS DE CAPITAL\n4.4.00.00.0000 - Investimentos\n4.4.50.00.0000 — Transf. a instituições privada s/ fins lucrativos\n"
private def salto_art_26268cfbce90c7d4_c5 : String := "4.4.50.42.0000 — Auxílios - Fonte O0O eereererasrreneesasa cesta sect — 40,000,00\nSom O uermrerereereeerenerrarensesensereremrereareresearereamereecereneaee RD 40.000,00\n"
private def salto_art_26268cfbce90c7d4_c6 : String := "Ar. 3º Servirá de recurso para a cobertura do Crédito Adicional Especial, de que\n= trata o Artigo anterior, na forma do Artigo 43, 8 1º, Inciso |, da Lei Federal nº 4.320, de 17 de\n"
private def salto_art_26268cfbce90c7d4_c7 : String := "março de 1964, recursos provenientes do Superávit Financeiro, Fonte 000, no valor de R$\n40.000,00 (quarenta mil reais).\nArt. 4º Esta Lei entra em vigor na data da sua publicação."
def salto_art_26268cfbce90c7d4_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2024-08-21;5531", sourceId := 11231, snapshot := "txt/11231.txt", sha256 := "ec081ec296342d8ea8dd178689001ec2a38d7695e19676c1d673c3363e6825c0", trechoExato := "", inicio := 304, fim := 1604, linhaInicio := 10, linhaFim := 31, ponteiroJson := "", trechoPartes := [salto_art_26268cfbce90c7d4_c0, salto_art_26268cfbce90c7d4_c1, salto_art_26268cfbce90c7d4_c2, salto_art_26268cfbce90c7d4_c3, salto_art_26268cfbce90c7d4_c4, salto_art_26268cfbce90c7d4_c5, salto_art_26268cfbce90c7d4_c6, salto_art_26268cfbce90c7d4_c7] }
private def salto_art_26268cfbce90c7d4_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 174, lineCount := 2, prevRefArt := false, prevRefSub := false }
private theorem salto_art_26268cfbce90c7d4_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial salto_art_26268cfbce90c7d4_c0 = some (salto_art_26268cfbce90c7d4_s0, [(.cabecalho .artigo 100 false, false), (.texto, false)]) := by decide +kernel
private def salto_art_26268cfbce90c7d4_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 314, lineCount := 5, prevRefArt := true, prevRefSub := true }
private theorem salto_art_26268cfbce90c7d4_p1 : BrLaw.Evidencia.escanearParte salto_art_26268cfbce90c7d4_s0 salto_art_26268cfbce90c7d4_c1 = some (salto_art_26268cfbce90c7d4_s1, [(.texto, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def salto_art_26268cfbce90c7d4_s2 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 482, lineCount := 9, prevRefArt := false, prevRefSub := false }
private theorem salto_art_26268cfbce90c7d4_p2 : BrLaw.Evidencia.escanearParte salto_art_26268cfbce90c7d4_s1 salto_art_26268cfbce90c7d4_c2 = some (salto_art_26268cfbce90c7d4_s2, [(.texto, false), (.texto, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def salto_art_26268cfbce90c7d4_s3 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 636, lineCount := 12, prevRefArt := false, prevRefSub := false }
private theorem salto_art_26268cfbce90c7d4_p3 : BrLaw.Evidencia.escanearParte salto_art_26268cfbce90c7d4_s2 salto_art_26268cfbce90c7d4_c3 = some (salto_art_26268cfbce90c7d4_s3, [(.texto, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def salto_art_26268cfbce90c7d4_s4 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 771, lineCount := 15, prevRefArt := false, prevRefSub := false }
private theorem salto_art_26268cfbce90c7d4_p4 : BrLaw.Evidencia.escanearParte salto_art_26268cfbce90c7d4_s3 salto_art_26268cfbce90c7d4_c4 = some (salto_art_26268cfbce90c7d4_s4, [(.texto, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def salto_art_26268cfbce90c7d4_s5 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 941, lineCount := 17, prevRefArt := false, prevRefSub := false }
private theorem salto_art_26268cfbce90c7d4_p5 : BrLaw.Evidencia.escanearParte salto_art_26268cfbce90c7d4_s4 salto_art_26268cfbce90c7d4_c5 = some (salto_art_26268cfbce90c7d4_s5, [(.texto, false), (.texto, false)]) := by decide +kernel
private def salto_art_26268cfbce90c7d4_s6 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 1122, lineCount := 19, prevRefArt := false, prevRefSub := false }
private theorem salto_art_26268cfbce90c7d4_p6 : BrLaw.Evidencia.escanearParte salto_art_26268cfbce90c7d4_s5 salto_art_26268cfbce90c7d4_c6 = some (salto_art_26268cfbce90c7d4_s6, [(.texto, false), (.texto, false)]) := by decide +kernel
private def salto_art_26268cfbce90c7d4_s7 : BrLaw.Evidencia.CursorScan := { curFragsRev := [[Char.ofNat 46, Char.ofNat 111, Char.ofNat 227, Char.ofNat 231, Char.ofNat 97, Char.ofNat 99, Char.ofNat 105, Char.ofNat 108, Char.ofNat 98, Char.ofNat 117, Char.ofNat 112, Char.ofNat 32, Char.ofNat 97, Char.ofNat 117, Char.ofNat 115, Char.ofNat 32, Char.ofNat 97, Char.ofNat 100, Char.ofNat 32, Char.ofNat 97, Char.ofNat 116, Char.ofNat 97, Char.ofNat 100, Char.ofNat 32, Char.ofNat 97, Char.ofNat 110, Char.ofNat 32, Char.ofNat 114, Char.ofNat 111, Char.ofNat 103, Char.ofNat 105, Char.ofNat 118, Char.ofNat 32, Char.ofNat 109, Char.ofNat 101, Char.ofNat 32, Char.ofNat 97, Char.ofNat 114, Char.ofNat 116, Char.ofNat 110, Char.ofNat 101, Char.ofNat 32, Char.ofNat 105, Char.ofNat 101, Char.ofNat 76, Char.ofNat 32, Char.ofNat 97, Char.ofNat 116, Char.ofNat 115, Char.ofNat 69, Char.ofNat 32, Char.ofNat 186, Char.ofNat 52, Char.ofNat 32, Char.ofNat 46, Char.ofNat 116, Char.ofNat 114, Char.ofNat 65]], charCount := 1300, lineCount := 21, prevRefArt := false, prevRefSub := false }
private theorem salto_art_26268cfbce90c7d4_p7 : BrLaw.Evidencia.escanearParte salto_art_26268cfbce90c7d4_s6 salto_art_26268cfbce90c7d4_c7 = some (salto_art_26268cfbce90c7d4_s7, [(.texto, false), (.texto, false)]) := by decide +kernel
private theorem salto_art_26268cfbce90c7d4_fim : BrLaw.Evidencia.finalizarScan salto_art_26268cfbce90c7d4_s7 = some (.cabecalho .artigo 400 false, false) := by decide +kernel
theorem salto_art_26268cfbce90c7d4 : BrLaw.Evidencia.SaltoExtraidoConfere salto_art_26268cfbce90c7d4_evidencia .artigo 100 400 := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_26268cfbce90c7d4_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_26268cfbce90c7d4_p1 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_26268cfbce90c7d4_p2 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_26268cfbce90c7d4_p3 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_26268cfbce90c7d4_p4 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_26268cfbce90c7d4_p5 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_26268cfbce90c7d4_p6 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_art_26268cfbce90c7d4_p7 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty salto_art_26268cfbce90c7d4_s7)))))))))
  exact BrLaw.Evidencia.saltoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 salto_art_26268cfbce90c7d4_fim (by decide +kernel)

end BrLaw.Achados.Mcr
