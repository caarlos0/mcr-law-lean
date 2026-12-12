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

-- LO 3266/2000 | verificada_no_kernel | Inciso duplicado em Art. 2: II
def inc_dup_15dc1fea8928caf6_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2000-06-30;3266", sourceId := 15057, snapshot := "txt/15057.txt", sha256 := "ef298fded36077beb782d314ea72edfc9efcca74534d88b46ed08a0165a58a0a", trechoExato := "II - orçamento dos Poderes Executivo e Legislativo;\nII - orçamento das Autarquias, Fundações e Sociedade de Economia", inicio := 856, fim := 972, linhaInicio := 19, linhaFim := 20, ponteiroJson := "" }
theorem inc_dup_15dc1fea8928caf6 : BrLaw.Evidencia.DuplicadoExtraidoConfere inc_dup_15dc1fea8928caf6_evidencia .inciso [200] := by decide +kernel

-- LO 5643/2025 | verificada_no_kernel | Inciso duplicado em Art. 52: V
def inc_dup_1a18a18103436778_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2025-11-27;5643", sourceId := 11574, snapshot := "txt/11574.txt", sha256 := "a56c5f7d265ef027a4780d18b3eb4d84f4b3bded699870929a666e2ccb45efef", trechoExato := "V - data da autuação do precatório;\nV - nome do beneficiário, e número de sua inscrição no Cadastro de Pessoas", inicio := 40352, fim := 40462, linhaInicio := 642, linhaFim := 643, ponteiroJson := "" }
theorem inc_dup_1a18a18103436778 : BrLaw.Evidencia.DuplicadoExtraidoConfere inc_dup_1a18a18103436778_evidencia .inciso [500] := by decide +kernel

-- LO 4613/2013 | verificada_no_kernel | Inciso duplicado em Art. 9: II
def inc_dup_383078dbdf4f3b9d_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2013-12-03;4613", sourceId := 1651, snapshot := "txt/1651.txt", sha256 := "823e3911f1e28abe078afb8a84988b6201374467ded2bc29362d70744db8dcf4", trechoExato := "II - para as infrações médias: valor correspondente a 3 (três) URI;\n\nII - para as infrações graves: valor correspondente a 5 (cinco) URI;", inicio := 7598, fim := 7735, linhaInicio := 175, linhaFim := 177, ponteiroJson := "" }
theorem inc_dup_383078dbdf4f3b9d : BrLaw.Evidencia.DuplicadoExtraidoConfere inc_dup_383078dbdf4f3b9d_evidencia .inciso [200] := by decide +kernel

-- LO 5620/2025 | verificada_no_kernel | Inciso duplicado em Art. 4: X
private def inc_dup_7e07d0a4b83bcdac_c0 : String := "X - oferecer subsídios para elaboração de anteprojetos de Lei atinentes aos\ninteresses das pessoas com deficiência;\n"
private def inc_dup_7e07d0a4b83bcdac_c1 : String := "X - pronunciar-se, emitir pareceres e prestar informações sobre assuntos que"
def inc_dup_7e07d0a4b83bcdac_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2025-10-02;5620", sourceId := 11510, snapshot := "txt/11510.txt", sha256 := "23101ea272859fc565d3c5c0b325dd0ca7207bf3e123ada9896b9296ec1c9ea9", trechoExato := "", inicio := 3819, fim := 4011, linhaInicio := 62, linhaFim := 64, ponteiroJson := "", trechoPartes := [inc_dup_7e07d0a4b83bcdac_c0, inc_dup_7e07d0a4b83bcdac_c1] }
private def inc_dup_7e07d0a4b83bcdac_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 116, lineCount := 2, prevRefArt := false, prevRefSub := false }
private theorem inc_dup_7e07d0a4b83bcdac_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial inc_dup_7e07d0a4b83bcdac_c0 = some (inc_dup_7e07d0a4b83bcdac_s0, [(.cabecalho .inciso 1000 false, false), (.texto, false)]) := by decide +kernel
private def inc_dup_7e07d0a4b83bcdac_f1 : List Char := [Char.ofNat 101, Char.ofNat 117, Char.ofNat 113, Char.ofNat 32, Char.ofNat 115, Char.ofNat 111, Char.ofNat 116, Char.ofNat 110, Char.ofNat 117, Char.ofNat 115, Char.ofNat 115, Char.ofNat 97, Char.ofNat 32, Char.ofNat 101, Char.ofNat 114, Char.ofNat 98, Char.ofNat 111, Char.ofNat 115, Char.ofNat 32, Char.ofNat 115, Char.ofNat 101, Char.ofNat 245, Char.ofNat 231, Char.ofNat 97, Char.ofNat 109, Char.ofNat 114, Char.ofNat 111, Char.ofNat 102, Char.ofNat 110, Char.ofNat 105, Char.ofNat 32, Char.ofNat 114, Char.ofNat 97, Char.ofNat 116, Char.ofNat 115, Char.ofNat 101, Char.ofNat 114, Char.ofNat 112, Char.ofNat 32, Char.ofNat 101, Char.ofNat 32, Char.ofNat 115, Char.ofNat 101, Char.ofNat 114, Char.ofNat 101, Char.ofNat 99, Char.ofNat 101, Char.ofNat 114, Char.ofNat 97, Char.ofNat 112, Char.ofNat 32, Char.ofNat 114, Char.ofNat 105, Char.ofNat 116, Char.ofNat 105, Char.ofNat 109, Char.ofNat 101, Char.ofNat 32, Char.ofNat 44, Char.ofNat 101, Char.ofNat 115, Char.ofNat 45, Char.ofNat 114, Char.ofNat 97, Char.ofNat 105, Char.ofNat 99, Char.ofNat 110, Char.ofNat 117, Char.ofNat 110, Char.ofNat 111, Char.ofNat 114, Char.ofNat 112, Char.ofNat 32, Char.ofNat 45, Char.ofNat 32, Char.ofNat 88]
private def inc_dup_7e07d0a4b83bcdac_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := inc_dup_7e07d0a4b83bcdac_f1 :: inc_dup_7e07d0a4b83bcdac_s0.curFragsRev, charCount := 192, lineCount := 2, prevRefArt := false, prevRefSub := false }
private theorem inc_dup_7e07d0a4b83bcdac_p1 : BrLaw.Evidencia.escanearParte inc_dup_7e07d0a4b83bcdac_s0 inc_dup_7e07d0a4b83bcdac_c1 = some (inc_dup_7e07d0a4b83bcdac_s1, []) :=
  BrLaw.Evidencia.escanearParte_sem_quebra (st := inc_dup_7e07d0a4b83bcdac_s0) (p := inc_dup_7e07d0a4b83bcdac_c1) (frag := inc_dup_7e07d0a4b83bcdac_f1) (n := 76) (by decide +kernel) rfl (by decide)
