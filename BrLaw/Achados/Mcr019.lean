import BrLaw.Model
import BrLaw.Texto
import BrLaw.Historico
import BrLaw.Regras
import BrLaw.Evidencia
import BrLaw.Quorum

/-!
# BrLaw.Achados.Mcr019

Arquivo gerado automaticamente por `scripts/gen_lean.py`.
Cada achado gera uma proposição para checagem pelo kernel (`decide +kernel`),
distinguindo decodificação verificada no kernel (`DataExtraidaConfere`) de
regras sobre dados extraídos sem prova da extração (`RegraSobreDadosExtraidos`).
-/
namespace BrLaw.Achados.Mcr019

-- MCR-01441 | LO 3245/2000 | nao_verificada | Artigo 2º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01441_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2000-04-10;3245", sourceId := 15092, snapshot := "txt/15092.txt", sha256 := "cc81f6f3ac08f73f7a27279a76741bb1e306c3315f5d0fe032d2ad33b9604e32", trechoExato := "Artigo 2º - Os recursos para a concessão dos benefícios serão oriundos", inicio := 630, fim := 700, linhaInicio := 18, linhaFim := 18, ponteiroJson := "" }]
theorem fmt_art_01441 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01441_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-01442 | LO 3245/2000 | nao_verificada | Artigo 3º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01442_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2000-04-10;3245", sourceId := 15092, snapshot := "txt/15092.txt", sha256 := "cc81f6f3ac08f73f7a27279a76741bb1e306c3315f5d0fe032d2ad33b9604e32", trechoExato := "Artigo 3º — Somente poderão ser beneficiadas empresas, cujos propri-", inicio := 955, fim := 1023, linhaInicio := 26, linhaFim := 26, ponteiroJson := "" }]
theorem fmt_art_01442 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01442_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 3 false true = false) := by decide +kernel

-- MCR-01443 | LO 3245/2000 | nao_verificada | Artigo 4º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01443_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2000-04-10;3245", sourceId := 15092, snapshot := "txt/15092.txt", sha256 := "cc81f6f3ac08f73f7a27279a76741bb1e306c3315f5d0fe032d2ad33b9604e32", trechoExato := "Artigo 4º - Fica autorizado o Município a firmar convênios para atender", inicio := 1219, fim := 1290, linhaInicio := 31, linhaFim := 31, ponteiroJson := "" }]
theorem fmt_art_01443 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01443_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 4 false true = false) := by decide +kernel

-- MCR-01444 | LO 3245/2000 | nao_verificada | Artigo 5º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01444_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2000-04-10;3245", sourceId := 15092, snapshot := "txt/15092.txt", sha256 := "cc81f6f3ac08f73f7a27279a76741bb1e306c3315f5d0fe032d2ad33b9604e32", trechoExato := "Artigo 5º - Esta Lei entrará em vigor na data de sua publicação, revo-", inicio := 1323, fim := 1393, linhaInicio := 34, linhaFim := 34, ponteiroJson := "" }]
theorem fmt_art_01444 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01444_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 5 false true = false) := by decide +kernel

-- MCR-01445 | LO 3237/1999 | nao_verificada | Artigo 1°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01445_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2000-02-22;3237", sourceId := 15030, snapshot := "txt/15030.txt", sha256 := "90ae9766ba7c0f02f99d14781040c544469c32b773f431b9f4433ca5b43769f3", trechoExato := "Artigo 1° - Fica o Chefe do Poder Executivo Municipal autorizado a con-", inicio := 401, fim := 472, linhaInicio := 12, linhaFim := 12, ponteiroJson := "" }]
theorem fmt_art_01445 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01445_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 1 false true = false) := by decide +kernel

-- MCR-01446 | LO 3237/1999 | nao_verificada | Artigo 2°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01446_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2000-02-22;3237", sourceId := 15030, snapshot := "txt/15030.txt", sha256 := "90ae9766ba7c0f02f99d14781040c544469c32b773f431b9f4433ca5b43769f3", trechoExato := "Artigo 2° - O Chefe do Poder Executivo Municipal fica igualmente autori-", inicio := 1685, fim := 1757, linhaInicio := 29, linhaFim := 29, ponteiroJson := "" }]
theorem fmt_art_01446 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01446_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-01447 | LO 3237/1999 | nao_verificada | Artigo 3°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01447_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2000-02-22;3237", sourceId := 15030, snapshot := "txt/15030.txt", sha256 := "90ae9766ba7c0f02f99d14781040c544469c32b773f431b9f4433ca5b43769f3", trechoExato := "Artigo 3° - As despesas decorrentes com a execução desta Lei, correrão", inicio := 1884, fim := 1954, linhaInicio := 32, linhaFim := 32, ponteiroJson := "" }]
theorem fmt_art_01447 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01447_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 3 false true = false) := by decide +kernel

-- MCR-01448 | LO 3237/1999 | nao_verificada | Artigo 4°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01448_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2000-02-22;3237", sourceId := 15030, snapshot := "txt/15030.txt", sha256 := "90ae9766ba7c0f02f99d14781040c544469c32b773f431b9f4433ca5b43769f3", trechoExato := "Artigo 4° - A empresa beneficiada fica comprometida com a geração", inicio := 2198, fim := 2263, linhaInicio := 41, linhaFim := 41, ponteiroJson := "" }]
theorem fmt_art_01448 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01448_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 4 false true = false) := by decide +kernel

-- MCR-01449 | LO 3237/1999 | nao_verificada | Artigo 5°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01449_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2000-02-22;3237", sourceId := 15030, snapshot := "txt/15030.txt", sha256 := "90ae9766ba7c0f02f99d14781040c544469c32b773f431b9f4433ca5b43769f3", trechoExato := "Artigo 5° - O Poder Executivo fiscalizará e acompanhará o empréstimo", inicio := 2422, fim := 2490, linhaInicio := 44, linhaFim := 44, ponteiroJson := "" }]
theorem fmt_art_01449 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01449_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 5 false true = false) := by decide +kernel

