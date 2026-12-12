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

-- LO 5208/2020 | verificada_no_kernel | Art. 3 declara Parágrafo único e parágrafo numerado (LC 95/1998, art. 10, II)
private def par_conf_691d75cc6c43949a_c0 : String := "Art. 3° Os Secretários Municipais e o Procurador Geral ficam vinculados,\ncomo regra geral, ao regime de trabalho dos demais ocupantes de cargos em comissão.\n\n"
private def par_conf_691d75cc6c43949a_c1 : String := "             § 1 ° Os subsídios dos Secretários Municipais e do Procurador Geral, nos\ntermos do Art. 39, § 4° da Constituição Federal, não gozam de adicionais de\n"
private def par_conf_691d75cc6c43949a_c2 : String := "representação e de qualquer outra parcela remuneratória incompatível com o regime\nde subsídio.\n\n              Parágrafo único. Excetua-se da previsco do caput o pagamento de\n"
private def par_conf_691d75cc6c43949a_c3 : String := "gratificação natalina e do terço constitucional de férias."
def par_conf_691d75cc6c43949a_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-10-08;5208", sourceId := 10142, snapshot := "txt/10142.txt", sha256 := "c4dcfd665324ebda8088a17853e6f56b024343adec3ccb46a2c88d97f8bc80a2", trechoExato := "", inicio := 1044, fim := 1596, linhaInicio := 30, linhaFim := 39, ponteiroJson := "", trechoPartes := [par_conf_691d75cc6c43949a_c0, par_conf_691d75cc6c43949a_c1, par_conf_691d75cc6c43949a_c2, par_conf_691d75cc6c43949a_c3] }
private def par_conf_691d75cc6c43949a_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 158, lineCount := 3, prevRefArt := false, prevRefSub := false }
private theorem par_conf_691d75cc6c43949a_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial par_conf_691d75cc6c43949a_c0 = some (par_conf_691d75cc6c43949a_s0, [(.cabecalho .artigo 300 false, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def par_conf_691d75cc6c43949a_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 320, lineCount := 5, prevRefArt := false, prevRefSub := false }
private theorem par_conf_691d75cc6c43949a_p1 : BrLaw.Evidencia.escanearParte par_conf_691d75cc6c43949a_s0 par_conf_691d75cc6c43949a_c1 = some (par_conf_691d75cc6c43949a_s1, [(.cabecalho .paragrafo 100 false, false), (.texto, false)]) := by decide +kernel
private def par_conf_691d75cc6c43949a_s2 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 494, lineCount := 9, prevRefArt := false, prevRefSub := false }
private theorem par_conf_691d75cc6c43949a_p2 : BrLaw.Evidencia.escanearParte par_conf_691d75cc6c43949a_s1 par_conf_691d75cc6c43949a_c2 = some (par_conf_691d75cc6c43949a_s2, [(.texto, false), (.texto, false), (.texto, false), (.cabecalho .paragrafo 1 false, false)]) := by decide +kernel
private def par_conf_691d75cc6c43949a_f3 : List Char := [Char.ofNat 46, Char.ofNat 115, Char.ofNat 97, Char.ofNat 105, Char.ofNat 114, Char.ofNat 233, Char.ofNat 102, Char.ofNat 32, Char.ofNat 101, Char.ofNat 100, Char.ofNat 32, Char.ofNat 108, Char.ofNat 97, Char.ofNat 110, Char.ofNat 111, Char.ofNat 105, Char.ofNat 99, Char.ofNat 117, Char.ofNat 116, Char.ofNat 105, Char.ofNat 116, Char.ofNat 115, Char.ofNat 110, Char.ofNat 111, Char.ofNat 99, Char.ofNat 32, Char.ofNat 111, Char.ofNat 231, Char.ofNat 114, Char.ofNat 101, Char.ofNat 116, Char.ofNat 32, Char.ofNat 111, Char.ofNat 100, Char.ofNat 32, Char.ofNat 101, Char.ofNat 32, Char.ofNat 97, Char.ofNat 110, Char.ofNat 105, Char.ofNat 108, Char.ofNat 97, Char.ofNat 116, Char.ofNat 97, Char.ofNat 110, Char.ofNat 32, Char.ofNat 111, Char.ofNat 227, Char.ofNat 231, Char.ofNat 97, Char.ofNat 99, Char.ofNat 105, Char.ofNat 102, Char.ofNat 105, Char.ofNat 116, Char.ofNat 97, Char.ofNat 114, Char.ofNat 103]
private def par_conf_691d75cc6c43949a_s3 : BrLaw.Evidencia.CursorScan := { curFragsRev := par_conf_691d75cc6c43949a_f3 :: par_conf_691d75cc6c43949a_s2.curFragsRev, charCount := 552, lineCount := 9, prevRefArt := false, prevRefSub := false }
private theorem par_conf_691d75cc6c43949a_p3 : BrLaw.Evidencia.escanearParte par_conf_691d75cc6c43949a_s2 par_conf_691d75cc6c43949a_c3 = some (par_conf_691d75cc6c43949a_s3, []) :=
  BrLaw.Evidencia.escanearParte_sem_quebra (st := par_conf_691d75cc6c43949a_s2) (p := par_conf_691d75cc6c43949a_c3) (frag := par_conf_691d75cc6c43949a_f3) (n := 58) (by decide +kernel) rfl (by decide)
private theorem par_conf_691d75cc6c43949a_fim : BrLaw.Evidencia.finalizarScan par_conf_691d75cc6c43949a_s3 = some (.texto, false) := by decide +kernel
theorem par_conf_691d75cc6c43949a : BrLaw.Evidencia.CoexistenciaParagrafoUnicoConfere par_conf_691d75cc6c43949a_evidencia [1, 100] := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_691d75cc6c43949a_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_691d75cc6c43949a_p1 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_691d75cc6c43949a_p2 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_691d75cc6c43949a_p3 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty par_conf_691d75cc6c43949a_s3)))))
  exact BrLaw.Evidencia.coexistenciaParagrafoUnicoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 par_conf_691d75cc6c43949a_fim (by decide +kernel)

