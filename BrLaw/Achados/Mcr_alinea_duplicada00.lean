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

-- LO 5706/2026 | verificada_no_kernel | Alínea duplicada em Art. 32, inciso I: a)
private def ali_dup_ae925cf8bee74c06_c0 : String := "a) conceder qualquer tipo de vantagens que aumente a despesa;\nb) conceder gratificação a qualquer título;\nc) aumento salarial, salvo se for em decorrência de sentença judicial, de lei\n"
private def ali_dup_ae925cf8bee74c06_c1 : String := "ou contrato, ressalvada a revisão geral anual;\na) criar cargo, emprego ou tunção;"
def ali_dup_ae925cf8bee74c06_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2026-07-10;5706", sourceId := 12532, snapshot := "txt/12532.txt", sha256 := "127066ff7992d00b0ddbad66b0a55e4e573576797da2eaac192b3e663f0f05ca", trechoExato := "", inicio := 18817, fim := 19082, linhaInicio := 308, linhaFim := 312, ponteiroJson := "", trechoPartes := [ali_dup_ae925cf8bee74c06_c0, ali_dup_ae925cf8bee74c06_c1] }
private def ali_dup_ae925cf8bee74c06_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 184, lineCount := 3, prevRefArt := false, prevRefSub := false }
private theorem ali_dup_ae925cf8bee74c06_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial ali_dup_ae925cf8bee74c06_c0 = some (ali_dup_ae925cf8bee74c06_s0, [(.cabecalho .alinea 100 false, false), (.cabecalho .alinea 200 false, false), (.cabecalho .alinea 300 false, false)]) := by decide +kernel
private def ali_dup_ae925cf8bee74c06_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := [[Char.ofNat 59, Char.ofNat 111, Char.ofNat 227, Char.ofNat 231, Char.ofNat 110, Char.ofNat 117, Char.ofNat 116, Char.ofNat 32, Char.ofNat 117, Char.ofNat 111, Char.ofNat 32, Char.ofNat 111, Char.ofNat 103, Char.ofNat 101, Char.ofNat 114, Char.ofNat 112, Char.ofNat 109, Char.ofNat 101, Char.ofNat 32, Char.ofNat 44, Char.ofNat 111, Char.ofNat 103, Char.ofNat 114, Char.ofNat 97, Char.ofNat 99, Char.ofNat 32, Char.ofNat 114, Char.ofNat 97, Char.ofNat 105, Char.ofNat 114, Char.ofNat 99, Char.ofNat 32, Char.ofNat 41, Char.ofNat 97]], charCount := 265, lineCount := 4, prevRefArt := false, prevRefSub := false }
private theorem ali_dup_ae925cf8bee74c06_p1 : BrLaw.Evidencia.escanearParte ali_dup_ae925cf8bee74c06_s0 ali_dup_ae925cf8bee74c06_c1 = some (ali_dup_ae925cf8bee74c06_s1, [(.texto, false)]) := by decide +kernel
private theorem ali_dup_ae925cf8bee74c06_fim : BrLaw.Evidencia.finalizarScan ali_dup_ae925cf8bee74c06_s1 = some (.cabecalho .alinea 100 false, false) := by decide +kernel
theorem ali_dup_ae925cf8bee74c06 : BrLaw.Evidencia.DuplicadoExtraidoConfere ali_dup_ae925cf8bee74c06_evidencia .alinea [100] := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty ali_dup_ae925cf8bee74c06_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty ali_dup_ae925cf8bee74c06_p1 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty ali_dup_ae925cf8bee74c06_s1)))
  exact BrLaw.Evidencia.duplicadoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 ali_dup_ae925cf8bee74c06_fim (by decide +kernel)

