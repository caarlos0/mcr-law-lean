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

-- LC 135/2021 | verificada_no_kernel | Inciso duplicado em Art. 48, § 1º: V
def inc_dup_08fd259ae837253b_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2021-12-09;135", sourceId := 10478, snapshot := "txt/10478.txt", sha256 := "b50107359bfb98514a9461c209cdb34821b2002f030c6743e398fda5b3fb17dc", trechoExato := "V - Comercial e de serviços de localização restrita;\nV - Industrial de baixo impacto.", inicio := 31017, fim := 31102, linhaInicio := 561, linhaFim := 562, ponteiroJson := "" }
theorem inc_dup_08fd259ae837253b : BrLaw.Evidencia.DuplicadoExtraidoConfere inc_dup_08fd259ae837253b_evidencia .inciso [500] := by decide +kernel

-- LO 5577/2025 | verificada_no_kernel | Inciso duplicado em Art. 163-C: VII
private def inc_dup_11e3de90c5f5eff0_c0 : String := "VII - realizar a articulação das relações da Secretaria com o departamento\nde imprensa e demais secretarias da administração municipal;\n\n"
private def inc_dup_11e3de90c5f5eff0_c1 : String := "VII - manter e alimentar as mídias sociais oficiais da Secretaria Municipal"
def inc_dup_11e3de90c5f5eff0_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2025-05-08;5577", sourceId := 11397, snapshot := "txt/11397.txt", sha256 := "dc7dabc3cd25adb7fccad159101b78eb82a711191233a3d9fe9a0366393ba3c1", trechoExato := "", inicio := 56721, fim := 56933, linhaInicio := 1353, linhaFim := 1356, ponteiroJson := "", trechoPartes := [inc_dup_11e3de90c5f5eff0_c0, inc_dup_11e3de90c5f5eff0_c1] }
private def inc_dup_11e3de90c5f5eff0_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 137, lineCount := 3, prevRefArt := false, prevRefSub := false }
private theorem inc_dup_11e3de90c5f5eff0_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial inc_dup_11e3de90c5f5eff0_c0 = some (inc_dup_11e3de90c5f5eff0_s0, [(.cabecalho .inciso 700 false, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def inc_dup_11e3de90c5f5eff0_f1 : List Char := [Char.ofNat 108, Char.ofNat 97, Char.ofNat 112, Char.ofNat 105, Char.ofNat 99, Char.ofNat 105, Char.ofNat 110, Char.ofNat 117, Char.ofNat 77, Char.ofNat 32, Char.ofNat 97, Char.ofNat 105, Char.ofNat 114, Char.ofNat 97, Char.ofNat 116, Char.ofNat 101, Char.ofNat 114, Char.ofNat 99, Char.ofNat 101, Char.ofNat 83, Char.ofNat 32, Char.ofNat 97, Char.ofNat 100, Char.ofNat 32, Char.ofNat 115, Char.ofNat 105, Char.ofNat 97, Char.ofNat 105, Char.ofNat 99, Char.ofNat 105, Char.ofNat 102, Char.ofNat 111, Char.ofNat 32, Char.ofNat 115, Char.ofNat 105, Char.ofNat 97, Char.ofNat 105, Char.ofNat 99, Char.ofNat 111, Char.ofNat 115, Char.ofNat 32, Char.ofNat 115, Char.ofNat 97, Char.ofNat 105, Char.ofNat 100, Char.ofNat 237, Char.ofNat 109, Char.ofNat 32, Char.ofNat 115, Char.ofNat 97, Char.ofNat 32, Char.ofNat 114, Char.ofNat 97, Char.ofNat 116, Char.ofNat 110, Char.ofNat 101, Char.ofNat 109, Char.ofNat 105, Char.ofNat 108, Char.ofNat 97, Char.ofNat 32, Char.ofNat 101, Char.ofNat 32, Char.ofNat 114, Char.ofNat 101, Char.ofNat 116, Char.ofNat 110, Char.ofNat 97, Char.ofNat 109, Char.ofNat 32, Char.ofNat 45, Char.ofNat 32, Char.ofNat 73, Char.ofNat 73, Char.ofNat 86]
private def inc_dup_11e3de90c5f5eff0_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := inc_dup_11e3de90c5f5eff0_f1 :: inc_dup_11e3de90c5f5eff0_s0.curFragsRev, charCount := 212, lineCount := 3, prevRefArt := false, prevRefSub := false }
private theorem inc_dup_11e3de90c5f5eff0_p1 : BrLaw.Evidencia.escanearParte inc_dup_11e3de90c5f5eff0_s0 inc_dup_11e3de90c5f5eff0_c1 = some (inc_dup_11e3de90c5f5eff0_s1, []) :=
  BrLaw.Evidencia.escanearParte_sem_quebra (st := inc_dup_11e3de90c5f5eff0_s0) (p := inc_dup_11e3de90c5f5eff0_c1) (frag := inc_dup_11e3de90c5f5eff0_f1) (n := 75) (by decide +kernel) rfl (by decide)
private theorem inc_dup_11e3de90c5f5eff0_fim : BrLaw.Evidencia.finalizarScan inc_dup_11e3de90c5f5eff0_s1 = some (.cabecalho .inciso 700 false, false) := by decide +kernel
theorem inc_dup_11e3de90c5f5eff0 : BrLaw.Evidencia.DuplicadoExtraidoConfere inc_dup_11e3de90c5f5eff0_evidencia .inciso [700] := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty inc_dup_11e3de90c5f5eff0_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty inc_dup_11e3de90c5f5eff0_p1 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty inc_dup_11e3de90c5f5eff0_s1)))
  exact BrLaw.Evidencia.duplicadoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 inc_dup_11e3de90c5f5eff0_fim (by decide +kernel)

-- LO 5534/2024 | verificada_no_kernel | Inciso duplicado em Art. 16: V
def inc_dup_2ed2376cb5d9469a_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2024-09-25;5534", sourceId := 11244, snapshot := "txt/11244.txt", sha256 := "25c8e2716bd68a253f3a93cf84a978dfb267e8e3f8fd31645b5015478cdec29a", trechoExato := "V - não colocar os braços e cabeça para fora do veículo:\nV - colocar e manter o cinto de segurança afivelado durante todo o", inicio := 12941, fim := 13064, linhaInicio := 229, linhaFim := 230, ponteiroJson := "" }
theorem inc_dup_2ed2376cb5d9469a : BrLaw.Evidencia.DuplicadoExtraidoConfere inc_dup_2ed2376cb5d9469a_evidencia .inciso [500] := by decide +kernel

end BrLaw.Achados.Mcr