private theorem inc_dup_7e07d0a4b83bcdac_fim : BrLaw.Evidencia.finalizarScan inc_dup_7e07d0a4b83bcdac_s1 = some (.cabecalho .inciso 1000 false, false) := by decide +kernel
theorem inc_dup_7e07d0a4b83bcdac : BrLaw.Evidencia.DuplicadoExtraidoConfere inc_dup_7e07d0a4b83bcdac_evidencia .inciso [1000] := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty inc_dup_7e07d0a4b83bcdac_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty inc_dup_7e07d0a4b83bcdac_p1 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty inc_dup_7e07d0a4b83bcdac_s1)))
  exact BrLaw.Evidencia.duplicadoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 inc_dup_7e07d0a4b83bcdac_fim (by decide +kernel)

-- LO 5429/2023 | verificada_no_kernel | Inciso duplicado em Art. 40: V
def inc_dup_84d9681c1535741c_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2023-06-28;5429", sourceId := 10928, snapshot := "txt/10928.txt", sha256 := "b9e18da17fdb81b5501e8fe484a132b3444ed72270a856def1aad1c60661f003", trechoExato := "V - racionalização de despesas com horas extras;\nV - exoneração de servidores ocupantes de cargos em comissão; e", inicio := 27003, fim := 27115, linhaInicio := 460, linhaFim := 461, ponteiroJson := "" }
theorem inc_dup_84d9681c1535741c : BrLaw.Evidencia.DuplicadoExtraidoConfere inc_dup_84d9681c1535741c_evidencia .inciso [500] := by decide +kernel

-- LC 129/2021 | nao_verificada | Inciso duplicado em Art. 231-B: I
def inc_dup_c511f5621dce2611_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "inciso_duplicado_1", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2021-06-29;129", sourceId := 10353, snapshot := "txt/10353.txt", sha256 := "a8722af6d9f4ca7a882da4556b91d40ad5b42c32e8319f6de91f1fd9b9ee5af0", trechoExato := "I- extinção do usufruto;", inicio := 3749, fim := 3773, linhaInicio := 105, linhaFim := 105, ponteiroJson := "" }, { papel := "inciso_duplicado_2", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2021-06-29;129", sourceId := 10353, snapshot := "txt/10353.txt", sha256 := "a8722af6d9f4ca7a882da4556b91d40ad5b42c32e8319f6de91f1fd9b9ee5af0", trechoExato := "I - nos 02 (dois) anos anteriores e nos 02 (dois) anos subsequentes à", inicio := 5690, fim := 5759, linhaInicio := 154, linhaFim := 154, ponteiroJson := "" }]
theorem inc_dup_c511f5621dce2611 : BrLaw.Evidencia.RegraSobreDadosExtraidos inc_dup_c511f5621dce2611_evidencias (BrLaw.todosDuplicados [100, 400, 500, 600, 700, 800, 900, 100] [100] = true) := by decide +kernel

