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

-- LO 4311/2011 | verificada_no_kernel | Art. 3 declara Parágrafo único e parágrafo numerado (LC 95/1998, art. 10, II)
private def par_conf_e16c6ebb17744405_c0 : String := "Art. 3º ? As audiências públicas do orçamento participativo serão\nrealizadas em todo o Município de Marechal Cândido Rondon, Estado\n"
private def par_conf_e16c6ebb17744405_c1 : String := "do Paraná e se classificarão em 03 (três) fases ou rodadas:\n\n§ 1º ? Primeira Fase, o Prefeito vai aos bairro e distritos junto com a\n"
private def par_conf_e16c6ebb17744405_c2 : String := "equipe de governo e ouve o cidadão, suas sugestões, indicações e reivi\nndicações.\n\n\n\n                                                                     (Segue/Fls.02)\n"
private def par_conf_e16c6ebb17744405_c3 : String := "                                               (Projeto de Lei nº 015/2011 ? Fls.02)\n\n\n\n\nEssa fase acontece logo no início do ano, em data e local a ser\n"
private def par_conf_e16c6ebb17744405_c4 : String := "determinado pela Coordenação Municipal do Orçamento Participativo,\ne são levantadas as prioridades e reivindicações da população para o\nMunicípio;\n\n\n\n"
private def par_conf_e16c6ebb17744405_c5 : String := " § 2º ? Segunda Fase consiste na votação das prioridades que fora\nrelacionadas com as perguntas que o cidadão ainda fez na primeira\n"
private def par_conf_e16c6ebb17744405_c6 : String := "fase, e essa fase deve acontecer no final do primeiro semestre.\n\n\n\n § 3º ? Terceira Fase, nesta fase realizada no final do segundo semestre,\n"
private def par_conf_e16c6ebb17744405_c7 : String := "são apresentadas as 03 (três) prioridades mais votadas em todo o\nmunicípio, efetuando-se um balanço dos investimentos realizados no\n"
private def par_conf_e16c6ebb17744405_c8 : String := "ano, bem como se realiza a eleição do(s) representante(s) do bairro ou\nregião para o Conselho do Orçamento Participativo.\n\n\n\n"
private def par_conf_e16c6ebb17744405_c9 : String := " Parágrafo único ? Durante as Audiências do Orçamento Participativo\nserão apresentadas e debatidas as previsões de receitas, as alterações\n"
private def par_conf_e16c6ebb17744405_c10 : String := "previstas na legislação tributária e todas as medidas que possam\ncontribuir para o aumento ou redução de receita."
def par_conf_e16c6ebb17744405_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2011-05-13;4311", sourceId := 1234, snapshot := "txt/1234.txt", sha256 := "aa8474c133b1f1160d13ccefe02513dd2f0790dd10f57ab18662456e131492d4", trechoExato := "", inicio := 1388, fim := 2907, linhaInicio := 49, linhaFim := 89, ponteiroJson := "", trechoPartes := [par_conf_e16c6ebb17744405_c0, par_conf_e16c6ebb17744405_c1, par_conf_e16c6ebb17744405_c2, par_conf_e16c6ebb17744405_c3, par_conf_e16c6ebb17744405_c4, par_conf_e16c6ebb17744405_c5, par_conf_e16c6ebb17744405_c6, par_conf_e16c6ebb17744405_c7, par_conf_e16c6ebb17744405_c8, par_conf_e16c6ebb17744405_c9, par_conf_e16c6ebb17744405_c10] }
private def par_conf_e16c6ebb17744405_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 132, lineCount := 2, prevRefArt := false, prevRefSub := false }
private theorem par_conf_e16c6ebb17744405_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial par_conf_e16c6ebb17744405_c0 = some (par_conf_e16c6ebb17744405_s0, [(.cabecalho .artigo 300 false, false), (.texto, false)]) := by decide +kernel
private def par_conf_e16c6ebb17744405_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 265, lineCount := 5, prevRefArt := true, prevRefSub := false }
private theorem par_conf_e16c6ebb17744405_p1 : BrLaw.Evidencia.escanearParte par_conf_e16c6ebb17744405_s0 par_conf_e16c6ebb17744405_c1 = some (par_conf_e16c6ebb17744405_s1, [(.texto, false), (.texto, false), (.cabecalho .paragrafo 100 false, false)]) := by decide +kernel
private def par_conf_e16c6ebb17744405_s2 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 434, lineCount := 11, prevRefArt := false, prevRefSub := false }
private theorem par_conf_e16c6ebb17744405_p2 : BrLaw.Evidencia.escanearParte par_conf_e16c6ebb17744405_s1 par_conf_e16c6ebb17744405_c2 = some (par_conf_e16c6ebb17744405_s2, [(.texto, false), (.texto, false), (.texto, false), (.texto, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def par_conf_e16c6ebb17744405_s3 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 587, lineCount := 17, prevRefArt := false, prevRefSub := false }
private theorem par_conf_e16c6ebb17744405_p3 : BrLaw.Evidencia.escanearParte par_conf_e16c6ebb17744405_s2 par_conf_e16c6ebb17744405_c3 = some (par_conf_e16c6ebb17744405_s3, [(.texto, false), (.texto, false), (.texto, false), (.texto, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def par_conf_e16c6ebb17744405_s4 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 737, lineCount := 23, prevRefArt := false, prevRefSub := false }
private theorem par_conf_e16c6ebb17744405_p4 : BrLaw.Evidencia.escanearParte par_conf_e16c6ebb17744405_s3 par_conf_e16c6ebb17744405_c4 = some (par_conf_e16c6ebb17744405_s4, [(.texto, false), (.texto, false), (.texto, false), (.texto, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def par_conf_e16c6ebb17744405_s5 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 869, lineCount := 25, prevRefArt := false, prevRefSub := false }
private theorem par_conf_e16c6ebb17744405_p5 : BrLaw.Evidencia.escanearParte par_conf_e16c6ebb17744405_s4 par_conf_e16c6ebb17744405_c5 = some (par_conf_e16c6ebb17744405_s5, [(.cabecalho .paragrafo 200 false, false), (.texto, false)]) := by decide +kernel
private def par_conf_e16c6ebb17744405_s6 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 1010, lineCount := 30, prevRefArt := true, prevRefSub := false }
private theorem par_conf_e16c6ebb17744405_p6 : BrLaw.Evidencia.escanearParte par_conf_e16c6ebb17744405_s5 par_conf_e16c6ebb17744405_c6 = some (par_conf_e16c6ebb17744405_s6, [(.texto, false), (.texto, false), (.texto, false), (.texto, false), (.cabecalho .paragrafo 300 false, false)]) := by decide +kernel
private def par_conf_e16c6ebb17744405_s7 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 1142, lineCount := 32, prevRefArt := true, prevRefSub := true }
private theorem par_conf_e16c6ebb17744405_p7 : BrLaw.Evidencia.escanearParte par_conf_e16c6ebb17744405_s6 par_conf_e16c6ebb17744405_c7 = some (par_conf_e16c6ebb17744405_s7, [(.texto, false), (.texto, false)]) := by decide +kernel
private def par_conf_e16c6ebb17744405_s8 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 1267, lineCount := 37, prevRefArt := false, prevRefSub := false }
private theorem par_conf_e16c6ebb17744405_p8 : BrLaw.Evidencia.escanearParte par_conf_e16c6ebb17744405_s7 par_conf_e16c6ebb17744405_c8 = some (par_conf_e16c6ebb17744405_s8, [(.texto, false), (.texto, false), (.texto, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def par_conf_e16c6ebb17744405_s9 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 1406, lineCount := 39, prevRefArt := false, prevRefSub := false }
private theorem par_conf_e16c6ebb17744405_p9 : BrLaw.Evidencia.escanearParte par_conf_e16c6ebb17744405_s8 par_conf_e16c6ebb17744405_c9 = some (par_conf_e16c6ebb17744405_s9, [(.cabecalho .paragrafo 1 false, false), (.texto, false)]) := by decide +kernel
private def par_conf_e16c6ebb17744405_s10 : BrLaw.Evidencia.CursorScan := { curFragsRev := [[Char.ofNat 46, Char.ofNat 97, Char.ofNat 116, Char.ofNat 105, Char.ofNat 101, Char.ofNat 99, Char.ofNat 101, Char.ofNat 114, Char.ofNat 32, Char.ofNat 101, Char.ofNat 100, Char.ofNat 32, Char.ofNat 111, Char.ofNat 227, Char.ofNat 231, Char.ofNat 117, Char.ofNat 100, Char.ofNat 101, Char.ofNat 114, Char.ofNat 32, Char.ofNat 117, Char.ofNat 111, Char.ofNat 32, Char.ofNat 111, Char.ofNat 116, Char.ofNat 110, Char.ofNat 101, Char.ofNat 109, Char.ofNat 117, Char.ofNat 97, Char.ofNat 32, Char.ofNat 111, Char.ofNat 32, Char.ofNat 97, Char.ofNat 114, Char.ofNat 97, Char.ofNat 112, Char.ofNat 32, Char.ofNat 114, Char.ofNat 105, Char.ofNat 117, Char.ofNat 98, Char.ofNat 105, Char.ofNat 114, Char.ofNat 116, Char.ofNat 110, Char.ofNat 111, Char.ofNat 99]], charCount := 1519, lineCount := 40, prevRefArt := false, prevRefSub := false }
private theorem par_conf_e16c6ebb17744405_p10 : BrLaw.Evidencia.escanearParte par_conf_e16c6ebb17744405_s9 par_conf_e16c6ebb17744405_c10 = some (par_conf_e16c6ebb17744405_s10, [(.texto, false)]) := by decide +kernel
private theorem par_conf_e16c6ebb17744405_fim : BrLaw.Evidencia.finalizarScan par_conf_e16c6ebb17744405_s10 = some (.texto, false) := by decide +kernel
theorem par_conf_e16c6ebb17744405 : BrLaw.Evidencia.CoexistenciaParagrafoUnicoConfere par_conf_e16c6ebb17744405_evidencia [1, 100, 200, 300] := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_e16c6ebb17744405_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_e16c6ebb17744405_p1 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_e16c6ebb17744405_p2 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_e16c6ebb17744405_p3 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_e16c6ebb17744405_p4 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_e16c6ebb17744405_p5 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_e16c6ebb17744405_p6 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_e16c6ebb17744405_p7 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_e16c6ebb17744405_p8 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_e16c6ebb17744405_p9 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty par_conf_e16c6ebb17744405_p10 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty par_conf_e16c6ebb17744405_s10))))))))))))
  exact BrLaw.Evidencia.coexistenciaParagrafoUnicoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 par_conf_e16c6ebb17744405_fim (by decide +kernel)

end BrLaw.Achados.Mcr