-- LC 100/2015 | verificada_no_kernel | Art. 105-B declara Parágrafo único e parágrafo numerado (LC 95/1998, art. 10, II)
private def par_conf_e5f0de367b70b6ee_c0 : String := "Art. 105-B - A Administração Pública Municipal direta e indireta\npoderá ter servidores em regime de sobreaviso, para executarem\n"
private def par_conf_e5f0de367b70b6ee_c1 : String := "serviços imprevistos, emergenciais ou essenciais à coletividade.\n§ 1° - Somente considera-se de sobreaviso o servidor que, mesmo\n"
private def par_conf_e5f0de367b70b6ee_c2 : String := "que seja portador de BIP, telefone celular, laptop, terminal de\ncomputador ligado ao ente público e/ou de outros aparelhos\nsimilares, permanecer em sua própria casa, aguardando a qualquer\n"
private def par_conf_e5f0de367b70b6ee_c3 : String := "momento o chamado para o serviço.\n§ 2° - As horas do regime de sobreaviso serão remuneradas à razão\nde 1/3 (um terço) do salário-hora base do servidor.\n"
private def par_conf_e5f0de367b70b6ee_c4 : String := "§ 3° - As horas efetivamente trabalhadas serão remuneradas pelo\nsalário normal, com os devidos acréscimos legais, quando for o\ncaso.\"\n"
private def par_conf_e5f0de367b70b6ee_c5 : String := "\" Art.  105-C - Os cargos públicos de provimento efetivo da\nAdministração direta e indireta, que estarão sujeitos ao regime de\n"
private def par_conf_e5f0de367b70b6ee_c6 : String := "sobreaviso, deverão estar expressamente previstos em Decreto do\nExecutivo Municipal, o qual regulamentará o adicional de\nsobreaviso.\n"
private def par_conf_e5f0de367b70b6ee_c7 : String := "Parágrafo único - O exercício do cargo em comissão exclui a\ngratificação pela prestação de serviço  extraordinário e\nremuneração do regime de sobreaviso.\"\n(Segue fl. 03)\n\n"
private def par_conf_e5f0de367b70b6ee_c8 : String := "MUNICÍPIO DE MARECHAL CÂNDIDO RONDON\nESTADO DO PARANA\n(Lei Complementar n° 100 - 16/12/2015 - Fl. 03)"
def par_conf_e5f0de367b70b6ee_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2015-12-16;100", sourceId := 1911, snapshot := "txt/1911.txt", sha256 := "34e831eb26f2574312c603e75efa0087c6ddbba614e138d3bdf4ee0b3b572394", trechoExato := "", inicio := 2277, fim := 3540, linhaInicio := 60, linhaFim := 85, ponteiroJson := "", trechoPartes := [par_conf_e5f0de367b70b6ee_c0, par_conf_e5f0de367b70b6ee_c1, par_conf_e5f0de367b70b6ee_c2, par_conf_e5f0de367b70b6ee_c3, par_conf_e5f0de367b70b6ee_c4, par_conf_e5f0de367b70b6ee_c5, par_conf_e5f0de367b70b6ee_c6, par_conf_e5f0de367b70b6ee_c7, par_conf_e5f0de367b70b6ee_c8] }
private def par_conf_e5f0de367b70b6ee_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 128, lineCount := 2, prevRefArt := false, prevRefSub := false }
private theorem par_conf_e5f0de367b70b6ee_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial par_conf_e5f0de367b70b6ee_c0 = some (par_conf_e5f0de367b70b6ee_s0, [(.cabecalho .artigo 10502 false, false), (.texto, false)]) := by decide +kernel
private def par_conf_e5f0de367b70b6ee_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 257, lineCount := 4, prevRefArt := false, prevRefSub := false }
private theorem par_conf_e5f0de367b70b6ee_p1 : BrLaw.Evidencia.escanearParte par_conf_e5f0de367b70b6ee_s0 par_conf_e5f0de367b70b6ee_c1 = some (par_conf_e5f0de367b70b6ee_s1, [(.texto, false), (.cabecalho .paragrafo 100 false, false)]) := by decide +kernel
private def par_conf_e5f0de367b70b6ee_s2 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 445, lineCount := 7, prevRefArt := false, prevRefSub := false }
private theorem par_conf_e5f0de367b70b6ee_p2 : BrLaw.Evidencia.escanearParte par_conf_e5f0de367b70b6ee_s1 par_conf_e5f0de367b70b6ee_c2 = some (par_conf_e5f0de367b70b6ee_s2, [(.texto, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def par_conf_e5f0de367b70b6ee_s3 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 597, lineCount := 10, prevRefArt := false, prevRefSub := false }
private theorem par_conf_e5f0de367b70b6ee_p3 : BrLaw.Evidencia.escanearParte par_conf_e5f0de367b70b6ee_s2 par_conf_e5f0de367b70b6ee_c3 = some (par_conf_e5f0de367b70b6ee_s3, [(.texto, false), (.cabecalho .paragrafo 200 false, false), (.texto, false)]) := by decide +kernel
private def par_conf_e5f0de367b70b6ee_s4 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 731, lineCount := 13, prevRefArt := false, prevRefSub := false }
private theorem par_conf_e5f0de367b70b6ee_p4 : BrLaw.Evidencia.escanearParte par_conf_e5f0de367b70b6ee_s3 par_conf_e5f0de367b70b6ee_c4 = some (par_conf_e5f0de367b70b6ee_s4, [(.cabecalho .paragrafo 300 false, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def par_conf_e5f0de367b70b6ee_s5 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 858, lineCount := 15, prevRefArt := false, prevRefSub := false }
private theorem par_conf_e5f0de367b70b6ee_p5 : BrLaw.Evidencia.escanearParte par_conf_e5f0de367b70b6ee_s4 par_conf_e5f0de367b70b6ee_c5 = some (par_conf_e5f0de367b70b6ee_s5, [(.texto, false), (.texto, false)]) := by decide +kernel
private def par_conf_e5f0de367b70b6ee_s6 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 991, lineCount := 18, prevRefArt := false, prevRefSub := false }
private theorem par_conf_e5f0de367b70b6ee_p6 : BrLaw.Evidencia.escanearParte par_conf_e5f0de367b70b6ee_s5 par_conf_e5f0de367b70b6ee_c6 = some (par_conf_e5f0de367b70b6ee_s6, [(.texto, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def par_conf_e5f0de367b70b6ee_s7 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 1162, lineCount := 23, prevRefArt := false, prevRefSub := false }
private theorem par_conf_e5f0de367b70b6ee_p7 : BrLaw.Evidencia.escanearParte par_conf_e5f0de367b70b6ee_s6 par_conf_e5f0de367b70b6ee_c7 = some (par_conf_e5f0de367b70b6ee_s7, [(.cabecalho .paragrafo 1 false, false), (.texto, false), (.texto, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def par_conf_e5f0de367b70b6ee_s8 : BrLaw.Evidencia.CursorScan := { curFragsRev := [[Char.ofNat 41, Char.ofNat 51, Char.ofNat 48, Char.ofNat 32, Char.ofNat 46, Char.ofNat 108, Char.ofNat 70, Char.ofNat 32, Char.ofNat 45, Char.ofNat 32, Char.ofNat 53, Char.ofNat 49, Char.ofNat 48, Char.ofNat 50, Char.ofNat 47, Char.ofNat 50, Char.ofNat 49, Char.ofNat 47, Char.ofNat 54, Char.ofNat 49, Char.ofNat 32, Char.ofNat 45, Char.ofNat 32, Char.ofNat 48, Char.ofNat 48, Char.ofNat 49, Char.ofNat 32, Char.ofNat 176, Char.ofNat 110, Char.ofNat 32, Char.ofNat 114, Char.ofNat 97, Char.ofNat 116, Char.ofNat 110, Char.ofNat 101, Char.ofNat 109, Char.ofNat 101, Char.ofNat 108, Char.ofNat 112, Char.ofNat 109, Char.ofNat 111, Char.ofNat 67, Char.ofNat 32, Char.ofNat 105, Char.ofNat 101, Char.ofNat 76, Char.ofNat 40]], charCount := 1263, lineCount := 25, prevRefArt := false, prevRefSub := false }
private theorem par_conf_e5f0de367b70b6ee_p8 : BrLaw.Evidencia.escanearParte par_conf_e5f0de367b70b6ee_s7 par_conf_e5f0de367b70b6ee_c8 = some (par_conf_e5f0de367b70b6ee_s8, [(.texto, false), (.texto, false)]) := by decide +kernel
private theorem par_conf_e5f0de367b70b6ee_fim : BrLaw.Evidencia.finalizarScan par_conf_e5f0de367b70b6ee_s8 = some (.texto, false) := by decide +kernel
theorem par_conf_e5f0de367b70b6ee : BrLaw.Evidencia.CoexistenciaParagrafoUnicoConfere par_conf_e5f0de367b70b6ee_evidencia [1, 100, 200, 300] := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_e5f0de367b70b6ee_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_e5f0de367b70b6ee_p1 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_e5f0de367b70b6ee_p2 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_e5f0de367b70b6ee_p3 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_e5f0de367b70b6ee_p4 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_e5f0de367b70b6ee_p5 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_e5f0de367b70b6ee_p6 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_e5f0de367b70b6ee_p7 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_e5f0de367b70b6ee_p8 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty par_conf_e5f0de367b70b6ee_s8))))))))))
  exact BrLaw.Evidencia.coexistenciaParagrafoUnicoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 par_conf_e5f0de367b70b6ee_fim (by decide +kernel)

end BrLaw.Achados.Mcr
