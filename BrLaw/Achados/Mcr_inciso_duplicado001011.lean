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

-- LO 5254/2021 | verificada_no_kernel | Inciso duplicado em Art. 3: VII
private def inc_dup_54635d33a0bc3062_c0 : String := "VII - Promover o controle da taxa de colesterol LDL (considerado colesterol\nruim) e aumento do colesterol HDL (uma gordura de boa qualidade);\n"
private def inc_dup_54635d33a0bc3062_c1 : String := "VII - Promover o controle da hipertensão arterial;"
def inc_dup_54635d33a0bc3062_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2021-06-30;5254", sourceId := 10356, snapshot := "txt/10356.txt", sha256 := "aad925f86672c8a9a2d1b0950ea31f4a0d0d429e1ecbb22a7ccf45b658e4dc29", trechoExato := "", inicio := 1421, fim := 1613, linhaInicio := 29, linhaFim := 31, ponteiroJson := "", trechoPartes := [inc_dup_54635d33a0bc3062_c0, inc_dup_54635d33a0bc3062_c1] }
private def inc_dup_54635d33a0bc3062_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 142, lineCount := 2, prevRefArt := false, prevRefSub := false }
private theorem inc_dup_54635d33a0bc3062_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial inc_dup_54635d33a0bc3062_c0 = some (inc_dup_54635d33a0bc3062_s0, [(.cabecalho .inciso 700 false, false), (.texto, false)]) := by decide +kernel
private def inc_dup_54635d33a0bc3062_f1 : List Char := [Char.ofNat 59, Char.ofNat 108, Char.ofNat 97, Char.ofNat 105, Char.ofNat 114, Char.ofNat 101, Char.ofNat 116, Char.ofNat 114, Char.ofNat 97, Char.ofNat 32, Char.ofNat 111, Char.ofNat 227, Char.ofNat 115, Char.ofNat 110, Char.ofNat 101, Char.ofNat 116, Char.ofNat 114, Char.ofNat 101, Char.ofNat 112, Char.ofNat 105, Char.ofNat 104, Char.ofNat 32, Char.ofNat 97, Char.ofNat 100, Char.ofNat 32, Char.ofNat 101, Char.ofNat 108, Char.ofNat 111, Char.ofNat 114, Char.ofNat 116, Char.ofNat 110, Char.ofNat 111, Char.ofNat 99, Char.ofNat 32, Char.ofNat 111, Char.ofNat 32, Char.ofNat 114, Char.ofNat 101, Char.ofNat 118, Char.ofNat 111, Char.ofNat 109, Char.ofNat 111, Char.ofNat 114, Char.ofNat 80, Char.ofNat 32, Char.ofNat 45, Char.ofNat 32, Char.ofNat 73, Char.ofNat 73, Char.ofNat 86]
private def inc_dup_54635d33a0bc3062_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := inc_dup_54635d33a0bc3062_f1 :: inc_dup_54635d33a0bc3062_s0.curFragsRev, charCount := 192, lineCount := 2, prevRefArt := false, prevRefSub := false }
private theorem inc_dup_54635d33a0bc3062_p1 : BrLaw.Evidencia.escanearParte inc_dup_54635d33a0bc3062_s0 inc_dup_54635d33a0bc3062_c1 = some (inc_dup_54635d33a0bc3062_s1, []) :=
  BrLaw.Evidencia.escanearParte_sem_quebra (st := inc_dup_54635d33a0bc3062_s0) (p := inc_dup_54635d33a0bc3062_c1) (frag := inc_dup_54635d33a0bc3062_f1) (n := 50) (by decide +kernel) rfl (by decide)
private theorem inc_dup_54635d33a0bc3062_fim : BrLaw.Evidencia.finalizarScan inc_dup_54635d33a0bc3062_s1 = some (.cabecalho .inciso 700 false, false) := by decide +kernel
theorem inc_dup_54635d33a0bc3062 : BrLaw.Evidencia.DuplicadoExtraidoConfere inc_dup_54635d33a0bc3062_evidencia .inciso [700] := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty inc_dup_54635d33a0bc3062_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty inc_dup_54635d33a0bc3062_p1 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty inc_dup_54635d33a0bc3062_s1)))
  exact BrLaw.Evidencia.duplicadoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 inc_dup_54635d33a0bc3062_fim (by decide +kernel)

-- LO 5119/2019 | verificada_no_kernel | Inciso duplicado em Art. 5: VI
def inc_dup_5af27f70c8dd8b34_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2019-05-15;5119", sourceId := 9776, snapshot := "txt/9776.txt", sha256 := "7618630435a2d9bef00f402c9b047f26cb227d3b2da52f2a636da808d623159e", trechoExato := "VI - Porto Mendes: 31,5 km;\n\nVI - São Roque: 24,2 Km.", inicio := 1825, fim := 1878, linhaInicio := 56, linhaFim := 58, ponteiroJson := "" }
theorem inc_dup_5af27f70c8dd8b34 : BrLaw.Evidencia.DuplicadoExtraidoConfere inc_dup_5af27f70c8dd8b34_evidencia .inciso [600] := by decide +kernel

end BrLaw.Achados.Mcr
