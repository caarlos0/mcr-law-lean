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

-- LO 5134/2019 | verificada_no_kernel | Inciso duplicado em Art. 22: I
private def inc_dup_67037a59ab63fd96_c0 : String := "I - a fiscalização do controle interno da Administração Direta e Indireta e de\nentidades de direito privado que recebem recursos do Município de Marechal Cândido\nRondon;\n"
private def inc_dup_67037a59ab63fd96_c1 : String := "             I - regular (fiscalizar e propor medidas) os gastos públicos no que tange à"
def inc_dup_67037a59ab63fd96_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2019-08-16;5134", sourceId := 9853, snapshot := "txt/9853.txt", sha256 := "093c30ead17f414c35f6444dfe85f92d49cf8e571ea8a61ace43379d365fecde", trechoExato := "", inicio := 25689, fim := 25947, linhaInicio := 514, linhaFim := 517, ponteiroJson := "", trechoPartes := [inc_dup_67037a59ab63fd96_c0, inc_dup_67037a59ab63fd96_c1] }
private def inc_dup_67037a59ab63fd96_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 170, lineCount := 3, prevRefArt := false, prevRefSub := false }
private theorem inc_dup_67037a59ab63fd96_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial inc_dup_67037a59ab63fd96_c0 = some (inc_dup_67037a59ab63fd96_s0, [(.cabecalho .inciso 100 false, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def inc_dup_67037a59ab63fd96_f1 : List Char := [Char.ofNat 224, Char.ofNat 32, Char.ofNat 101, Char.ofNat 103, Char.ofNat 110, Char.ofNat 97, Char.ofNat 116, Char.ofNat 32, Char.ofNat 101, Char.ofNat 117, Char.ofNat 113, Char.ofNat 32, Char.ofNat 111, Char.ofNat 110, Char.ofNat 32, Char.ofNat 115, Char.ofNat 111, Char.ofNat 99, Char.ofNat 105, Char.ofNat 108, Char.ofNat 98, Char.ofNat 250, Char.ofNat 112, Char.ofNat 32, Char.ofNat 115, Char.ofNat 111, Char.ofNat 116, Char.ofNat 115, Char.ofNat 97, Char.ofNat 103, Char.ofNat 32, Char.ofNat 115, Char.ofNat 111, Char.ofNat 32, Char.ofNat 41, Char.ofNat 115, Char.ofNat 97, Char.ofNat 100, Char.ofNat 105, Char.ofNat 100, Char.ofNat 101, Char.ofNat 109, Char.ofNat 32, Char.ofNat 114, Char.ofNat 111, Char.ofNat 112, Char.ofNat 111, Char.ofNat 114, Char.ofNat 112, Char.ofNat 32, Char.ofNat 101, Char.ofNat 32, Char.ofNat 114, Char.ofNat 97, Char.ofNat 122, Char.ofNat 105, Char.ofNat 108, Char.ofNat 97, Char.ofNat 99, Char.ofNat 115, Char.ofNat 105, Char.ofNat 102, Char.ofNat 40, Char.ofNat 32, Char.ofNat 114, Char.ofNat 97, Char.ofNat 108, Char.ofNat 117, Char.ofNat 103, Char.ofNat 101, Char.ofNat 114, Char.ofNat 32, Char.ofNat 45, Char.ofNat 32, Char.ofNat 73, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32]
private def inc_dup_67037a59ab63fd96_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := inc_dup_67037a59ab63fd96_f1 :: inc_dup_67037a59ab63fd96_s0.curFragsRev, charCount := 258, lineCount := 3, prevRefArt := false, prevRefSub := false }
private theorem inc_dup_67037a59ab63fd96_p1 : BrLaw.Evidencia.escanearParte inc_dup_67037a59ab63fd96_s0 inc_dup_67037a59ab63fd96_c1 = some (inc_dup_67037a59ab63fd96_s1, []) :=
  BrLaw.Evidencia.escanearParte_sem_quebra (st := inc_dup_67037a59ab63fd96_s0) (p := inc_dup_67037a59ab63fd96_c1) (frag := inc_dup_67037a59ab63fd96_f1) (n := 88) (by decide +kernel) rfl (by decide)
private theorem inc_dup_67037a59ab63fd96_fim : BrLaw.Evidencia.finalizarScan inc_dup_67037a59ab63fd96_s1 = some (.cabecalho .inciso 100 false, false) := by decide +kernel
theorem inc_dup_67037a59ab63fd96 : BrLaw.Evidencia.DuplicadoExtraidoConfere inc_dup_67037a59ab63fd96_evidencia .inciso [100] := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty inc_dup_67037a59ab63fd96_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty inc_dup_67037a59ab63fd96_p1 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty inc_dup_67037a59ab63fd96_s1)))
  exact BrLaw.Evidencia.duplicadoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 inc_dup_67037a59ab63fd96_fim (by decide +kernel)

-- LO 5023/2018 | verificada_no_kernel | Inciso duplicado em Art. 67: V
def inc_dup_a1e75421bfcc4aba_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2018-03-16;5023", sourceId := 9326, snapshot := "txt/9326.txt", sha256 := "1e3e54eb001b90c1edae13da5a30a0c1fcbb67cff661b07400591f627acf8870", trechoExato := "V - licença-paternidade;\nV - gratificação natalina.", inicio := 59849, fim := 59900, linhaInicio := 962, linhaFim := 963, ponteiroJson := "" }
theorem inc_dup_a1e75421bfcc4aba : BrLaw.Evidencia.DuplicadoExtraidoConfere inc_dup_a1e75421bfcc4aba_evidencia .inciso [500] := by decide +kernel

end BrLaw.Achados.Mcr