-- MCR-01450 | LO 3237/1999 | nao_verificada | Artigo 6°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01450_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2000-02-22;3237", sourceId := 15030, snapshot := "txt/15030.txt", sha256 := "90ae9766ba7c0f02f99d14781040c544469c32b773f431b9f4433ca5b43769f3", trechoExato := "Artigo 6° - Esta Lei entrará em vigor na data de sua publicação, revoga-", inicio := 2685, fim := 2757, linhaInicio := 48, linhaFim := 48, ponteiroJson := "" }]
theorem fmt_art_01450 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01450_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 6 false true = false) := by decide +kernel

-- MCR-01451 | LO 3233/1999 | nao_verificada | Artigo 1°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01451_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1999-12-22;3233", sourceId := 15026, snapshot := "txt/15026.txt", sha256 := "dbb4e45f4b09f607733fd33c4a8fb7092ffbad301aec059872770262f2fef06e", trechoExato := "Artigo 1° - Fica o Chefe do Poder Executivo Municipal autorizado a de-", inicio := 375, fim := 445, linhaInicio := 11, linhaFim := 11, ponteiroJson := "" }]
theorem fmt_art_01451 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01451_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 1 false true = false) := by decide +kernel

-- MCR-01452 | LO 3233/1999 | nao_verificada | Artigo 2°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01452_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1999-12-22;3233", sourceId := 15026, snapshot := "txt/15026.txt", sha256 := "dbb4e45f4b09f607733fd33c4a8fb7092ffbad301aec059872770262f2fef06e", trechoExato := "Artigo 2° - Fica também o Chefe do Poder Executivo Municipal autoriza-", inicio := 791, fim := 861, linhaInicio := 17, linhaFim := 17, ponteiroJson := "" }]
theorem fmt_art_01452 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01452_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-01453 | LO 3233/1999 | nao_verificada | Artigo 3°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01453_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1999-12-22;3233", sourceId := 15026, snapshot := "txt/15026.txt", sha256 := "dbb4e45f4b09f607733fd33c4a8fb7092ffbad301aec059872770262f2fef06e", trechoExato := "Artigo 3° - Fica ainda o Prefeito Municipal autorizado a alienar, confor-", inicio := 1229, fim := 1302, linhaInicio := 23, linhaFim := 23, ponteiroJson := "" }]
theorem fmt_art_01453 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01453_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 3 false true = false) := by decide +kernel

-- MCR-01454 | LO 3233/1999 | nao_verificada | Artigo 4°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01454_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1999-12-22;3233", sourceId := 15026, snapshot := "txt/15026.txt", sha256 := "dbb4e45f4b09f607733fd33c4a8fb7092ffbad301aec059872770262f2fef06e", trechoExato := "Artigo 4° - Esta Lei entrará em vigor na data de sua publicação, revo-", inicio := 2474, fim := 2544, linhaInicio := 43, linhaFim := 43, ponteiroJson := "" }]
theorem fmt_art_01454 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01454_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 4 false true = false) := by decide +kernel

-- MCR-01455 | LO 3227/1999 | nao_verificada | Artigo 1°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01455_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1999-12-16;3227", sourceId := 15018, snapshot := "txt/15018.txt", sha256 := "2465cb67e246716dcd37e97cd9ac6121b127471d9f9928bfcfd45149813456a8", trechoExato := "Artigo 1° - Fica o Poder Executivo autorizado a contrair e garantir finan-", inicio := 424, fim := 498, linhaInicio := 12, linhaFim := 12, ponteiroJson := "" }]
theorem fmt_art_01455 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01455_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 1 false true = false) := by decide +kernel

-- MCR-01456 | LO 3227/1999 | nao_verificada | Artigo 2°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01456_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1999-12-16;3227", sourceId := 15018, snapshot := "txt/15018.txt", sha256 := "2465cb67e246716dcd37e97cd9ac6121b127471d9f9928bfcfd45149813456a8", trechoExato := "Artigo 2° - Para garantia do principal e encargos do financiamento, fica", inicio := 1019, fim := 1091, linhaInicio := 21, linhaFim := 21, ponteiroJson := "" }]
theorem fmt_art_01456 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01456_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-01457 | LO 3227/1999 | nao_verificada | Artigo 3°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01457_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1999-12-16;3227", sourceId := 15018, snapshot := "txt/15018.txt", sha256 := "2465cb67e246716dcd37e97cd9ac6121b127471d9f9928bfcfd45149813456a8", trechoExato := "Artigo 3° - Os recursos provenientes da operação de crédito serão con-", inicio := 1705, fim := 1775, linhaInicio := 30, linhaFim := 30, ponteiroJson := "" }]
theorem fmt_art_01457 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01457_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 3 false true = false) := by decide +kernel

-- MCR-01458 | LO 3227/1999 | nao_verificada | Artigo 4°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01458_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1999-12-16;3227", sourceId := 15018, snapshot := "txt/15018.txt", sha256 := "2465cb67e246716dcd37e97cd9ac6121b127471d9f9928bfcfd45149813456a8", trechoExato := "Artigo 4° - O orçamento do Município consignará, anualmente, os recur-", inicio := 1946, fim := 2016, linhaInicio := 37, linhaFim := 37, ponteiroJson := "" }]
theorem fmt_art_01458 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01458_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 4 false true = false) := by decide +kernel

-- MCR-01459 | LO 3227/1999 | nao_verificada | Artigo 5°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01459_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1999-12-16;3227", sourceId := 15018, snapshot := "txt/15018.txt", sha256 := "2465cb67e246716dcd37e97cd9ac6121b127471d9f9928bfcfd45149813456a8", trechoExato := "Artigo 5° - Esta Lei entrará em vigor na data de sua publicação, revoga-", inicio := 2239, fim := 2311, linhaInicio := 41, linhaFim := 41, ponteiroJson := "" }]
theorem fmt_art_01459 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01459_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 5 false true = false) := by decide +kernel

-- MCR-01460 | LO 3224/1999 | nao_verificada | Artigo 1º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01460_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1999-11-30;3224", sourceId := 15019, snapshot := "txt/15019.txt", sha256 := "a59a5f9f9db2bb51d6e7ed53d7fadf1cd4ac0b5970c198f7dee838b310d93fb0", trechoExato := "Artigo 1º - Fica o Poder Executivo Municipal autorizado a contratar", inicio := 585, fim := 652, linhaInicio := 16, linhaFim := 16, ponteiroJson := "" }]
theorem fmt_art_01460 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01460_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 1 false true = false) := by decide +kernel

