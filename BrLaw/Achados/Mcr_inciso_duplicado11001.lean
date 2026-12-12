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

-- LO 5353/2022 | verificada_no_kernel | Inciso duplicado em Art. 21: X
private def inc_dup_7326585c7b95d1ae_c0 : String := "X - última folha de pagamento, comprovada pelo Cadastro Geral de\nEmpregados - CAGED, ou outro documento que o substituir, (dispensado quando\nnovo empreendimento);\n"
private def inc_dup_7326585c7b95d1ae_c1 : String := "X - cópia da declaração de imposto de renda da pessoa jurídica ou"
def inc_dup_7326585c7b95d1ae_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2022-07-08;5353", sourceId := 10674, snapshot := "txt/10674.txt", sha256 := "cf27a17f61873795d5dc60d1c3d881f45f5988eb90b14f7cd8aef280f48827b5", trechoExato := "", inicio := 22632, fim := 22860, linhaInicio := 406, linhaFim := 409, ponteiroJson := "", trechoPartes := [inc_dup_7326585c7b95d1ae_c0, inc_dup_7326585c7b95d1ae_c1] }
private def inc_dup_7326585c7b95d1ae_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 163, lineCount := 3, prevRefArt := false, prevRefSub := false }
private theorem inc_dup_7326585c7b95d1ae_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial inc_dup_7326585c7b95d1ae_c0 = some (inc_dup_7326585c7b95d1ae_s0, [(.cabecalho .inciso 1000 false, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def inc_dup_7326585c7b95d1ae_f1 : List Char := [Char.ofNat 117, Char.ofNat 111, Char.ofNat 32, Char.ofNat 97, Char.ofNat 99, Char.ofNat 105, Char.ofNat 100, Char.ofNat 237, Char.ofNat 114, Char.ofNat 117, Char.ofNat 106, Char.ofNat 32, Char.ofNat 97, Char.ofNat 111, Char.ofNat 115, Char.ofNat 115, Char.ofNat 101, Char.ofNat 112, Char.ofNat 32, Char.ofNat 97, Char.ofNat 100, Char.ofNat 32, Char.ofNat 97, Char.ofNat 100, Char.ofNat 110, Char.ofNat 101, Char.ofNat 114, Char.ofNat 32, Char.ofNat 101, Char.ofNat 100, Char.ofNat 32, Char.ofNat 111, Char.ofNat 116, Char.ofNat 115, Char.ofNat 111, Char.ofNat 112, Char.ofNat 109, Char.ofNat 105, Char.ofNat 32, Char.ofNat 101, Char.ofNat 100, Char.ofNat 32, Char.ofNat 111, Char.ofNat 227, Char.ofNat 231, Char.ofNat 97, Char.ofNat 114, Char.ofNat 97, Char.ofNat 108, Char.ofNat 99, Char.ofNat 101, Char.ofNat 100, Char.ofNat 32, Char.ofNat 97, Char.ofNat 100, Char.ofNat 32, Char.ofNat 97, Char.ofNat 105, Char.ofNat 112, Char.ofNat 243, Char.ofNat 99, Char.ofNat 32, Char.ofNat 45, Char.ofNat 32, Char.ofNat 88]
private def inc_dup_7326585c7b95d1ae_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := inc_dup_7326585c7b95d1ae_f1 :: inc_dup_7326585c7b95d1ae_s0.curFragsRev, charCount := 228, lineCount := 3, prevRefArt := false, prevRefSub := false }
private theorem inc_dup_7326585c7b95d1ae_p1 : BrLaw.Evidencia.escanearParte inc_dup_7326585c7b95d1ae_s0 inc_dup_7326585c7b95d1ae_c1 = some (inc_dup_7326585c7b95d1ae_s1, []) :=
  BrLaw.Evidencia.escanearParte_sem_quebra (st := inc_dup_7326585c7b95d1ae_s0) (p := inc_dup_7326585c7b95d1ae_c1) (frag := inc_dup_7326585c7b95d1ae_f1) (n := 65) (by decide +kernel) rfl (by decide)
private theorem inc_dup_7326585c7b95d1ae_fim : BrLaw.Evidencia.finalizarScan inc_dup_7326585c7b95d1ae_s1 = some (.cabecalho .inciso 1000 false, false) := by decide +kernel
theorem inc_dup_7326585c7b95d1ae : BrLaw.Evidencia.DuplicadoExtraidoConfere inc_dup_7326585c7b95d1ae_evidencia .inciso [1000] := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty inc_dup_7326585c7b95d1ae_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty inc_dup_7326585c7b95d1ae_p1 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty inc_dup_7326585c7b95d1ae_s1)))
  exact BrLaw.Evidencia.duplicadoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 inc_dup_7326585c7b95d1ae_fim (by decide +kernel)