-- LO 5457/2023 | nao_verificada | Alínea duplicada em Art. 12-C, parágrafo único, inciso V: b), c), d), e), f)
def ali_dup_c3774a439f18a90b_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "alinea_duplicada_1", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2023-11-16;5457", sourceId := 11032, snapshot := "txt/11032.txt", sha256 := "5474819af812401fa62b535e5ada5b27ae87e2521b0b29f88903e2acbf616186", trechoExato := "b) tenha participado de eventos/competições esportivas oficiais em", inicio := 15759, fim := 15825, linhaInicio := 265, linhaFim := 265, ponteiroJson := "" }, { papel := "alinea_duplicada_2", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2023-11-16;5457", sourceId := 11032, snapshot := "txt/11032.txt", sha256 := "5474819af812401fa62b535e5ada5b27ae87e2521b0b29f88903e2acbf616186", trechoExato := "b) tenha integrado a Seleção Nacional de sua modalidade no ano", inicio := 17344, fim := 17406, linhaInicio := 293, linhaFim := 293, ponteiroJson := "" }]
theorem ali_dup_c3774a439f18a90b : BrLaw.Evidencia.RegraSobreDadosExtraidos ali_dup_c3774a439f18a90b_evidencias (BrLaw.todosDuplicados [100, 200, 300, 400, 500, 600, 200, 300, 400, 500, 600] [200, 300, 400, 500, 600] = true) := by decide +kernel

-- LO 4772/2015 | verificada_no_kernel | Alínea duplicada em Art. 32, inciso I: a)
private def ali_dup_d9f74ccbf2705356_c0 : String := "a) conceder qualquer tipo de vantagens que aumente a despesa;\nb) conceder gratificação a qualquer título;\nc) aumento salarial, salvo se for em decorrência de sentença judicial,\n"
private def ali_dup_d9f74ccbf2705356_c1 : String := "de lei ou contrato, ressalvada a revisão geral anual;\na) criar cargo, emprego ou função;"
def ali_dup_d9f74ccbf2705356_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2015-07-02;4772", sourceId := 1847, snapshot := "txt/1847.txt", sha256 := "bfe4743b50eab63301b1bccba161b556a7e0ca01789b7d67dd5c59051b93ebd3", trechoExato := "", inicio := 19922, fim := 20187, linhaInicio := 349, linhaFim := 353, ponteiroJson := "", trechoPartes := [ali_dup_d9f74ccbf2705356_c0, ali_dup_d9f74ccbf2705356_c1] }
private def ali_dup_d9f74ccbf2705356_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 177, lineCount := 3, prevRefArt := true, prevRefSub := false }
private theorem ali_dup_d9f74ccbf2705356_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial ali_dup_d9f74ccbf2705356_c0 = some (ali_dup_d9f74ccbf2705356_s0, [(.cabecalho .alinea 100 false, false), (.cabecalho .alinea 200 false, false), (.cabecalho .alinea 300 false, false)]) := by decide +kernel
private def ali_dup_d9f74ccbf2705356_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := [[Char.ofNat 59, Char.ofNat 111, Char.ofNat 227, Char.ofNat 231, Char.ofNat 110, Char.ofNat 117, Char.ofNat 102, Char.ofNat 32, Char.ofNat 117, Char.ofNat 111, Char.ofNat 32, Char.ofNat 111, Char.ofNat 103, Char.ofNat 101, Char.ofNat 114, Char.ofNat 112, Char.ofNat 109, Char.ofNat 101, Char.ofNat 32, Char.ofNat 44, Char.ofNat 111, Char.ofNat 103, Char.ofNat 114, Char.ofNat 97, Char.ofNat 99, Char.ofNat 32, Char.ofNat 114, Char.ofNat 97, Char.ofNat 105, Char.ofNat 114, Char.ofNat 99, Char.ofNat 32, Char.ofNat 41, Char.ofNat 97]], charCount := 265, lineCount := 4, prevRefArt := false, prevRefSub := false }
private theorem ali_dup_d9f74ccbf2705356_p1 : BrLaw.Evidencia.escanearParte ali_dup_d9f74ccbf2705356_s0 ali_dup_d9f74ccbf2705356_c1 = some (ali_dup_d9f74ccbf2705356_s1, [(.texto, false)]) := by decide +kernel
private theorem ali_dup_d9f74ccbf2705356_fim : BrLaw.Evidencia.finalizarScan ali_dup_d9f74ccbf2705356_s1 = some (.cabecalho .alinea 100 false, false) := by decide +kernel
theorem ali_dup_d9f74ccbf2705356 : BrLaw.Evidencia.DuplicadoExtraidoConfere ali_dup_d9f74ccbf2705356_evidencia .alinea [100] := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty ali_dup_d9f74ccbf2705356_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty ali_dup_d9f74ccbf2705356_p1 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty ali_dup_d9f74ccbf2705356_s1)))
  exact BrLaw.Evidencia.duplicadoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 ali_dup_d9f74ccbf2705356_fim (by decide +kernel)

end BrLaw.Achados.Mcr