-- MCR-01461 | LO 3224/1999 | nao_verificada | Artigo 3º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01461_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1999-11-30;3224", sourceId := 15019, snapshot := "txt/15019.txt", sha256 := "a59a5f9f9db2bb51d6e7ed53d7fadf1cd4ac0b5970c198f7dee838b310d93fb0", trechoExato := "Artigo 3º - Em garantia das operações de crédito, fica o Chefe do", inicio := 2331, fim := 2396, linhaInicio := 50, linhaFim := 50, ponteiroJson := "" }]
theorem fmt_art_01461 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01461_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 3 false true = false) := by decide +kernel

-- MCR-01462 | LO 3224/1999 | nao_verificada | Artigo 4º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01462_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1999-11-30;3224", sourceId := 15019, snapshot := "txt/15019.txt", sha256 := "a59a5f9f9db2bb51d6e7ed53d7fadf1cd4ac0b5970c198f7dee838b310d93fb0", trechoExato := "Artigo 4º - Para garantir o pagamento do principal atualizado moneta-", inicio := 2707, fim := 2776, linhaInicio := 56, linhaFim := 56, ponteiroJson := "" }]
theorem fmt_art_01462 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01462_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 4 false true = false) := by decide +kernel

-- MCR-01463 | LO 3224/1999 | nao_verificada | Artigo 5º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01463_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1999-11-30;3224", sourceId := 15019, snapshot := "txt/15019.txt", sha256 := "a59a5f9f9db2bb51d6e7ed53d7fadf1cd4ac0b5970c198f7dee838b310d93fb0", trechoExato := "Artigo 5º - Fica o Poder Executivo Municipal autorizado a proceder a", inicio := 3086, fim := 3154, linhaInicio := 63, linhaFim := 63, ponteiroJson := "" }]
theorem fmt_art_01463 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01463_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 5 false true = false) := by decide +kernel

-- MCR-01464 | LO 3224/1999 | nao_verificada | Artigo 6º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01464_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1999-11-30;3224", sourceId := 15019, snapshot := "txt/15019.txt", sha256 := "a59a5f9f9db2bb51d6e7ed53d7fadf1cd4ac0b5970c198f7dee838b310d93fb0", trechoExato := "Artigo 6º - Para o cumprimento dos objetivos do Programa Vilas Rurais,", inicio := 3330, fim := 3400, linhaInicio := 68, linhaFim := 68, ponteiroJson := "" }]
theorem fmt_art_01464 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01464_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 6 false true = false) := by decide +kernel

-- MCR-01465 | LO 3224/1999 | nao_verificada | Artigo 7º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01465_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1999-11-30;3224", sourceId := 15019, snapshot := "txt/15019.txt", sha256 := "a59a5f9f9db2bb51d6e7ed53d7fadf1cd4ac0b5970c198f7dee838b310d93fb0", trechoExato := "Artigo 7º - O prazo e o esquema definitivo de pagamento do principal", inicio := 3627, fim := 3695, linhaInicio := 73, linhaFim := 73, ponteiroJson := "" }]
theorem fmt_art_01465 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01465_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 7 false true = false) := by decide +kernel

-- MCR-01466 | LO 3224/1999 | nao_verificada | Artigo 8º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01466_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1999-11-30;3224", sourceId := 15019, snapshot := "txt/15019.txt", sha256 := "a59a5f9f9db2bb51d6e7ed53d7fadf1cd4ac0b5970c198f7dee838b310d93fb0", trechoExato := "Artigo 8º - Anualmente, a partir do exercício financeiro subseguente ao", inicio := 3897, fim := 3968, linhaInicio := 78, linhaFim := 78, ponteiroJson := "" }]
theorem fmt_art_01466 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01466_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 8 false true = false) := by decide +kernel

-- MCR-01467 | LO 3224/1999 | nao_verificada | Artigo 9º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01467_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1999-11-30;3224", sourceId := 15019, snapshot := "txt/15019.txt", sha256 := "a59a5f9f9db2bb51d6e7ed53d7fadf1cd4ac0b5970c198f7dee838b310d93fb0", trechoExato := "Artigo 9º - Esta Lei entrará em vigor na data de sua publicação, revo-", inicio := 4141, fim := 4211, linhaInicio := 83, linhaFim := 83, ponteiroJson := "" }]
theorem fmt_art_01467 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01467_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 9 false true = false) := by decide +kernel

-- MCR-01468 | LO 3197/1999 | nao_verificada | Remissão à norma revogada LO 3159/1998
def rem_norma_rev_01468_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "remissao_origem", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1999-04-30;3197", sourceId := 15000, snapshot := "txt/15000.txt", sha256 := "b322c6c21ef7ec211f5390eda515482cddb04742a1bc64a02347f6585031e482", trechoExato := "Lei n° 3159, de 16 de junho de 1998", inicio := 916, fim := 951, linhaInicio := 14, linhaFim := 14, ponteiroJson := "" }, { papel := "revogacao_alvo", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2011-08-20;4352", sourceId := 1411, snapshot := "txt/1411.txt", sha256 := "75e140c806989c0dea514805b9e098a0d66ac759c911a42ceb39306f853b714b", trechoExato := "revogando\nas disposições em contrário, em especial a Lei n° 3.159/98", inicio := 2532, fim := 2600, linhaInicio := 44, linhaFim := 45, ponteiroJson := "" }]
def rem_norma_rev_01468_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_01468 : BrLaw.Evidencia.RegraSobreDadosExtraidos rem_norma_rev_01468_evidencias (BrLaw.avaliar rem_norma_rev_01468_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada) := by decide +kernel