-- LC 97/2015 | verificada_no_kernel | Inciso duplicado em Art. 66: II
private def inc_dup_83c9e5d4676522ae_c0 : String := "II - Seja dotada de corrimão de um lado até a largura de 1.10m (um\nmetro e dez centímetros) e nos dois lados para larguras superiores;\n"
private def inc_dup_83c9e5d4676522ae_c1 : String := "II) - Ter patamar mínimo de 80 cm (oitenta centimetros), ou da largura"
def inc_dup_83c9e5d4676522ae_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2015-06-11;97", sourceId := 1837, snapshot := "txt/1837.txt", sha256 := "c6b794beae68458beccd269c18ea87cf534a965ae29adf3f31ab8d2ff0373f4f", trechoExato := "", inicio := 27795, fim := 28000, linhaInicio := 569, linhaFim := 571, ponteiroJson := "", trechoPartes := [inc_dup_83c9e5d4676522ae_c0, inc_dup_83c9e5d4676522ae_c1] }
private def inc_dup_83c9e5d4676522ae_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 135, lineCount := 2, prevRefArt := false, prevRefSub := false }
private theorem inc_dup_83c9e5d4676522ae_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial inc_dup_83c9e5d4676522ae_c0 = some (inc_dup_83c9e5d4676522ae_s0, [(.cabecalho .inciso 200 false, false), (.texto, false)]) := by decide +kernel
private def inc_dup_83c9e5d4676522ae_f1 : List Char := [Char.ofNat 97, Char.ofNat 114, Char.ofNat 117, Char.ofNat 103, Char.ofNat 114, Char.ofNat 97, Char.ofNat 108, Char.ofNat 32, Char.ofNat 97, Char.ofNat 100, Char.ofNat 32, Char.ofNat 117, Char.ofNat 111, Char.ofNat 32, Char.ofNat 44, Char.ofNat 41, Char.ofNat 115, Char.ofNat 111, Char.ofNat 114, Char.ofNat 116, Char.ofNat 101, Char.ofNat 109, Char.ofNat 105, Char.ofNat 116, Char.ofNat 110, Char.ofNat 101, Char.ofNat 99, Char.ofNat 32, Char.ofNat 97, Char.ofNat 116, Char.ofNat 110, Char.ofNat 101, Char.ofNat 116, Char.ofNat 105, Char.ofNat 111, Char.ofNat 40, Char.ofNat 32, Char.ofNat 109, Char.ofNat 99, Char.ofNat 32, Char.ofNat 48, Char.ofNat 56, Char.ofNat 32, Char.ofNat 101, Char.ofNat 100, Char.ofNat 32, Char.ofNat 111, Char.ofNat 109, Char.ofNat 105, Char.ofNat 110, Char.ofNat 237, Char.ofNat 109, Char.ofNat 32, Char.ofNat 114, Char.ofNat 97, Char.ofNat 109, Char.ofNat 97, Char.ofNat 116, Char.ofNat 97, Char.ofNat 112, Char.ofNat 32, Char.ofNat 114, Char.ofNat 101, Char.ofNat 84, Char.ofNat 32, Char.ofNat 45, Char.ofNat 32, Char.ofNat 41, Char.ofNat 73, Char.ofNat 73]
private def inc_dup_83c9e5d4676522ae_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := inc_dup_83c9e5d4676522ae_f1 :: inc_dup_83c9e5d4676522ae_s0.curFragsRev, charCount := 205, lineCount := 2, prevRefArt := false, prevRefSub := false }
private theorem inc_dup_83c9e5d4676522ae_p1 : BrLaw.Evidencia.escanearParte inc_dup_83c9e5d4676522ae_s0 inc_dup_83c9e5d4676522ae_c1 = some (inc_dup_83c9e5d4676522ae_s1, []) :=
  BrLaw.Evidencia.escanearParte_sem_quebra (st := inc_dup_83c9e5d4676522ae_s0) (p := inc_dup_83c9e5d4676522ae_c1) (frag := inc_dup_83c9e5d4676522ae_f1) (n := 70) (by decide +kernel) rfl (by decide)
private theorem inc_dup_83c9e5d4676522ae_fim : BrLaw.Evidencia.finalizarScan inc_dup_83c9e5d4676522ae_s1 = some (.cabecalho .inciso 200 false, false) := by decide +kernel
theorem inc_dup_83c9e5d4676522ae : BrLaw.Evidencia.DuplicadoExtraidoConfere inc_dup_83c9e5d4676522ae_evidencia .inciso [200] := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty inc_dup_83c9e5d4676522ae_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty inc_dup_83c9e5d4676522ae_p1 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty inc_dup_83c9e5d4676522ae_s1)))
  exact BrLaw.Evidencia.duplicadoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 inc_dup_83c9e5d4676522ae_fim (by decide +kernel)

end BrLaw.Achados.Mcr