-- LO 5353/2022 | verificada_no_kernel | Inciso duplicado em Art. 8: XI
private def inc_dup_fe3a4db9d525a964_c0 : String := "XI - cópia da declaração de imposto de renda da pessoa jurídica ou\ndocumento equivalente, dispensada em caso de novo empreendimento.\n"
private def inc_dup_fe3a4db9d525a964_c1 : String := "XI - certidão simplificada atualizada, emitida pela Junta Comercial do"
def inc_dup_fe3a4db9d525a964_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2022-07-08;5353", sourceId := 10674, snapshot := "txt/10674.txt", sha256 := "cf27a17f61873795d5dc60d1c3d881f45f5988eb90b14f7cd8aef280f48827b5", trechoExato := "", inicio := 11907, fim := 12110, linhaInicio := 223, linhaFim := 225, ponteiroJson := "", trechoPartes := [inc_dup_fe3a4db9d525a964_c0, inc_dup_fe3a4db9d525a964_c1] }
private def inc_dup_fe3a4db9d525a964_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 133, lineCount := 2, prevRefArt := false, prevRefSub := false }
private theorem inc_dup_fe3a4db9d525a964_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial inc_dup_fe3a4db9d525a964_c0 = some (inc_dup_fe3a4db9d525a964_s0, [(.cabecalho .inciso 1100 false, false), (.texto, false)]) := by decide +kernel
private def inc_dup_fe3a4db9d525a964_f1 : List Char := [Char.ofNat 111, Char.ofNat 100, Char.ofNat 32, Char.ofNat 108, Char.ofNat 97, Char.ofNat 105, Char.ofNat 99, Char.ofNat 114, Char.ofNat 101, Char.ofNat 109, Char.ofNat 111, Char.ofNat 67, Char.ofNat 32, Char.ofNat 97, Char.ofNat 116, Char.ofNat 110, Char.ofNat 117, Char.ofNat 74, Char.ofNat 32, Char.ofNat 97, Char.ofNat 108, Char.ofNat 101, Char.ofNat 112, Char.ofNat 32, Char.ofNat 97, Char.ofNat 100, Char.ofNat 105, Char.ofNat 116, Char.ofNat 105, Char.ofNat 109, Char.ofNat 101, Char.ofNat 32, Char.ofNat 44, Char.ofNat 97, Char.ofNat 100, Char.ofNat 97, Char.ofNat 122, Char.ofNat 105, Char.ofNat 108, Char.ofNat 97, Char.ofNat 117, Char.ofNat 116, Char.ofNat 97, Char.ofNat 32, Char.ofNat 97, Char.ofNat 100, Char.ofNat 97, Char.ofNat 99, Char.ofNat 105, Char.ofNat 102, Char.ofNat 105, Char.ofNat 108, Char.ofNat 112, Char.ofNat 109, Char.ofNat 105, Char.ofNat 115, Char.ofNat 32, Char.ofNat 111, Char.ofNat 227, Char.ofNat 100, Char.ofNat 105, Char.ofNat 116, Char.ofNat 114, Char.ofNat 101, Char.ofNat 99, Char.ofNat 32, Char.ofNat 45, Char.ofNat 32, Char.ofNat 73, Char.ofNat 88]
private def inc_dup_fe3a4db9d525a964_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := inc_dup_fe3a4db9d525a964_f1 :: inc_dup_fe3a4db9d525a964_s0.curFragsRev, charCount := 203, lineCount := 2, prevRefArt := false, prevRefSub := false }
private theorem inc_dup_fe3a4db9d525a964_p1 : BrLaw.Evidencia.escanearParte inc_dup_fe3a4db9d525a964_s0 inc_dup_fe3a4db9d525a964_c1 = some (inc_dup_fe3a4db9d525a964_s1, []) :=
  BrLaw.Evidencia.escanearParte_sem_quebra (st := inc_dup_fe3a4db9d525a964_s0) (p := inc_dup_fe3a4db9d525a964_c1) (frag := inc_dup_fe3a4db9d525a964_f1) (n := 70) (by decide +kernel) rfl (by decide)
private theorem inc_dup_fe3a4db9d525a964_fim : BrLaw.Evidencia.finalizarScan inc_dup_fe3a4db9d525a964_s1 = some (.cabecalho .inciso 1100 false, false) := by decide +kernel
theorem inc_dup_fe3a4db9d525a964 : BrLaw.Evidencia.DuplicadoExtraidoConfere inc_dup_fe3a4db9d525a964_evidencia .inciso [1100] := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty inc_dup_fe3a4db9d525a964_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty inc_dup_fe3a4db9d525a964_p1 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty inc_dup_fe3a4db9d525a964_s1)))
  exact BrLaw.Evidencia.duplicadoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 inc_dup_fe3a4db9d525a964_fim (by decide +kernel)

end BrLaw.Achados.Mcr