-- MCR-01469 | LO 3197/1999 | nao_verificada | Remissão à norma revogada LO 3183/1998
def rem_norma_rev_01469_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "remissao_origem", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1999-04-30;3197", sourceId := 15000, snapshot := "txt/15000.txt", sha256 := "b322c6c21ef7ec211f5390eda515482cddb04742a1bc64a02347f6585031e482", trechoExato := "Lei n° 3183, de 18 de dezembro de 1998", inicio := 980, fim := 1018, linhaInicio := 14, linhaFim := 14, ponteiroJson := "" }, { papel := "revogacao_alvo", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2002-12-13;3461", sourceId := 15393, snapshot := "txt/15393.txt", sha256 := "781ca314cd4a5dcd3cda84f75397643b0ab4aca292be574f1e9e6dd2778d7ad8", trechoExato := "revogadas as disposições em contrário, em especial a Lei n° 3.183, de 18 de\ndezembro de 1998", inicio := 2916, fim := 3008, linhaInicio := 49, linhaFim := 50, ponteiroJson := "" }]
def rem_norma_rev_01469_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_01469 : BrLaw.Evidencia.RegraSobreDadosExtraidos rem_norma_rev_01469_evidencias (BrLaw.avaliar rem_norma_rev_01469_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada) := by decide +kernel

-- MCR-01470 | LO 3183/1998 | nao_verificada | Artigo 1º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01470_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-12-18;3183", sourceId := 14605, snapshot := "txt/14605.txt", sha256 := "8f114c4caf2cca77f1221794067d614556386398f099bdc81509497eba616c10", trechoExato := "Artigo 1º - O Anexo Il, da Lei nº 3.159, de 16 de junho de 1998, passa a", inicio := 339, fim := 411, linhaInicio := 9, linhaFim := 9, ponteiroJson := "" }]
theorem fmt_art_01470 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01470_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 1 false true = false) := by decide +kernel

-- MCR-01471 | LO 3183/1998 | nao_verificada | Artigo 2º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01471_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-12-18;3183", sourceId := 14605, snapshot := "txt/14605.txt", sha256 := "8f114c4caf2cca77f1221794067d614556386398f099bdc81509497eba616c10", trechoExato := "Artigo 2º - Permanecem inalterados os demais dispositivos do citado di-", inicio := 466, fim := 537, linhaInicio := 11, linhaFim := 11, ponteiroJson := "" }]
theorem fmt_art_01471 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01471_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-01472 | LO 3182/1998 | nao_verificada | Artigo 1º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01472_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-12-10;3182", sourceId := 14606, snapshot := "txt/14606.txt", sha256 := "82c4bc0b0458877b359b4ddbb38f0cb2e83729350eb7b20cfb5c80881b3014f8", trechoExato := "Artigo 1º - Fica o Chefe do Executivo Municipal autorizado a deixar de", inicio := 402, fim := 472, linhaInicio := 13, linhaFim := 13, ponteiroJson := "" }]
theorem fmt_art_01472 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01472_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 1 false true = false) := by decide +kernel

-- MCR-01473 | LO 3182/1998 | nao_verificada | Artigo 2º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01473_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-12-10;3182", sourceId := 14606, snapshot := "txt/14606.txt", sha256 := "82c4bc0b0458877b359b4ddbb38f0cb2e83729350eb7b20cfb5c80881b3014f8", trechoExato := "Artigo 2º - Esta Lei entrará em vigor na data de sua publicação, revo-", inicio := 1019, fim := 1089, linhaInicio := 28, linhaFim := 28, ponteiroJson := "" }]
theorem fmt_art_01473 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01473_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-01474 | LO 3181/1998 | nao_verificada | Artigo 1º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01474_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-12-07;3181", sourceId := 14620, snapshot := "txt/14620.txt", sha256 := "bfc111397eaeeeac494bd7e9f88616a1d7d3c0e89fae449475368762b217e02f", trechoExato := "Artigo 1º - As empresas responsáveis pelo transporte coletivo urbano do", inicio := 399, fim := 470, linhaInicio := 12, linhaFim := 12, ponteiroJson := "" }]
theorem fmt_art_01474 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01474_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 1 false true = false) := by decide +kernel

-- MCR-01475 | LO 3181/1998 | nao_verificada | Artigo 2º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01475_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-12-07;3181", sourceId := 14620, snapshot := "txt/14620.txt", sha256 := "bfc111397eaeeeac494bd7e9f88616a1d7d3c0e89fae449475368762b217e02f", trechoExato := "Artigo 2º - A Prefeitura Municipal, em conjunto com as empresas de", inicio := 963, fim := 1029, linhaInicio := 25, linhaFim := 25, ponteiroJson := "" }]
theorem fmt_art_01475 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01475_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-01476 | LO 3181/1998 | nao_verificada | Artigo 3º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01476_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-12-07;3181", sourceId := 14620, snapshot := "txt/14620.txt", sha256 := "bfc111397eaeeeac494bd7e9f88616a1d7d3c0e89fae449475368762b217e02f", trechoExato := "Artigo 3º - O Executivo Municipal regulamentará a presente Lei no pra-", inicio := 1202, fim := 1272, linhaInicio := 31, linhaFim := 31, ponteiroJson := "" }]
theorem fmt_art_01476 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01476_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 3 false true = false) := by decide +kernel

-- MCR-01477 | LO 3181/1998 | nao_verificada | Artigo 4º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01477_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-12-07;3181", sourceId := 14620, snapshot := "txt/14620.txt", sha256 := "bfc111397eaeeeac494bd7e9f88616a1d7d3c0e89fae449475368762b217e02f", trechoExato := "Artigo 4º - Esta Lei entra em vigor na data de sua publicação, re-", inicio := 1326, fim := 1392, linhaInicio := 34, linhaFim := 34, ponteiroJson := "" }]
theorem fmt_art_01477 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01477_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 4 false true = false) := by decide +kernel

-- MCR-01478 | LO 3175/1998 | nao_verificada | Artigo 1º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01478_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-11-24;3175", sourceId := 14580, snapshot := "txt/14580.txt", sha256 := "937786ec9cce7f07d9ddf42d830557acecf3dd08f51a5d186a1ac6922c3a48e7", trechoExato := "Artigo 1º -O Artigo 7º, da Lei nº 2.897, de 20 de junho de 1994, passa a", inicio := 497, fim := 569, linhaInicio := 14, linhaFim := 14, ponteiroJson := "" }]
theorem fmt_art_01478 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01478_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 1 false true = false) := by decide +kernel

