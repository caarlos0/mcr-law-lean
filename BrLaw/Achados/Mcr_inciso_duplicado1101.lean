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

-- LO 4761/2015 | verificada_no_kernel | Inciso duplicado em Art. 3: XVII
private def inc_dup_4766bfd97edf0b73_c0 : String := "XVII — integrar-se a outros órgãos e entidades do sistema nacional de trânsito\npara fins de arrecadação e compensação de multas impostas na área de sua competência,\n"
private def inc_dup_4766bfd97edf0b73_c1 : String := "com vistas a unificação do licenciamento, à simplificação e a celeridade das transferências\nde veículos e de prontuários dos condutores, de uma para outra unidade da Federação;\n\n"
private def inc_dup_4766bfd97edf0b73_c2 : String := "XVII — implantar as medidas da Política Nacional de Trânsito e do Programa"
def inc_dup_4766bfd97edf0b73_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2015-06-08;4761", sourceId := 1836, snapshot := "txt/1836.txt", sha256 := "ca94f0cd63358fb3ae7c4369d00f7d73557c31e64666d1b64886b684058aee71", trechoExato := "", inicio := 4441, fim := 4858, linhaInicio := 98, linhaFim := 103, ponteiroJson := "", trechoPartes := [inc_dup_4766bfd97edf0b73_c0, inc_dup_4766bfd97edf0b73_c1, inc_dup_4766bfd97edf0b73_c2] }
private def inc_dup_4766bfd97edf0b73_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 165, lineCount := 2, prevRefArt := true, prevRefSub := false }
private theorem inc_dup_4766bfd97edf0b73_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial inc_dup_4766bfd97edf0b73_c0 = some (inc_dup_4766bfd97edf0b73_s0, [(.cabecalho .inciso 1700 false, false), (.texto, false)]) := by decide +kernel
private def inc_dup_4766bfd97edf0b73_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 343, lineCount := 5, prevRefArt := false, prevRefSub := false }
private theorem inc_dup_4766bfd97edf0b73_p1 : BrLaw.Evidencia.escanearParte inc_dup_4766bfd97edf0b73_s0 inc_dup_4766bfd97edf0b73_c1 = some (inc_dup_4766bfd97edf0b73_s1, [(.texto, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def inc_dup_4766bfd97edf0b73_f2 : List Char := [Char.ofNat 97, Char.ofNat 109, Char.ofNat 97, Char.ofNat 114, Char.ofNat 103, Char.ofNat 111, Char.ofNat 114, Char.ofNat 80, Char.ofNat 32, Char.ofNat 111, Char.ofNat 100, Char.ofNat 32, Char.ofNat 101, Char.ofNat 32, Char.ofNat 111, Char.ofNat 116, Char.ofNat 105, Char.ofNat 115, Char.ofNat 110, Char.ofNat 226, Char.ofNat 114, Char.ofNat 84, Char.ofNat 32, Char.ofNat 101, Char.ofNat 100, Char.ofNat 32, Char.ofNat 108, Char.ofNat 97, Char.ofNat 110, Char.ofNat 111, Char.ofNat 105, Char.ofNat 99, Char.ofNat 97, Char.ofNat 78, Char.ofNat 32, Char.ofNat 97, Char.ofNat 99, Char.ofNat 105, Char.ofNat 116, Char.ofNat 237, Char.ofNat 108, Char.ofNat 111, Char.ofNat 80, Char.ofNat 32, Char.ofNat 97, Char.ofNat 100, Char.ofNat 32, Char.ofNat 115, Char.ofNat 97, Char.ofNat 100, Char.ofNat 105, Char.ofNat 100, Char.ofNat 101, Char.ofNat 109, Char.ofNat 32, Char.ofNat 115, Char.ofNat 97, Char.ofNat 32, Char.ofNat 114, Char.ofNat 97, Char.ofNat 116, Char.ofNat 110, Char.ofNat 97, Char.ofNat 108, Char.ofNat 112, Char.ofNat 109, Char.ofNat 105, Char.ofNat 32, Char.ofNat 8212, Char.ofNat 32, Char.ofNat 73, Char.ofNat 73, Char.ofNat 86, Char.ofNat 88]
private def inc_dup_4766bfd97edf0b73_s2 : BrLaw.Evidencia.CursorScan := { curFragsRev := inc_dup_4766bfd97edf0b73_f2 :: inc_dup_4766bfd97edf0b73_s1.curFragsRev, charCount := 417, lineCount := 5, prevRefArt := false, prevRefSub := false }
private theorem inc_dup_4766bfd97edf0b73_p2 : BrLaw.Evidencia.escanearParte inc_dup_4766bfd97edf0b73_s1 inc_dup_4766bfd97edf0b73_c2 = some (inc_dup_4766bfd97edf0b73_s2, []) :=
  BrLaw.Evidencia.escanearParte_sem_quebra (st := inc_dup_4766bfd97edf0b73_s1) (p := inc_dup_4766bfd97edf0b73_c2) (frag := inc_dup_4766bfd97edf0b73_f2) (n := 74) (by decide +kernel) rfl (by decide)
private theorem inc_dup_4766bfd97edf0b73_fim : BrLaw.Evidencia.finalizarScan inc_dup_4766bfd97edf0b73_s2 = some (.cabecalho .inciso 1700 false, false) := by decide +kernel
theorem inc_dup_4766bfd97edf0b73 : BrLaw.Evidencia.DuplicadoExtraidoConfere inc_dup_4766bfd97edf0b73_evidencia .inciso [1700] := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty inc_dup_4766bfd97edf0b73_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty inc_dup_4766bfd97edf0b73_p1 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty inc_dup_4766bfd97edf0b73_p2 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty inc_dup_4766bfd97edf0b73_s2))))
  exact BrLaw.Evidencia.duplicadoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 inc_dup_4766bfd97edf0b73_fim (by decide +kernel)

