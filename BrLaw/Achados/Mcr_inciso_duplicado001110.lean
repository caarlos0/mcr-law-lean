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

-- LO 5577/2025 | verificada_no_kernel | Inciso duplicado em Art. 13: VII
private def inc_dup_2f8aa23290bee8bb_c0 : String := "VII - orientar os setores de responsabilidade da secretaria referente ao\norçamento anual e recursos de custeio e capital dentro dos elementos\n"
private def inc_dup_2f8aa23290bee8bb_c1 : String := "estruturantes dentro de cada ação previamente estabelecida;\n\nVII - remanejamentos e abertura de crédito adicional ao orçamento,"
def inc_dup_2f8aa23290bee8bb_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2025-05-08;5577", sourceId := 11397, snapshot := "txt/11397.txt", sha256 := "dc7dabc3cd25adb7fccad159101b78eb82a711191233a3d9fe9a0366393ba3c1", trechoExato := "", inicio := 44778, fim := 45047, linhaInicio := 1068, linhaFim := 1072, ponteiroJson := "", trechoPartes := [inc_dup_2f8aa23290bee8bb_c0, inc_dup_2f8aa23290bee8bb_c1] }
private def inc_dup_2f8aa23290bee8bb_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 142, lineCount := 2, prevRefArt := false, prevRefSub := false }
private theorem inc_dup_2f8aa23290bee8bb_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial inc_dup_2f8aa23290bee8bb_c0 = some (inc_dup_2f8aa23290bee8bb_s0, [(.cabecalho .inciso 700 false, false), (.texto, false)]) := by decide +kernel
private def inc_dup_2f8aa23290bee8bb_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := [[Char.ofNat 44, Char.ofNat 111, Char.ofNat 116, Char.ofNat 110, Char.ofNat 101, Char.ofNat 109, Char.ofNat 97, Char.ofNat 231, Char.ofNat 114, Char.ofNat 111, Char.ofNat 32, Char.ofNat 111, Char.ofNat 97, Char.ofNat 32, Char.ofNat 108, Char.ofNat 97, Char.ofNat 110, Char.ofNat 111, Char.ofNat 105, Char.ofNat 99, Char.ofNat 105, Char.ofNat 100, Char.ofNat 97, Char.ofNat 32, Char.ofNat 111, Char.ofNat 116, Char.ofNat 105, Char.ofNat 100, Char.ofNat 233, Char.ofNat 114, Char.ofNat 99, Char.ofNat 32, Char.ofNat 101, Char.ofNat 100, Char.ofNat 32, Char.ofNat 97, Char.ofNat 114, Char.ofNat 117, Char.ofNat 116, Char.ofNat 114, Char.ofNat 101, Char.ofNat 98, Char.ofNat 97, Char.ofNat 32, Char.ofNat 101, Char.ofNat 32, Char.ofNat 115, Char.ofNat 111, Char.ofNat 116, Char.ofNat 110, Char.ofNat 101, Char.ofNat 109, Char.ofNat 97, Char.ofNat 106, Char.ofNat 101, Char.ofNat 110, Char.ofNat 97, Char.ofNat 109, Char.ofNat 101, Char.ofNat 114, Char.ofNat 32, Char.ofNat 45, Char.ofNat 32, Char.ofNat 73, Char.ofNat 73, Char.ofNat 86]], charCount := 269, lineCount := 4, prevRefArt := false, prevRefSub := false }
private theorem inc_dup_2f8aa23290bee8bb_p1 : BrLaw.Evidencia.escanearParte inc_dup_2f8aa23290bee8bb_s0 inc_dup_2f8aa23290bee8bb_c1 = some (inc_dup_2f8aa23290bee8bb_s1, [(.texto, false), (.texto, false)]) := by decide +kernel
private theorem inc_dup_2f8aa23290bee8bb_fim : BrLaw.Evidencia.finalizarScan inc_dup_2f8aa23290bee8bb_s1 = some (.cabecalho .inciso 700 false, false) := by decide +kernel
theorem inc_dup_2f8aa23290bee8bb : BrLaw.Evidencia.DuplicadoExtraidoConfere inc_dup_2f8aa23290bee8bb_evidencia .inciso [700] := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty inc_dup_2f8aa23290bee8bb_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty inc_dup_2f8aa23290bee8bb_p1 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty inc_dup_2f8aa23290bee8bb_s1)))
  exact BrLaw.Evidencia.duplicadoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 inc_dup_2f8aa23290bee8bb_fim (by decide +kernel)

-- LO 5720/2026 | verificada_no_kernel | Inciso duplicado em Art. 55: V
def inc_dup_68d68e41621fb50b_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2026-10-27;5720", sourceId := 15098, snapshot := "txt/15098.txt", sha256 := "458d043c9cd6c8de18d804ce90689041b9b33abe3dec0864ef3681918bdd134c", trechoExato := "V - doações, legados, auxílios e contribuições legalmente aceitos;\nV - rendimentos de aplicações financeiras de seus recursos;", inicio := 36087, fim := 36213, linhaInicio := 634, linhaFim := 635, ponteiroJson := "" }
theorem inc_dup_68d68e41621fb50b : BrLaw.Evidencia.DuplicadoExtraidoConfere inc_dup_68d68e41621fb50b_evidencia .inciso [500] := by decide +kernel

end BrLaw.Achados.Mcr