-- MCR-01479 | LO 3175/1998 | nao_verificada | Artigo 2º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01479_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-11-24;3175", sourceId := 14580, snapshot := "txt/14580.txt", sha256 := "937786ec9cce7f07d9ddf42d830557acecf3dd08f51a5d186a1ac6922c3a48e7", trechoExato := "Artigo 2º - Acrescenta Artigo nas Disposições Finais, da Lei nº 2.897/94,", inicio := 1027, fim := 1100, linhaInicio := 22, linhaFim := 22, ponteiroJson := "" }]
theorem fmt_art_01479 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01479_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-01480 | LO 3175/1998 | nao_verificada | Artigo 3º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01480_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-11-24;3175", sourceId := 14580, snapshot := "txt/14580.txt", sha256 := "937786ec9cce7f07d9ddf42d830557acecf3dd08f51a5d186a1ac6922c3a48e7", trechoExato := "Artigo 3º - O Artigo 33, da Lei em questão, passa a vigorar como Artigo 34.", inicio := 1286, fim := 1361, linhaInicio := 27, linhaFim := 27, ponteiroJson := "" }]
theorem fmt_art_01480 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01480_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 3 false true = false) := by decide +kernel

-- MCR-01481 | LO 3175/1998 | nao_verificada | Artigo 4º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01481_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-11-24;3175", sourceId := 14580, snapshot := "txt/14580.txt", sha256 := "937786ec9cce7f07d9ddf42d830557acecf3dd08f51a5d186a1ac6922c3a48e7", trechoExato := "Artigo 4º - Esta Lei entra em vigor na data de sua publicação, revoga-", inicio := 1362, fim := 1432, linhaInicio := 28, linhaFim := 28, ponteiroJson := "" }]
theorem fmt_art_01481 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01481_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 4 false true = false) := by decide +kernel

-- MCR-01482 | LO 3174/1998 | nao_verificada | Artigo 2º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01482_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-11-24;3174", sourceId := 14579, snapshot := "txt/14579.txt", sha256 := "d3539a56fdac50939060a0d9f3e93ccbed966e18c8b45968a14307c16b987706", trechoExato := "Artigo 2º - Esta Lei entra em vigor na data de sua publicação, revoga-", inicio := 840, fim := 910, linhaInicio := 18, linhaFim := 18, ponteiroJson := "" }]
theorem fmt_art_01482 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01482_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-01483 | LO 3163/1998 | nao_verificada | Artigo 1°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01483_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-07-02;3163", sourceId := 14617, snapshot := "txt/14617.txt", sha256 := "45c49f7a7b6a3d95f0affbcf2866c6b257ec4bf666f2bdcc23620feb6de28787", trechoExato := "Artigo 1° - O valor do subsídio do Prefeito Municipal, de Marechal Cândi-", inicio := 498, fim := 571, linhaInicio := 13, linhaFim := 13, ponteiroJson := "" }]
theorem fmt_art_01483 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01483_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 1 false true = false) := by decide +kernel

-- MCR-01484 | LO 3163/1998 | nao_verificada | Artigo 2°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01484_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-07-02;3163", sourceId := 14617, snapshot := "txt/14617.txt", sha256 := "45c49f7a7b6a3d95f0affbcf2866c6b257ec4bf666f2bdcc23620feb6de28787", trechoExato := "Artigo 2° - O valor do subsídio do Vice-Prefeito Municipal fica fixado em", inicio := 698, fim := 771, linhaInicio := 16, linhaFim := 16, ponteiroJson := "" }]
theorem fmt_art_01484 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01484_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-01485 | LO 3163/1998 | nao_verificada | Artigo 3°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01485_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-07-02;3163", sourceId := 14617, snapshot := "txt/14617.txt", sha256 := "45c49f7a7b6a3d95f0affbcf2866c6b257ec4bf666f2bdcc23620feb6de28787", trechoExato := "Artigo 3° - O valor do subsídio dos Secretários Municipais fica fixado em R$", inicio := 863, fim := 939, linhaInicio := 18, linhaFim := 18, ponteiroJson := "" }]
theorem fmt_art_01485 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01485_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 3 false true = false) := by decide +kernel

-- MCR-01486 | LO 3163/1998 | nao_verificada | Artigo 4°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01486_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-07-02;3163", sourceId := 14617, snapshot := "txt/14617.txt", sha256 := "45c49f7a7b6a3d95f0affbcf2866c6b257ec4bf666f2bdcc23620feb6de28787", trechoExato := "Artigo 4° - O valor dos subsídios a que se referem os artigos anteriores", inicio := 1026, fim := 1098, linhaInicio := 20, linhaFim := 20, ponteiroJson := "" }]
theorem fmt_art_01486 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01486_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 4 false true = false) := by decide +kernel

-- MCR-01487 | LO 3163/1998 | nao_verificada | Artigo 5°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01487_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-07-02;3163", sourceId := 14617, snapshot := "txt/14617.txt", sha256 := "45c49f7a7b6a3d95f0affbcf2866c6b257ec4bf666f2bdcc23620feb6de28787", trechoExato := "Artigo 5° - Os subsídios fixados por esta Lei serão revistos anualmente, por", inicio := 1281, fim := 1357, linhaInicio := 23, linhaFim := 23, ponteiroJson := "" }]
theorem fmt_art_01487 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01487_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 5 false true = false) := by decide +kernel

-- MCR-01488 | LO 3163/1998 | nao_verificada | Artigo 6°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01488_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-07-02;3163", sourceId := 14617, snapshot := "txt/14617.txt", sha256 := "45c49f7a7b6a3d95f0affbcf2866c6b257ec4bf666f2bdcc23620feb6de28787", trechoExato := "Artigo 6° - O Poder Executivo adotará as medidas necessárias à desvincu-", inicio := 1533, fim := 1605, linhaInicio := 27, linhaFim := 27, ponteiroJson := "" }]
theorem fmt_art_01488 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01488_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 6 false true = false) := by decide +kernel

-- MCR-01489 | LO 3163/1998 | nao_verificada | Artigo 7°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01489_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-07-02;3163", sourceId := 14617, snapshot := "txt/14617.txt", sha256 := "45c49f7a7b6a3d95f0affbcf2866c6b257ec4bf666f2bdcc23620feb6de28787", trechoExato := "Artigo 7° - Esta Lei entrará em vigor na dața de sua publicação, revogado", inicio := 1697, fim := 1770, linhaInicio := 30, linhaFim := 30, ponteiroJson := "" }]
theorem fmt_art_01489 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01489_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 7 false true = false) := by decide +kernel