-- LO 5074/2018 | verificada_no_kernel | Inciso duplicado em Art. 3: V
def inc_dup_4b6e9d5c62c1c133_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2018-10-04;5074", sourceId := 9562, snapshot := "txt/9562.txt", sha256 := "b06f2a8dffbfd63642cb89f839388e86493ff80a50a10ee7005b1652386f3c27", trechoExato := "V - Órgãos municipais gestores das políticas de Assistência Social,\nEaucação, Saúde, Habitação, Esporte, Cultura e Lazer:\nV - Conselho (s) Tutelar (es).", inicio := 2400, fim := 2552, linhaInicio := 47, linhaFim := 49, ponteiroJson := "" }
theorem inc_dup_4b6e9d5c62c1c133 : BrLaw.Evidencia.DuplicadoExtraidoConfere inc_dup_4b6e9d5c62c1c133_evidencia .inciso [500] := by decide +kernel

-- LO 4772/2015 | verificada_no_kernel | Inciso duplicado em Art. 10: X
def inc_dup_8feebad407e07275_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2015-07-02;4772", sourceId := 1847, snapshot := "txt/1847.txt", sha256 := "bfe4743b50eab63301b1bccba161b556a7e0ca01789b7d67dd5c59051b93ebd3", trechoExato := "X - Quadro Demonstrativo do saldo da dívida fundada (Princípio da\nTrar sparência, Art. 48 da LRF);\nX - a demonstração do orçamento de capital de forma demonstrar a", inicio := 6968, fim := 7131, linhaInicio := 131, linhaFim := 133, ponteiroJson := "" }
theorem inc_dup_8feebad407e07275 : BrLaw.Evidencia.DuplicadoExtraidoConfere inc_dup_8feebad407e07275_evidencia .inciso [1000] := by decide +kernel

-- LO 5106/2019 | verificada_no_kernel | Inciso duplicado em Art. 4: V
def inc_dup_bf0ac3038229a6cf_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2019-02-12;5106", sourceId := 9684, snapshot := "txt/9684.txt", sha256 := "9928c95be6ec4132136e6e348d921a07d79a7da2a0c4ee60a47e62e687a5c8e7", trechoExato := "V - Setor de Fiscalização;\nV - Setor de Assessoria Jurídica;", inicio := 4499, fim := 4559, linhaInicio := 85, linhaFim := 86, ponteiroJson := "" }
theorem inc_dup_bf0ac3038229a6cf : BrLaw.Evidencia.DuplicadoExtraidoConfere inc_dup_bf0ac3038229a6cf_evidencia .inciso [500] := by decide +kernel

-- LO 5239/2021 | verificada_no_kernel | Inciso duplicado em Art. 2: I
def inc_dup_d0b44a208d32c8ff_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2021-04-27;5239", sourceId := 10303, snapshot := "txt/10303.txt", sha256 := "066cb790deaaf4b7cdbc6d925c1ad167e5dcc6b7b6aa1136f2fcfb5e87f08aa0", trechoExato := "I - elaborar e propor modificações em seu Regimento Interno;\n             I - colaborar com os demais órgãos da administração pública municipal no", inicio := 1250, fim := 1396, linhaInicio := 32, linhaFim := 33, ponteiroJson := "" }
theorem inc_dup_d0b44a208d32c8ff : BrLaw.Evidencia.DuplicadoExtraidoConfere inc_dup_d0b44a208d32c8ff_evidencia .inciso [100] := by decide +kernel

-- LO 5706/2026 | verificada_no_kernel | Inciso duplicado em Art. 6: V
def inc_dup_f26f325fcd645ae8_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2026-07-10;5706", sourceId := 12532, snapshot := "txt/12532.txt", sha256 := "127066ff7992d00b0ddbad66b0a55e4e573576797da2eaac192b3e663f0f05ca", trechoExato := "V - das Receitas;\nV - das Despesas;", inicio := 4158, fim := 4193, linhaInicio := 72, linhaFim := 73, ponteiroJson := "" }
theorem inc_dup_f26f325fcd645ae8 : BrLaw.Evidencia.DuplicadoExtraidoConfere inc_dup_f26f325fcd645ae8_evidencia .inciso [500] := by decide +kernel

end BrLaw.Achados.Mcr
