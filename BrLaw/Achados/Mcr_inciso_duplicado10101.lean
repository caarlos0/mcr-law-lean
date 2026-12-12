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

-- LO 4784/2015 | verificada_no_kernel | Inciso duplicado em Art. 19, § 2º: II, III
private def inc_dup_9e8120e7179bae8f_c0 : String := "II - 01 representante dos profissionais não docentes;\nIII - 01 representante dos pais de alunos regularmente matriculados.\n"
private def inc_dup_9e8120e7179bae8f_c1 : String := "processo eleitoral dos Conselhos Escolares das instituições de ensino da Rede  Art. 25 - Será instituída uma Comissão Central para a condução do\n"
private def inc_dup_9e8120e7179bae8f_c2 : String := "Municipal de Ensino de Marechal Cândido Rondon, composta pelos seguintes  membros:\n1 - 01 representante dos profissionais docentes;\nII - 01 representante dos profissionais não docentes:\n"
private def inc_dup_9e8120e7179bae8f_c3 : String := "(Segue fl. 07)\n\nMUNICÍPIO DE MARECHAL CÂNDIDO RONDON\nESTADO DO PARANA\n(Lei n° 4.784 - 03/09/2015 - Fl. 07)\nIII - 01 representante dos pais de alunos regularmente matriculados"
def inc_dup_9e8120e7179bae8f_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2015-09-03;4784", sourceId := 1860, snapshot := "txt/1860.txt", sha256 := "3d6cbecca9af30ab946743c9c299f7cae3c706692d2355a3a27cf844365b1846", trechoExato := "", inicio := 12192, fim := 12820, linhaInicio := 184, linhaFim := 195, ponteiroJson := "", trechoPartes := [inc_dup_9e8120e7179bae8f_c0, inc_dup_9e8120e7179bae8f_c1, inc_dup_9e8120e7179bae8f_c2, inc_dup_9e8120e7179bae8f_c3] }
private def inc_dup_9e8120e7179bae8f_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 123, lineCount := 2, prevRefArt := false, prevRefSub := false }
private theorem inc_dup_9e8120e7179bae8f_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial inc_dup_9e8120e7179bae8f_c0 = some (inc_dup_9e8120e7179bae8f_s0, [(.cabecalho .inciso 200 false, false), (.cabecalho .inciso 300 false, false)]) := by decide +kernel
private def inc_dup_9e8120e7179bae8f_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 268, lineCount := 3, prevRefArt := true, prevRefSub := true }
private theorem inc_dup_9e8120e7179bae8f_p1 : BrLaw.Evidencia.escanearParte inc_dup_9e8120e7179bae8f_s0 inc_dup_9e8120e7179bae8f_c1 = some (inc_dup_9e8120e7179bae8f_s1, [(.texto, false)]) := by decide +kernel
private def inc_dup_9e8120e7179bae8f_s2 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 454, lineCount := 6, prevRefArt := false, prevRefSub := false }
private theorem inc_dup_9e8120e7179bae8f_p2 : BrLaw.Evidencia.escanearParte inc_dup_9e8120e7179bae8f_s1 inc_dup_9e8120e7179bae8f_c2 = some (inc_dup_9e8120e7179bae8f_s2, [(.texto, false), (.texto, false), (.cabecalho .inciso 200 false, false)]) := by decide +kernel
private def inc_dup_9e8120e7179bae8f_s3 : BrLaw.Evidencia.CursorScan := { curFragsRev := [[Char.ofNat 115, Char.ofNat 111, Char.ofNat 100, Char.ofNat 97, Char.ofNat 108, Char.ofNat 117, Char.ofNat 99, Char.ofNat 105, Char.ofNat 114, Char.ofNat 116, Char.ofNat 97, Char.ofNat 109, Char.ofNat 32, Char.ofNat 101, Char.ofNat 116, Char.ofNat 110, Char.ofNat 101, Char.ofNat 109, Char.ofNat 114, Char.ofNat 97, Char.ofNat 108, Char.ofNat 117, Char.ofNat 103, Char.ofNat 101, Char.ofNat 114, Char.ofNat 32, Char.ofNat 115, Char.ofNat 111, Char.ofNat 110, Char.ofNat 117, Char.ofNat 108, Char.ofNat 97, Char.ofNat 32, Char.ofNat 101, Char.ofNat 100, Char.ofNat 32, Char.ofNat 115, Char.ofNat 105, Char.ofNat 97, Char.ofNat 112, Char.ofNat 32, Char.ofNat 115, Char.ofNat 111, Char.ofNat 100, Char.ofNat 32, Char.ofNat 101, Char.ofNat 116, Char.ofNat 110, Char.ofNat 97, Char.ofNat 116, Char.ofNat 110, Char.ofNat 101, Char.ofNat 115, Char.ofNat 101, Char.ofNat 114, Char.ofNat 112, Char.ofNat 101, Char.ofNat 114, Char.ofNat 32, Char.ofNat 49, Char.ofNat 48, Char.ofNat 32, Char.ofNat 45, Char.ofNat 32, Char.ofNat 73, Char.ofNat 73, Char.ofNat 73]], charCount := 628, lineCount := 11, prevRefArt := false, prevRefSub := false }
private theorem inc_dup_9e8120e7179bae8f_p3 : BrLaw.Evidencia.escanearParte inc_dup_9e8120e7179bae8f_s2 inc_dup_9e8120e7179bae8f_c3 = some (inc_dup_9e8120e7179bae8f_s3, [(.texto, false), (.texto, false), (.texto, false), (.texto, false), (.texto, false)]) := by decide +kernel
private theorem inc_dup_9e8120e7179bae8f_fim : BrLaw.Evidencia.finalizarScan inc_dup_9e8120e7179bae8f_s3 = some (.cabecalho .inciso 300 false, false) := by decide +kernel
theorem inc_dup_9e8120e7179bae8f : BrLaw.Evidencia.DuplicadoExtraidoConfere inc_dup_9e8120e7179bae8f_evidencia .inciso [200, 300] := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty inc_dup_9e8120e7179bae8f_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty inc_dup_9e8120e7179bae8f_p1 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty inc_dup_9e8120e7179bae8f_p2 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty inc_dup_9e8120e7179bae8f_p3 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty inc_dup_9e8120e7179bae8f_s3)))))
  exact BrLaw.Evidencia.duplicadoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 inc_dup_9e8120e7179bae8f_fim (by decide +kernel)

end BrLaw.Achados.Mcr