-- MCR-01490 | LO 3162/1998 | nao_verificada | Artigo 1º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01490_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-07-02;3162", sourceId := 14616, snapshot := "txt/14616.txt", sha256 := "a188f0d96101a8ac71a11c942b8af4d9a66acccf42c5aaf588f5467172d6d7d7", trechoExato := "Artigo 1º :- O valor do subsídio do Presidente da Câmara Municipal de", inicio := 442, fim := 511, linhaInicio := 12, linhaFim := 12, ponteiroJson := "" }]
theorem fmt_art_01490 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01490_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 1 false true = false) := by decide +kernel

-- MCR-01491 | LO 3162/1998 | nao_verificada | Artigo 2º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01491_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-07-02;3162", sourceId := 14616, snapshot := "txt/14616.txt", sha256 := "a188f0d96101a8ac71a11c942b8af4d9a66acccf42c5aaf588f5467172d6d7d7", trechoExato := "Artigo 2º - O valor do subsídio dos Vereadores fica fixado em R$", inicio := 649, fim := 713, linhaInicio := 15, linhaFim := 15, ponteiroJson := "" }]
theorem fmt_art_01491 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01491_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-01492 | LO 3162/1998 | nao_verificada | Artigo 3º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01492_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-07-02;3162", sourceId := 14616, snapshot := "txt/14616.txt", sha256 := "a188f0d96101a8ac71a11c942b8af4d9a66acccf42c5aaf588f5467172d6d7d7", trechoExato := "Artigo 3º - O valor dos subsídios a que se referem os artigos anteriores", inicio := 804, fim := 876, linhaInicio := 17, linhaFim := 17, ponteiroJson := "" }]
theorem fmt_art_01492 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01492_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 3 false true = false) := by decide +kernel

-- MCR-01493 | LO 3162/1998 | nao_verificada | Artigo 4º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01493_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-07-02;3162", sourceId := 14616, snapshot := "txt/14616.txt", sha256 := "a188f0d96101a8ac71a11c942b8af4d9a66acccf42c5aaf588f5467172d6d7d7", trechoExato := "Artigo 4º - Os subsídios fixados por esta Lei serão revistos anualmente,", inicio := 1059, fim := 1131, linhaInicio := 20, linhaFim := 20, ponteiroJson := "" }]
theorem fmt_art_01493 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01493_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 4 false true = false) := by decide +kernel

-- MCR-01494 | LO 3162/1998 | nao_verificada | Artigo 5º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01494_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-07-02;3162", sourceId := 14616, snapshot := "txt/14616.txt", sha256 := "a188f0d96101a8ac71a11c942b8af4d9a66acccf42c5aaf588f5467172d6d7d7", trechoExato := "Artigo 5º - Esta Lei entrará em vigor na data de sua publicação, revo-", inicio := 1313, fim := 1383, linhaInicio := 24, linhaFim := 24, ponteiroJson := "" }]
theorem fmt_art_01494 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01494_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 5 false true = false) := by decide +kernel

-- MCR-01495 | LO 3159/1998 | nao_verificada | Artigo 1°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01495_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-06-16;3159", sourceId := 14572, snapshot := "txt/14572.txt", sha256 := "1aa2e8a7314085a2c870a1a78e39741320b33974b9d3c4a0506a00639d2ed850", trechoExato := "Artigo 1° - Fica Instituída a Tabela de Vencimentos para o Grupo", inicio := 459, fim := 523, linhaInicio := 11, linhaFim := 11, ponteiroJson := "" }]
theorem fmt_art_01495 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01495_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 1 false true = false) := by decide +kernel

-- MCR-01496 | LO 3159/1998 | nao_verificada | Artigo 2°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01496_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-06-16;3159", sourceId := 14572, snapshot := "txt/14572.txt", sha256 := "1aa2e8a7314085a2c870a1a78e39741320b33974b9d3c4a0506a00639d2ed850", trechoExato := "Artigo 2° - A Progressão Horizontal ocorrerá a cada 02 (dois) anos,", inicio := 1258, fim := 1325, linhaInicio := 22, linhaFim := 22, ponteiroJson := "" }]
theorem fmt_art_01496 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01496_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-01497 | LO 3159/1998 | nao_verificada | Artigo 3°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01497_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-06-16;3159", sourceId := 14572, snapshot := "txt/14572.txt", sha256 := "1aa2e8a7314085a2c870a1a78e39741320b33974b9d3c4a0506a00639d2ed850", trechoExato := "Artigo 3° - A Progressão Vertical obedecerá o critério do", inicio := 1427, fim := 1484, linhaInicio := 25, linhaFim := 25, ponteiroJson := "" }]
theorem fmt_art_01497 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01497_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 3 false true = false) := by decide +kernel

-- MCR-01498 | LO 3159/1998 | nao_verificada | Artigo 4°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01498_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-06-16;3159", sourceId := 14572, snapshot := "txt/14572.txt", sha256 := "1aa2e8a7314085a2c870a1a78e39741320b33974b9d3c4a0506a00639d2ed850", trechoExato := "Artigo 4° - Fica o Chefe do Poder Executivo Municipal, autorizado a", inicio := 1715, fim := 1782, linhaInicio := 29, linhaFim := 29, ponteiroJson := "" }]
theorem fmt_art_01498 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01498_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 4 false true = false) := by decide +kernel

-- MCR-01499 | LO 3159/1998 | nao_verificada | Artigo 5°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01499_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-06-16;3159", sourceId := 14572, snapshot := "txt/14572.txt", sha256 := "1aa2e8a7314085a2c870a1a78e39741320b33974b9d3c4a0506a00639d2ed850", trechoExato := "Artigo 5° - Fica Alterado o Quadro dos Cargos Comissionados da", inicio := 2100, fim := 2162, linhaInicio := 35, linhaFim := 35, ponteiroJson := "" }]
theorem fmt_art_01499 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01499_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 5 false true = false) := by decide +kernel

