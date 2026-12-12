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

-- LO 5429/2023 | verificada_no_kernel | Inciso duplicado em Art. 38, § 1º: V
private def inc_dup_243159b0d6c08fbe_c0 : String := "V - Adendo 4: Evolução do patrimônio líquido;\n(Segue/Fls. 11)\n\nMUNICÍPIO DE MARECHAL CÂNDIDO RONDON\nESTADO DO PARANA\n(Lei n° 5.429, de 28/06/2023 / Fls.11)\n"
private def inc_dup_243159b0d6c08fbe_c1 : String := "V - Adendo 5: Origem e aplicação dos recursos obtidos com alienação de"
def inc_dup_243159b0d6c08fbe_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2023-06-28;5429", sourceId := 10928, snapshot := "txt/10928.txt", sha256 := "b9e18da17fdb81b5501e8fe484a132b3444ed72270a856def1aad1c60661f003", trechoExato := "", inicio := 24636, fim := 24862, linhaInicio := 422, linhaFim := 428, ponteiroJson := "", trechoPartes := [inc_dup_243159b0d6c08fbe_c0, inc_dup_243159b0d6c08fbe_c1] }
private def inc_dup_243159b0d6c08fbe_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 156, lineCount := 6, prevRefArt := false, prevRefSub := false }
private theorem inc_dup_243159b0d6c08fbe_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial inc_dup_243159b0d6c08fbe_c0 = some (inc_dup_243159b0d6c08fbe_s0, [(.cabecalho .inciso 500 false, false), (.texto, false), (.texto, false), (.texto, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def inc_dup_243159b0d6c08fbe_f1 : List Char := [Char.ofNat 101, Char.ofNat 100, Char.ofNat 32, Char.ofNat 111, Char.ofNat 227, Char.ofNat 231, Char.ofNat 97, Char.ofNat 110, Char.ofNat 101, Char.ofNat 105, Char.ofNat 108, Char.ofNat 97, Char.ofNat 32, Char.ofNat 109, Char.ofNat 111, Char.ofNat 99, Char.ofNat 32, Char.ofNat 115, Char.ofNat 111, Char.ofNat 100, Char.ofNat 105, Char.ofNat 116, Char.ofNat 98, Char.ofNat 111, Char.ofNat 32, Char.ofNat 115, Char.ofNat 111, Char.ofNat 115, Char.ofNat 114, Char.ofNat 117, Char.ofNat 99, Char.ofNat 101, Char.ofNat 114, Char.ofNat 32, Char.ofNat 115, Char.ofNat 111, Char.ofNat 100, Char.ofNat 32, Char.ofNat 111, Char.ofNat 227, Char.ofNat 231, Char.ofNat 97, Char.ofNat 99, Char.ofNat 105, Char.ofNat 108, Char.ofNat 112, Char.ofNat 97, Char.ofNat 32, Char.ofNat 101, Char.ofNat 32, Char.ofNat 109, Char.ofNat 101, Char.ofNat 103, Char.ofNat 105, Char.ofNat 114, Char.ofNat 79, Char.ofNat 32, Char.ofNat 58, Char.ofNat 53, Char.ofNat 32, Char.ofNat 111, Char.ofNat 100, Char.ofNat 110, Char.ofNat 101, Char.ofNat 100, Char.ofNat 65, Char.ofNat 32, Char.ofNat 45, Char.ofNat 32, Char.ofNat 86]
private def inc_dup_243159b0d6c08fbe_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := inc_dup_243159b0d6c08fbe_f1 :: inc_dup_243159b0d6c08fbe_s0.curFragsRev, charCount := 226, lineCount := 6, prevRefArt := false, prevRefSub := false }
private theorem inc_dup_243159b0d6c08fbe_p1 : BrLaw.Evidencia.escanearParte inc_dup_243159b0d6c08fbe_s0 inc_dup_243159b0d6c08fbe_c1 = some (inc_dup_243159b0d6c08fbe_s1, []) :=
  BrLaw.Evidencia.escanearParte_sem_quebra (st := inc_dup_243159b0d6c08fbe_s0) (p := inc_dup_243159b0d6c08fbe_c1) (frag := inc_dup_243159b0d6c08fbe_f1) (n := 70) (by decide +kernel) rfl (by decide)
private theorem inc_dup_243159b0d6c08fbe_fim : BrLaw.Evidencia.finalizarScan inc_dup_243159b0d6c08fbe_s1 = some (.cabecalho .inciso 500 false, false) := by decide +kernel
theorem inc_dup_243159b0d6c08fbe : BrLaw.Evidencia.DuplicadoExtraidoConfere inc_dup_243159b0d6c08fbe_evidencia .inciso [500] := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty inc_dup_243159b0d6c08fbe_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty inc_dup_243159b0d6c08fbe_p1 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty inc_dup_243159b0d6c08fbe_s1)))
  exact BrLaw.Evidencia.duplicadoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 inc_dup_243159b0d6c08fbe_fim (by decide +kernel)

end BrLaw.Achados.Mcr