-- MCR-01500 | LO 3159/1998 | nao_verificada | Artigo 6°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01500_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-06-16;3159", sourceId := 14572, snapshot := "txt/14572.txt", sha256 := "1aa2e8a7314085a2c870a1a78e39741320b33974b9d3c4a0506a00639d2ed850", trechoExato := "Artigo 6° - Ficam extintos todos os Cargos Efetivos e Comissionados,", inicio := 2453, fim := 2521, linhaInicio := 43, linhaFim := 43, ponteiroJson := "" }]
theorem fmt_art_01500 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01500_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 6 false true = false) := by decide +kernel

-- MCR-01501 | LO 3159/1998 | nao_verificada | Artigo 7°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01501_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-06-16;3159", sourceId := 14572, snapshot := "txt/14572.txt", sha256 := "1aa2e8a7314085a2c870a1a78e39741320b33974b9d3c4a0506a00639d2ed850", trechoExato := "Artigo 7° - Será concedido adicional por grau de instrução ao servidor", inicio := 2903, fim := 2973, linhaInicio := 49, linhaFim := 49, ponteiroJson := "" }]
theorem fmt_art_01501 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01501_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 7 false true = false) := by decide +kernel

-- MCR-01502 | LO 3159/1998 | nao_verificada | Artigo 8°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01502_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-06-16;3159", sourceId := 14572, snapshot := "txt/14572.txt", sha256 := "1aa2e8a7314085a2c870a1a78e39741320b33974b9d3c4a0506a00639d2ed850", trechoExato := "Artigo 8° - Para os cargos de Motorista, Auxiliar de Bombeiro,", inicio := 3387, fim := 3449, linhaInicio := 56, linhaFim := 56, ponteiroJson := "" }]
theorem fmt_art_01502 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01502_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 8 false true = false) := by decide +kernel

-- MCR-01503 | LO 3159/1998 | nao_verificada | Artigo 9°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01503_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-06-16;3159", sourceId := 14572, snapshot := "txt/14572.txt", sha256 := "1aa2e8a7314085a2c870a1a78e39741320b33974b9d3c4a0506a00639d2ed850", trechoExato := "Artigo 9° - A presente Lei se estenderá ao Quadro de Servidores", inicio := 3650, fim := 3713, linhaInicio := 60, linhaFim := 60, ponteiroJson := "" }]
theorem fmt_art_01503 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01503_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 9 false true = false) := by decide +kernel

-- MCR-01504 | LO 3159/1998 | nao_verificada | Artigo 10: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01504_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-06-16;3159", sourceId := 14572, snapshot := "txt/14572.txt", sha256 := "1aa2e8a7314085a2c870a1a78e39741320b33974b9d3c4a0506a00639d2ed850", trechoExato := "Artigo 10 - Ficam mantidos os Artigos 77 a 86, da Lei n° 2.628, de 19 de", inicio := 3775, fim := 3847, linhaInicio := 62, linhaFim := 62, ponteiroJson := "" }]
theorem fmt_art_01504 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01504_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 10 false false = false) := by decide +kernel

-- MCR-01505 | LO 3157/1998 | nao_verificada | Artigo 1º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01505_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-06-15;3157", sourceId := 15389, snapshot := "txt/15389.txt", sha256 := "040a69119a26c2149de5f04111f560b974c57f1768ab3fbbff1fc897515fed4c", trechoExato := "Artigo 1º - Fica o Chefe do Poder Executivo Municipal autorizado a", inicio := 395, fim := 461, linhaInicio := 12, linhaFim := 12, ponteiroJson := "" }]
theorem fmt_art_01505 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01505_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 1 false true = false) := by decide +kernel

-- MCR-01506 | LO 3157/1998 | nao_verificada | Artigo 2º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01506_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-06-15;3157", sourceId := 15389, snapshot := "txt/15389.txt", sha256 := "040a69119a26c2149de5f04111f560b974c57f1768ab3fbbff1fc897515fed4c", trechoExato := "Artigo 2º - Para atender as despesas decorrentes desta lei, fica o Prefei-", inicio := 641, fim := 715, linhaInicio := 18, linhaFim := 18, ponteiroJson := "" }]
theorem fmt_art_01506 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01506_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-01507 | LO 3157/1998 | nao_verificada | Artigo 3º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01507_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-06-15;3157", sourceId := 15389, snapshot := "txt/15389.txt", sha256 := "040a69119a26c2149de5f04111f560b974c57f1768ab3fbbff1fc897515fed4c", trechoExato := "Artigo 3º - Servirá de recurso para a cobertura do Crédito Adicional", inicio := 1274, fim := 1342, linhaInicio := 34, linhaFim := 34, ponteiroJson := "" }]
theorem fmt_art_01507 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01507_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 3 false true = false) := by decide +kernel

-- MCR-01508 | LO 3157/1998 | nao_verificada | Artigo 4º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01508_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-06-15;3157", sourceId := 15389, snapshot := "txt/15389.txt", sha256 := "040a69119a26c2149de5f04111f560b974c57f1768ab3fbbff1fc897515fed4c", trechoExato := "Artigo 4º - Esta Lei entrará em vigor na data de sua publicação, revogadas as", inicio := 1984, fim := 2061, linhaInicio := 53, linhaFim := 53, ponteiroJson := "" }]
theorem fmt_art_01508 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01508_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 4 false true = false) := by decide +kernel

-- MCR-01509 | LO 3155/1998 | nao_verificada | Artigo 1º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01509_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-06-09;3155", sourceId := 14566, snapshot := "txt/14566.txt", sha256 := "ac640691be9171316f588f1db8e8e38f9094b8bb8de1e591b0c7a1647c72f4dd", trechoExato := "Artigo  1º - São Diretrizes Orçamentárias Gerais' orçamen-  as ins-", inicio := 378, fim := 445, linhaInicio := 11, linhaFim := 11, ponteiroJson := "" }]
theorem fmt_art_01509 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01509_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 1 false true = false) := by decide +kernel

-- MCR-01510 | LO 3155/1998 | nao_verificada | Artigo 2°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01510_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-06-09;3155", sourceId := 14566, snapshot := "txt/14566.txt", sha256 := "ac640691be9171316f588f1db8e8e38f9094b8bb8de1e591b0c7a1647c72f4dd", trechoExato := "Artigo  2°  - Constituem os gastos municipais,  aqueles", inicio := 702, fim := 757, linhaInicio := 18, linhaFim := 18, ponteiroJson := "" }]
theorem fmt_art_01510 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01510_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-01511 | LO 3155/1998 | nao_verificada | Artigo 3º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01511_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-06-09;3155", sourceId := 14566, snapshot := "txt/14566.txt", sha256 := "ac640691be9171316f588f1db8e8e38f9094b8bb8de1e591b0c7a1647c72f4dd", trechoExato := "Artigo  3º - Os gastos municipais serão estimados por ser-", inicio := 1327, fim := 1385, linhaInicio := 30, linhaFim := 30, ponteiroJson := "" }]
theorem fmt_art_01511 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01511_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 3 false true = false) := by decide +kernel

-- MCR-01512 | LO 3155/1998 | nao_verificada | Artigo 4°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01512_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-06-09;3155", sourceId := 14566, snapshot := "txt/14566.txt", sha256 := "ac640691be9171316f588f1db8e8e38f9094b8bb8de1e591b0c7a1647c72f4dd", trechoExato := "Artigo  4° -  Orçamento do Município de Marechal", inicio := 1946, fim := 1994, linhaInicio := 46, linhaFim := 46, ponteiroJson := "" }]
theorem fmt_art_01512 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01512_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 4 false true = false) := by decide +kernel

-- MCR-01513 | LO 3155/1998 | nao_verificada | Artigo 6º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01513_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-06-09;3155", sourceId := 14566, snapshot := "txt/14566.txt", sha256 := "ac640691be9171316f588f1db8e8e38f9094b8bb8de1e591b0c7a1647c72f4dd", trechoExato := "Artigo 6º - Na estimativa das receitas considerar-se-á:", inicio := 2680, fim := 2735, linhaInicio := 64, linhaFim := 64, ponteiroJson := "" }]
theorem fmt_art_01513 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01513_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 6 false true = false) := by decide +kernel

-- MCR-01514 | LO 3155/1998 | nao_verificada | Artigo 7º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01514_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-06-09;3155", sourceId := 14566, snapshot := "txt/14566.txt", sha256 := "ac640691be9171316f588f1db8e8e38f9094b8bb8de1e591b0c7a1647c72f4dd", trechoExato := "Artigo  7º - A Administração do Município de Marechal", inicio := 3170, fim := 3223, linhaInicio := 75, linhaFim := 75, ponteiroJson := "" }]
theorem fmt_art_01514 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01514_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 7 false true = false) := by decide +kernel

-- MCR-01515 | LO 3155/1998 | nao_verificada | Artigo 8 °: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01515_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-06-09;3155", sourceId := 14566, snapshot := "txt/14566.txt", sha256 := "ac640691be9171316f588f1db8e8e38f9094b8bb8de1e591b0c7a1647c72f4dd", trechoExato := "Artigo  8 °  - O Município de Marechal Cândido Rondon,", inicio := 3520, fim := 3574, linhaInicio := 85, linhaFim := 85, ponteiroJson := "" }]
theorem fmt_art_01515 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01515_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 8 false true = false) := by decide +kernel

-- MCR-01516 | LO 3155/1998 | nao_verificada | Artigo 10: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01516_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-06-09;3155", sourceId := 14566, snapshot := "txt/14566.txt", sha256 := "ac640691be9171316f588f1db8e8e38f9094b8bb8de1e591b0c7a1647c72f4dd", trechoExato := "Artigo  10  - As açoes que integrarão a proposta orçamen-", inicio := 5107, fim := 5164, linhaInicio := 124, linhaFim := 124, ponteiroJson := "" }]
theorem fmt_art_01516 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01516_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 10 false false = false) := by decide +kernel

-- MCR-01517 | LO 3155/1998 | nao_verificada | Artigo 11: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01517_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-06-09;3155", sourceId := 14566, snapshot := "txt/14566.txt", sha256 := "ac640691be9171316f588f1db8e8e38f9094b8bb8de1e591b0c7a1647c72f4dd", trechoExato := "Artigo  11  - Os procedimentos que farão parte integrante", inicio := 6423, fim := 6480, linhaInicio := 157, linhaFim := 157, ponteiroJson := "" }]
theorem fmt_art_01517 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01517_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 11 false false = false) := by decide +kernel

-- MCR-01518 | LO 3155/1998 | nao_verificada | Artigo 12: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01518_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-06-09;3155", sourceId := 14566, snapshot := "txt/14566.txt", sha256 := "ac640691be9171316f588f1db8e8e38f9094b8bb8de1e591b0c7a1647c72f4dd", trechoExato := "Artigo  12 - No setor de segurança pública o elenco de", inicio := 8093, fim := 8147, linhaInicio := 194, linhaFim := 194, ponteiroJson := "" }]
theorem fmt_art_01518 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01518_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 12 false false = false) := by decide +kernel

-- MCR-01519 | LO 3155/1998 | nao_verificada | Artigo 13: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01519_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-06-09;3155", sourceId := 14566, snapshot := "txt/14566.txt", sha256 := "ac640691be9171316f588f1db8e8e38f9094b8bb8de1e591b0c7a1647c72f4dd", trechoExato := "Artigo 13 - No setor de infra-estrutura urbana,  as metas", inicio := 8725, fim := 8782, linhaInicio := 209, linhaFim := 209, ponteiroJson := "" }]
theorem fmt_art_01519 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01519_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 13 false false = false) := by decide +kernel

-- MCR-01520 | LO 3155/1998 | nao_verificada | Artigo 14: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_01520_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1998-06-09;3155", sourceId := 14566, snapshot := "txt/14566.txt", sha256 := "ac640691be9171316f588f1db8e8e38f9094b8bb8de1e591b0c7a1647c72f4dd", trechoExato := "Artigo  14  - As ações que farão parte do Orçamento para", inicio := 10589, fim := 10645, linhaInicio := 250, linhaFim := 250, ponteiroJson := "" }]
theorem fmt_art_01520 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_01520_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 14 false false = false) := by decide +kernel

end BrLaw.Achados.Mcr019
