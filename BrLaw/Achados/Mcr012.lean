import BrLaw.Model
import BrLaw.Texto
import BrLaw.Historico
import BrLaw.Regras
import BrLaw.Evidencia
import BrLaw.Quorum

/-!
# BrLaw.Achados.Mcr012

Arquivo gerado automaticamente por `scripts/gen_lean.py`.
Cada achado gera uma proposição para checagem pelo kernel (`decide +kernel`),
distinguindo decodificação verificada no kernel (`DataExtraidaConfere`) de
regras sobre dados extraídos sem prova da extração (`RegraSobreDadosExtraidos`).
-/
namespace BrLaw.Achados.Mcr012

-- MCR-00881 | LO 3489/2003 | nao_verificada | Artigo 2°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00881_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-06-24;3489", sourceId := 15450, snapshot := "txt/15450.txt", sha256 := "b009ad02b50d95a49e2b6a9a10cf7cd5a8b8550f8413a694f97c345a3c50db13", trechoExato := "Artigo 2° - Servirá de recurso para cobertura do Crédito Adicional Espe-", inicio := 1037, fim := 1109, linhaInicio := 25, linhaFim := 25, ponteiroJson := "" }]
theorem fmt_art_00881 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00881_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-00882 | LO 3489/2003 | nao_verificada | Artigo 3°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00882_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-06-24;3489", sourceId := 15450, snapshot := "txt/15450.txt", sha256 := "b009ad02b50d95a49e2b6a9a10cf7cd5a8b8550f8413a694f97c345a3c50db13", trechoExato := "Artigo 3° - Fica também o Chefe do Executivo Municipal autorizado a al-", inicio := 7205, fim := 7276, linhaInicio := 183, linhaFim := 183, ponteiroJson := "" }]
theorem fmt_art_00882 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00882_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 3 false true = false) := by decide +kernel

-- MCR-00883 | LO 3489/2003 | nao_verificada | Artigo 4°: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00883_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-06-24;3489", sourceId := 15450, snapshot := "txt/15450.txt", sha256 := "b009ad02b50d95a49e2b6a9a10cf7cd5a8b8550f8413a694f97c345a3c50db13", trechoExato := "Artigo 4° - Esta Lei entrará em vigor na data de sua publicação, revo-", inicio := 7553, fim := 7623, linhaInicio := 188, linhaFim := 188, ponteiroJson := "" }]
theorem fmt_art_00883 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00883_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 4 false true = false) := by decide +kernel

-- MCR-00884 | LO 3488/2003 | nao_verificada | Artigo 1º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00884_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-06-17;3488", sourceId := 15449, snapshot := "txt/15449.txt", sha256 := "ede56b4a3c2fb57205f5491e7a92c4fd458335757ffa60322f13ed6a6a91d5fe", trechoExato := "Artigo 1º - Fica o Chefe do Executivo Municipal autorizado a abrir, no", inicio := 433, fim := 503, linhaInicio := 19, linhaFim := 19, ponteiroJson := "" }]
theorem fmt_art_00884 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00884_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 1 false true = false) := by decide +kernel

-- MCR-00885 | LO 3488/2003 | nao_verificada | Artigo 2º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00885_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-06-17;3488", sourceId := 15449, snapshot := "txt/15449.txt", sha256 := "ede56b4a3c2fb57205f5491e7a92c4fd458335757ffa60322f13ed6a6a91d5fe", trechoExato := "Artigo 2º - Servirá de recurso para cobertura do Crédito Adicional Espe-", inicio := 1049, fim := 1121, linhaInicio := 32, linhaFim := 32, ponteiroJson := "" }]
theorem fmt_art_00885 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00885_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-00886 | LO 3488/2003 | nao_verificada | Artigo 3º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00886_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-06-17;3488", sourceId := 15449, snapshot := "txt/15449.txt", sha256 := "ede56b4a3c2fb57205f5491e7a92c4fd458335757ffa60322f13ed6a6a91d5fe", trechoExato := "Artigo 3º - Fica também o Chefe do Executivo Municipal autorizado a al-", inicio := 1521, fim := 1592, linhaInicio := 42, linhaFim := 42, ponteiroJson := "" }]
theorem fmt_art_00886 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00886_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 3 false true = false) := by decide +kernel

-- MCR-00887 | LO 3488/2003 | nao_verificada | Artigo 4º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00887_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-06-17;3488", sourceId := 15449, snapshot := "txt/15449.txt", sha256 := "ede56b4a3c2fb57205f5491e7a92c4fd458335757ffa60322f13ed6a6a91d5fe", trechoExato := "Artigo 4º - Esta Lei entrará em vigor na data de sua publicação, revo-", inicio := 2032, fim := 2102, linhaInicio := 56, linhaFim := 56, ponteiroJson := "" }]
theorem fmt_art_00887 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00887_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 4 false true = false) := by decide +kernel

-- MCR-00888 | LO 3487/2003 | nao_verificada | Artigo 1º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00888_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-05-28;3487", sourceId := 15448, snapshot := "txt/15448.txt", sha256 := "5e3509aa5bf9136874bcc13f292d7f6917f9cc4aea2e4fba2c16a525442a5b81", trechoExato := "Artigo 1º - Fica o Chefe do Poder Executivo Municipal autorizado a con-", inicio := 469, fim := 540, linhaInicio := 22, linhaFim := 22, ponteiroJson := "" }]
theorem fmt_art_00888 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00888_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 1 false true = false) := by decide +kernel

-- MCR-00889 | LO 3487/2003 | nao_verificada | Artigo 2º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00889_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-05-28;3487", sourceId := 15448, snapshot := "txt/15448.txt", sha256 := "5e3509aa5bf9136874bcc13f292d7f6917f9cc4aea2e4fba2c16a525442a5b81", trechoExato := "Artigo 2º - O Chefe do Poder Executivo Municipal fica igualmente quto-", inicio := 1618, fim := 1688, linhaInicio := 41, linhaFim := 41, ponteiroJson := "" }]
theorem fmt_art_00889 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00889_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-00890 | LO 3487/2003 | nao_verificada | Artigo 4º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00890_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-05-28;3487", sourceId := 15448, snapshot := "txt/15448.txt", sha256 := "5e3509aa5bf9136874bcc13f292d7f6917f9cc4aea2e4fba2c16a525442a5b81", trechoExato := "Artigo 4º - O Poder Executivo fiscalizará e acompanhará o empréstimo", inicio := 2190, fim := 2258, linhaInicio := 56, linhaFim := 56, ponteiroJson := "" }]
theorem fmt_art_00890 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00890_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 4 false true = false) := by decide +kernel

-- MCR-00891 | LO 3487/2003 | nao_verificada | Artigo 5º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00891_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-05-28;3487", sourceId := 15448, snapshot := "txt/15448.txt", sha256 := "5e3509aa5bf9136874bcc13f292d7f6917f9cc4aea2e4fba2c16a525442a5b81", trechoExato := "Artigo 5º - Esta Lei entrará em vigor na data de sua publicação, revoga-", inicio := 2427, fim := 2499, linhaInicio := 60, linhaFim := 60, ponteiroJson := "" }]
theorem fmt_art_00891 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00891_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 5 false true = false) := by decide +kernel

-- MCR-00892 | LO 3486/2003 | nao_verificada | Artigo 1º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00892_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-05-28;3486", sourceId := 15447, snapshot := "txt/15447.txt", sha256 := "c016873dcaa193a4c29dd795a19f35eab4484f06b2335677bb5af60156719e28", trechoExato := "Artigo 1º - Fica o Chefe do Poder Executivo Municipal autorizado a con- .", inicio := 419, fim := 492, linhaInicio := 16, linhaFim := 16, ponteiroJson := "" }]
theorem fmt_art_00892 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00892_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 1 false true = false) := by decide +kernel

-- MCR-00893 | LO 3486/2003 | nao_verificada | Artigo 2º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00893_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-05-28;3486", sourceId := 15447, snapshot := "txt/15447.txt", sha256 := "c016873dcaa193a4c29dd795a19f35eab4484f06b2335677bb5af60156719e28", trechoExato := "Artigo 2º - O Chefe do Poder Executivo Municipal fica igualmente auto-", inicio := 1568, fim := 1638, linhaInicio := 35, linhaFim := 35, ponteiroJson := "" }]
theorem fmt_art_00893 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00893_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-00894 | LO 3486/2003 | nao_verificada | Artigo 4º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00894_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-05-28;3486", sourceId := 15447, snapshot := "txt/15447.txt", sha256 := "c016873dcaa193a4c29dd795a19f35eab4484f06b2335677bb5af60156719e28", trechoExato := "Artigo 4º - O Poder Executivo fiscalizará e acompanhará o empréstimo", inicio := 2134, fim := 2202, linhaInicio := 51, linhaFim := 51, ponteiroJson := "" }]
theorem fmt_art_00894 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00894_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 4 false true = false) := by decide +kernel

-- MCR-00895 | LO 3486/2003 | nao_verificada | Artigo 5º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00895_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-05-28;3486", sourceId := 15447, snapshot := "txt/15447.txt", sha256 := "c016873dcaa193a4c29dd795a19f35eab4484f06b2335677bb5af60156719e28", trechoExato := "Artigo 5º - Esta Lei entrará em vigor na data de sua publicação, revoga-", inicio := 2372, fim := 2444, linhaInicio := 56, linhaFim := 56, ponteiroJson := "" }]
theorem fmt_art_00895 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00895_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 5 false true = false) := by decide +kernel

-- MCR-00896 | LO 3485/2003 | nao_verificada | Artigo 1º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00896_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-05-28;3485", sourceId := 15446, snapshot := "txt/15446.txt", sha256 := "2cbf23f6f8b9d4eb519c61f9980490c9479a60817a32602c324ba450881f54d5", trechoExato := "Artigo 1º - Fica o Chefe do Poder Executivo Municipal autorizado a con-", inicio := 421, fim := 492, linhaInicio := 15, linhaFim := 15, ponteiroJson := "" }]
theorem fmt_art_00896 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00896_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 1 false true = false) := by decide +kernel

-- MCR-00897 | LO 3485/2003 | nao_verificada | Artigo 2º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00897_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-05-28;3485", sourceId := 15446, snapshot := "txt/15446.txt", sha256 := "2cbf23f6f8b9d4eb519c61f9980490c9479a60817a32602c324ba450881f54d5", trechoExato := "Artigo 2º - O Chefe do Poder Executivo Municipal fica igualmente auto-", inicio := 1518, fim := 1588, linhaInicio := 33, linhaFim := 33, ponteiroJson := "" }]
theorem fmt_art_00897 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00897_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-00898 | LO 3485/2003 | nao_verificada | Artigo 3º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00898_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-05-28;3485", sourceId := 15446, snapshot := "txt/15446.txt", sha256 := "2cbf23f6f8b9d4eb519c61f9980490c9479a60817a32602c324ba450881f54d5", trechoExato := "Artigo 3º - As despesas decorrentes com a execução desta Lei, correrão |.", inicio := 1731, fim := 1804, linhaInicio := 37, linhaFim := 37, ponteiroJson := "" }]
theorem fmt_art_00898 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00898_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 3 false true = false) := by decide +kernel

-- MCR-00899 | LO 3485/2003 | nao_verificada | Artigo 5º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00899_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-05-28;3485", sourceId := 15446, snapshot := "txt/15446.txt", sha256 := "2cbf23f6f8b9d4eb519c61f9980490c9479a60817a32602c324ba450881f54d5", trechoExato := "Artigo 5º - Esta Lei entrará em vigor na data de sua publicação, revoga-", inicio := 2342, fim := 2414, linhaInicio := 54, linhaFim := 54, ponteiroJson := "" }]
theorem fmt_art_00899 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00899_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 5 false true = false) := by decide +kernel

-- MCR-00900 | LO 3484/2003 | nao_verificada | Artigo 1º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00900_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-05-28;3484", sourceId := 15445, snapshot := "txt/15445.txt", sha256 := "0697f3fdf7af663ea34db70ec89faeb68437d098350355c307c342c817a3f547", trechoExato := "Artigo 1º - Fica o Chefe do Poder Executivo Municipal autorizado a con-", inicio := 425, fim := 496, linhaInicio := 19, linhaFim := 19, ponteiroJson := "" }]
theorem fmt_art_00900 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00900_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 1 false true = false) := by decide +kernel

-- MCR-00901 | LO 3484/2003 | nao_verificada | Artigo 2º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00901_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-05-28;3484", sourceId := 15445, snapshot := "txt/15445.txt", sha256 := "0697f3fdf7af663ea34db70ec89faeb68437d098350355c307c342c817a3f547", trechoExato := "Artigo 2º - O Chefe do Poder Executivo Municipal fica igualmente auto-", inicio := 1541, fim := 1611, linhaInicio := 37, linhaFim := 37, ponteiroJson := "" }]
theorem fmt_art_00901 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00901_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-00902 | LO 3484/2003 | nao_verificada | Artigo 3º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00902_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-05-28;3484", sourceId := 15445, snapshot := "txt/15445.txt", sha256 := "0697f3fdf7af663ea34db70ec89faeb68437d098350355c307c342c817a3f547", trechoExato := "Artigo 3º - As despesas decorrentes com a execução desta Lei correrão", inicio := 1754, fim := 1823, linhaInicio := 41, linhaFim := 41, ponteiroJson := "" }]
theorem fmt_art_00902 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00902_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 3 false true = false) := by decide +kernel

-- MCR-00903 | LO 3484/2003 | nao_verificada | Artigo 5º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00903_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-05-28;3484", sourceId := 15445, snapshot := "txt/15445.txt", sha256 := "0697f3fdf7af663ea34db70ec89faeb68437d098350355c307c342c817a3f547", trechoExato := "Artigo 5º - Esta Lei entrará em vigor na data de sua publicação, revoga-", inicio := 2352, fim := 2424, linhaInicio := 60, linhaFim := 60, ponteiroJson := "" }]
theorem fmt_art_00903 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00903_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 5 false true = false) := by decide +kernel

-- MCR-00904 | LO 3483/2003 | nao_verificada | Artigo 1º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00904_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-05-28;3483", sourceId := 15444, snapshot := "txt/15444.txt", sha256 := "da2257d0effcda2ab2cc74d87d275dd8d6ebc6d6d517170e1c1571b3a605e02c", trechoExato := "Artigo 1º - Fica o Chefe do Poder Executivo Municipal! autorizado a", inicio := 495, fim := 562, linhaInicio := 21, linhaFim := 21, ponteiroJson := "" }]
theorem fmt_art_00904 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00904_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 1 false true = false) := by decide +kernel

-- MCR-00905 | LO 3483/2003 | nao_verificada | Artigo 2º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00905_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-05-28;3483", sourceId := 15444, snapshot := "txt/15444.txt", sha256 := "da2257d0effcda2ab2cc74d87d275dd8d6ebc6d6d517170e1c1571b3a605e02c", trechoExato := "Artigo 2º - Para atender as despesas decorrentes desta Lei, fica o Pretei- |", inicio := 813, fim := 889, linhaInicio := 27, linhaFim := 27, ponteiroJson := "" }]
theorem fmt_art_00905 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00905_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-00906 | LO 3483/2003 | nao_verificada | Artigo 3º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00906_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-05-28;3483", sourceId := 15444, snapshot := "txt/15444.txt", sha256 := "da2257d0effcda2ab2cc74d87d275dd8d6ebc6d6d517170e1c1571b3a605e02c", trechoExato := "Artigo 3º - Servirá de recurso para cobertura do Crédito Adicional Espe-", inicio := 1526, fim := 1598, linhaInicio := 41, linhaFim := 41, ponteiroJson := "" }]
theorem fmt_art_00906 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00906_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 3 false true = false) := by decide +kernel

-- MCR-00907 | LO 3483/2003 | nao_verificada | Artigo 4º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00907_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-05-28;3483", sourceId := 15444, snapshot := "txt/15444.txt", sha256 := "da2257d0effcda2ab2cc74d87d275dd8d6ebc6d6d517170e1c1571b3a605e02c", trechoExato := "Artigo 4º - Fica ainda o Chefe do Executivo Municipal autorizado a alte-", inicio := 2162, fim := 2234, linhaInicio := 56, linhaFim := 56, ponteiroJson := "" }]
theorem fmt_art_00907 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00907_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 4 false true = false) := by decide +kernel

-- MCR-00908 | LO 3483/2003 | nao_verificada | Artigo 5º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00908_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-05-28;3483", sourceId := 15444, snapshot := "txt/15444.txt", sha256 := "da2257d0effcda2ab2cc74d87d275dd8d6ebc6d6d517170e1c1571b3a605e02c", trechoExato := "Artigo 5º - Esta Lei entrará em vigor na data de sua publicação, revo-", inicio := 2509, fim := 2579, linhaInicio := 61, linhaFim := 61, ponteiroJson := "" }]
theorem fmt_art_00908 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00908_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 5 false true = false) := by decide +kernel

-- MCR-00909 | LO 3482/2003 | nao_verificada | Cláusula genérica de revogação vedada após LC 107/2001 (20030515)
def rev_gen_00909_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "clausula_revogacao_generica", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-05-15;3482", sourceId := 15477, snapshot := "txt/15477.txt", sha256 := "f2910f9112996b2463515c3a2f811064719a456333091878beea8b4d763b30dc", trechoExato := "revogadas as disposições em\ncontrário", inicio := 1862, fim := 1899, linhaInicio := 45, linhaFim := 46, ponteiroJson := "" }, { papel := "data_norma", tipoFonte := .catalogoSapl, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-05-15;3482", sourceId := 15477, snapshot := "catalog.json?source_id=15477", sha256 := "bc7a0ef57b0135ee69d30093d9e7e7d381a3365ea72b3fedcfa4da07652a5097", trechoExato := "\"data\":\"2003-05-15\"", inicio := 12, fim := 31, linhaInicio := 1, linhaFim := 1, ponteiroJson := "/data" }]
theorem rev_gen_00909 : BrLaw.Evidencia.RegraSobreDadosExtraidos rev_gen_00909_evidencias (BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030515 = true) := by decide +kernel

-- MCR-00910 | LO 3481/2003 | nao_verificada | Artigo 1º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00910_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-29;3481", sourceId := 15441, snapshot := "txt/15441.txt", sha256 := "25c8791b703d18d5763fbe0cd1b01d9f08fb7f54047c09e7655eb2629af0a372", trechoExato := "Artigo 1º - Fica aberto go Orçamento Geral do Município, um Crédito", inicio := 352, fim := 419, linhaInicio := 12, linhaFim := 12, ponteiroJson := "" }]
theorem fmt_art_00910 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00910_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 1 false true = false) := by decide +kernel

-- MCR-00911 | LO 3481/2003 | nao_verificada | Artigo 2º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00911_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-29;3481", sourceId := 15441, snapshot := "txt/15441.txt", sha256 := "25c8791b703d18d5763fbe0cd1b01d9f08fb7f54047c09e7655eb2629af0a372", trechoExato := "Artigo 2º - Servirá de recurso para cobertura do Crédito Adicional Su-", inicio := 949, fim := 1019, linhaInicio := 23, linhaFim := 23, ponteiroJson := "" }]
theorem fmt_art_00911 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00911_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-00912 | LO 3481/2003 | nao_verificada | Artigo 3º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00912_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-29;3481", sourceId := 15441, snapshot := "txt/15441.txt", sha256 := "25c8791b703d18d5763fbe0cd1b01d9f08fb7f54047c09e7655eb2629af0a372", trechoExato := "Artigo 3º - Esta Lei entrará em vigor na data de sua publicação, revo-", inicio := 2593, fim := 2663, linhaInicio := 59, linhaFim := 59, ponteiroJson := "" }]
theorem fmt_art_00912 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00912_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 3 false true = false) := by decide +kernel

-- MCR-00913 | LO 3480/2003 | nao_verificada | Artigo 1º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00913_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-29;3480", sourceId := 15440, snapshot := "txt/15440.txt", sha256 := "a1930c49b0dafd3e0a76cee4b8cf6ac78248c0701fb47da5d9f62d2f70b597f4", trechoExato := "Artigo 1º - Fica o Chefe do Executivo Municipal autorizado a abrir, no", inicio := 418, fim := 488, linhaInicio := 15, linhaFim := 15, ponteiroJson := "" }]
theorem fmt_art_00913 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00913_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 1 false true = false) := by decide +kernel

-- MCR-00914 | LO 3480/2003 | nao_verificada | Artigo 2º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00914_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-29;3480", sourceId := 15440, snapshot := "txt/15440.txt", sha256 := "a1930c49b0dafd3e0a76cee4b8cf6ac78248c0701fb47da5d9f62d2f70b597f4", trechoExato := "Artigo 2º - Servirá de recurso para cobertura do Crédito Adicional Espe-", inicio := 1006, fim := 1078, linhaInicio := 27, linhaFim := 27, ponteiroJson := "" }]
theorem fmt_art_00914 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00914_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-00915 | LO 3480/2003 | nao_verificada | Artigo 3º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00915_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-29;3480", sourceId := 15440, snapshot := "txt/15440.txt", sha256 := "a1930c49b0dafd3e0a76cee4b8cf6ac78248c0701fb47da5d9f62d2f70b597f4", trechoExato := "Artigo 3º - Fica também o Chefe do Executivo Municipal autorizado a al-", inicio := 2751, fim := 2822, linhaInicio := 63, linhaFim := 63, ponteiroJson := "" }]
theorem fmt_art_00915 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00915_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 3 false true = false) := by decide +kernel

-- MCR-00916 | LO 3480/2003 | nao_verificada | Artigo 4º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00916_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-29;3480", sourceId := 15440, snapshot := "txt/15440.txt", sha256 := "a1930c49b0dafd3e0a76cee4b8cf6ac78248c0701fb47da5d9f62d2f70b597f4", trechoExato := "Artigo 4º - Esta Lei entrará em vigor na data de sua publicação, revo-", inicio := 3098, fim := 3168, linhaInicio := 68, linhaFim := 68, ponteiroJson := "" }]
theorem fmt_art_00916 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00916_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 4 false true = false) := by decide +kernel

-- MCR-00917 | LO 3479/2003 | nao_verificada | Cláusula genérica de revogação vedada após LC 107/2001 (20030429)
def rev_gen_00917_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "clausula_revogacao_generica", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-29;3479", sourceId := 15478, snapshot := "txt/15478.txt", sha256 := "6fe47a3f31e16cd865a656dd25f8e951c67aa89ba48fd696e1e94d41c685c724", trechoExato := "Revogadas as disposições em contrário", inicio := 703, fim := 740, linhaInicio := 15, linhaFim := 15, ponteiroJson := "" }, { papel := "data_norma", tipoFonte := .catalogoSapl, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-29;3479", sourceId := 15478, snapshot := "catalog.json?source_id=15478", sha256 := "289241201389b0ff047a5e704bc106a4a9427dece4803807401e661b5ef74703", trechoExato := "\"data\":\"2003-04-29\"", inicio := 12, fim := 31, linhaInicio := 1, linhaFim := 1, ponteiroJson := "/data" }]
theorem rev_gen_00917 : BrLaw.Evidencia.RegraSobreDadosExtraidos rev_gen_00917_evidencias (BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030429 = true) := by decide +kernel

-- MCR-00918 | LO 3479/2003 | nao_verificada | Artigo 1º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00918_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-29;3479", sourceId := 15478, snapshot := "txt/15478.txt", sha256 := "6fe47a3f31e16cd865a656dd25f8e951c67aa89ba48fd696e1e94d41c685c724", trechoExato := "Artigo 1º - Ficam revisados os subsídios dos Vereadores do município de", inicio := 309, fim := 380, linhaInicio := 10, linhaFim := 10, ponteiroJson := "" }]
theorem fmt_art_00918 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00918_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 1 false true = false) := by decide +kernel

-- MCR-00919 | LO 3479/2003 | nao_verificada | Artigo 2º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00919_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-29;3479", sourceId := 15478, snapshot := "txt/15478.txt", sha256 := "6fe47a3f31e16cd865a656dd25f8e951c67aa89ba48fd696e1e94d41c685c724", trechoExato := "Artigo 2º - Revogadas as disposições em contrário, esta lei entra em vi-", inicio := 691, fim := 763, linhaInicio := 15, linhaFim := 15, ponteiroJson := "" }]
theorem fmt_art_00919 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00919_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-00920 | LO 3478/2003 | nao_verificada | Artigo 1º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00920_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-29;3478", sourceId := 15442, snapshot := "txt/15442.txt", sha256 := "7d9e66b6decb6e1926eb75b1ad820ea830db38e5ea5688ffa10f6f39124e55ff", trechoExato := "Artigo 1º - Fica o Chefe do Executivo Municipal autorizado a abrir, no", inicio := 414, fim := 484, linhaInicio := 12, linhaFim := 12, ponteiroJson := "" }]
theorem fmt_art_00920 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00920_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 1 false true = false) := by decide +kernel

-- MCR-00921 | LO 3478/2003 | nao_verificada | Artigo 2º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00921_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-29;3478", sourceId := 15442, snapshot := "txt/15442.txt", sha256 := "7d9e66b6decb6e1926eb75b1ad820ea830db38e5ea5688ffa10f6f39124e55ff", trechoExato := "Artigo 2º - Servirá de recurso para cobertura do Crédito Adicional Espe-", inicio := 982, fim := 1054, linhaInicio := 22, linhaFim := 22, ponteiroJson := "" }]
theorem fmt_art_00921 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00921_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-00922 | LO 3478/2003 | nao_verificada | Artigo 3º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00922_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-29;3478", sourceId := 15442, snapshot := "txt/15442.txt", sha256 := "7d9e66b6decb6e1926eb75b1ad820ea830db38e5ea5688ffa10f6f39124e55ff", trechoExato := "Artigo 3º - Fica também o Chefe do Executivo Municipal autorizado a al-", inicio := 1530, fim := 1601, linhaInicio := 32, linhaFim := 32, ponteiroJson := "" }]
theorem fmt_art_00922 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00922_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 3 false true = false) := by decide +kernel

-- MCR-00923 | LO 3478/2003 | nao_verificada | Artigo 4º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00923_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-29;3478", sourceId := 15442, snapshot := "txt/15442.txt", sha256 := "7d9e66b6decb6e1926eb75b1ad820ea830db38e5ea5688ffa10f6f39124e55ff", trechoExato := "Artigo 4º - Esta Lei entrará em vigor na data de sua publicação, revo-", inicio := 2024, fim := 2094, linhaInicio := 44, linhaFim := 44, ponteiroJson := "" }]
theorem fmt_art_00923 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00923_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 4 false true = false) := by decide +kernel

-- MCR-00924 | LO 3477/2003 | nao_verificada | Artigo 1º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00924_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-24;3477", sourceId := 15436, snapshot := "txt/15436.txt", sha256 := "b81ba7c0499ed0721cb985aaf739a01673fc02660fcf7d80dcae53ca1a12b255", trechoExato := "Artigo 1º - Fica o Chefe do Poder Executivo Municipal autorizado a fir-", inicio := 474, fim := 545, linhaInicio := 17, linhaFim := 17, ponteiroJson := "" }]
theorem fmt_art_00924 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00924_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 1 false true = false) := by decide +kernel

-- MCR-00925 | LO 3477/2003 | nao_verificada | Artigo 2º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00925_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-24;3477", sourceId := 15436, snapshot := "txt/15436.txt", sha256 := "b81ba7c0499ed0721cb985aaf739a01673fc02660fcf7d80dcae53ca1a12b255", trechoExato := "Artigo 2º - Fica o Prefeito também autorizado a alterar o Anexo Único da", inicio := 802, fim := 874, linhaInicio := 23, linhaFim := 23, ponteiroJson := "" }]
theorem fmt_art_00925 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00925_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-00926 | LO 3477/2003 | nao_verificada | Artigo 3º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00926_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-24;3477", sourceId := 15436, snapshot := "txt/15436.txt", sha256 := "b81ba7c0499ed0721cb985aaf739a01673fc02660fcf7d80dcae53ca1a12b255", trechoExato := "Artigo 3º - Para atender as despesas decorrentes desta Lei, fica o Pre-", inicio := 1427, fim := 1498, linhaInicio := 42, linhaFim := 42, ponteiroJson := "" }]
theorem fmt_art_00926 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00926_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 3 false true = false) := by decide +kernel

-- MCR-00927 | LO 3477/2003 | nao_verificada | Artigo 4º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00927_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-24;3477", sourceId := 15436, snapshot := "txt/15436.txt", sha256 := "b81ba7c0499ed0721cb985aaf739a01673fc02660fcf7d80dcae53ca1a12b255", trechoExato := "Artigo 4º - Servirá de recurso para cobertura do Crédito Adicional Espe-", inicio := 2179, fim := 2251, linhaInicio := 59, linhaFim := 59, ponteiroJson := "" }]
theorem fmt_art_00927 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00927_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 4 false true = false) := by decide +kernel

-- MCR-00928 | LO 3477/2003 | nao_verificada | Artigo 5º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00928_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-24;3477", sourceId := 15436, snapshot := "txt/15436.txt", sha256 := "b81ba7c0499ed0721cb985aaf739a01673fc02660fcf7d80dcae53ca1a12b255", trechoExato := "Artigo 5º - Esta Lei entrará em vigor na data de sua publicação, revo-", inicio := 2626, fim := 2696, linhaInicio := 67, linhaFim := 67, ponteiroJson := "" }]
theorem fmt_art_00928 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00928_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 5 false true = false) := by decide +kernel

-- MCR-00929 | LO 3476/2003 | nao_verificada | Artigo 1º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00929_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-24;3476", sourceId := 15438, snapshot := "txt/15438.txt", sha256 := "4b00bb38afc9b498f49fa192381409dda9bd02b5124f85e4eefa4b3b81be6d3d", trechoExato := "Artigo 1º - Fica o Chefe do Poder Executivo Municipal autorizado a", inicio := 393, fim := 459, linhaInicio := 19, linhaFim := 19, ponteiroJson := "" }]
theorem fmt_art_00929 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00929_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 1 false true = false) := by decide +kernel

-- MCR-00930 | LO 3476/2003 | nao_verificada | Artigo 2º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00930_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-24;3476", sourceId := 15438, snapshot := "txt/15438.txt", sha256 := "4b00bb38afc9b498f49fa192381409dda9bd02b5124f85e4eefa4b3b81be6d3d", trechoExato := "Artigo 2º - O Chefe do Poder Executivo Municipal fica igualmente auto-", inicio := 1193, fim := 1263, linhaInicio := 32, linhaFim := 32, ponteiroJson := "" }]
theorem fmt_art_00930 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00930_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-00931 | LO 3476/2003 | nao_verificada | Artigo 3º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00931_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-24;3476", sourceId := 15438, snapshot := "txt/15438.txt", sha256 := "4b00bb38afc9b498f49fa192381409dda9bd02b5124f85e4eefa4b3b81be6d3d", trechoExato := "Artigo 3º - As despesas decorrentes com a execução desta Lei, corre-", inicio := 1404, fim := 1472, linhaInicio := 36, linhaFim := 36, ponteiroJson := "" }]
theorem fmt_art_00931 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00931_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 3 false true = false) := by decide +kernel

-- MCR-00932 | LO 3476/2003 | nao_verificada | Artigo 4º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00932_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-24;3476", sourceId := 15438, snapshot := "txt/15438.txt", sha256 := "4b00bb38afc9b498f49fa192381409dda9bd02b5124f85e4eefa4b3b81be6d3d", trechoExato := "Artigo 4º - O Poder Executivo fiscalizará e acompanhará o disposto", inicio := 1580, fim := 1646, linhaInicio := 40, linhaFim := 40, ponteiroJson := "" }]
theorem fmt_art_00932 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00932_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 4 false true = false) := by decide +kernel

-- MCR-00933 | LO 3476/2003 | nao_verificada | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00933_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "remissao_origem", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-24;3476", sourceId := 15438, snapshot := "txt/15438.txt", sha256 := "4b00bb38afc9b498f49fa192381409dda9bd02b5124f85e4eefa4b3b81be6d3d", trechoExato := "Lei nº 2.070, de 19 de\nsetembro de 1989", inicio := 593, fim := 632, linhaInicio := 21, linhaFim := 22, ponteiroJson := "" }, { papel := "revogacao_alvo", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2022-07-08;5353", sourceId := 10674, snapshot := "txt/10674.txt", sha256 := "cf27a17f61873795d5dc60d1c3d881f45f5988eb90b14f7cd8aef280f48827b5", trechoExato := "revogadas as\ndisposições em contrário, em especial a Lei Municipal n° 2.070, de 19 de setembro de\n1989", inicio := 39036, fim := 39138, linhaInicio := 679, linhaFim := 681, ponteiroJson := "" }]
def rem_norma_rev_00933_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00933 : BrLaw.Evidencia.RegraSobreDadosExtraidos rem_norma_rev_00933_evidencias (BrLaw.avaliar rem_norma_rev_00933_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada) := by decide +kernel

-- MCR-00934 | LO 3475/2003 | nao_verificada | Artigo 1º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00934_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-22;3475", sourceId := 15439, snapshot := "txt/15439.txt", sha256 := "5a7f27be9b35461615648a877398df24b92ee350c314be7e5c88bb7d2e1a847b", trechoExato := "Artigo 1º - Fica o Chefe do Executivo Municipal autorizado a abrir, no", inicio := 414, fim := 484, linhaInicio := 11, linhaFim := 11, ponteiroJson := "" }]
theorem fmt_art_00934 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00934_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 1 false true = false) := by decide +kernel

-- MCR-00935 | LO 3475/2003 | nao_verificada | Artigo 2º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00935_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-22;3475", sourceId := 15439, snapshot := "txt/15439.txt", sha256 := "5a7f27be9b35461615648a877398df24b92ee350c314be7e5c88bb7d2e1a847b", trechoExato := "Artigo 2º - Servirá de recurso para cobertura do Crédito Adicional Espe-", inicio := 1065, fim := 1137, linhaInicio := 22, linhaFim := 22, ponteiroJson := "" }]
theorem fmt_art_00935 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00935_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-00936 | LO 3475/2003 | nao_verificada | Artigo 3º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00936_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-22;3475", sourceId := 15439, snapshot := "txt/15439.txt", sha256 := "5a7f27be9b35461615648a877398df24b92ee350c314be7e5c88bb7d2e1a847b", trechoExato := "Artigo 3º - Fica também o Chefe do Executivo Municipal autorizado a al-", inicio := 1565, fim := 1636, linhaInicio := 31, linhaFim := 31, ponteiroJson := "" }]
theorem fmt_art_00936 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00936_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 3 false true = false) := by decide +kernel

-- MCR-00937 | LO 3474/2003 | nao_verificada | Artigo 1º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00937_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-22;3474", sourceId := 15437, snapshot := "txt/15437.txt", sha256 := "48eee4ab8ba41d6f83a5e8dee4076b7e2043f763e7f7d1f9bc6cf272ab675712", trechoExato := "Artigo 1º - Fica o Chefe do Poder Executivo Municipal autorizado a con-", inicio := 483, fim := 554, linhaInicio := 17, linhaFim := 17, ponteiroJson := "" }]
theorem fmt_art_00937 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00937_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 1 false true = false) := by decide +kernel

-- MCR-00938 | LO 3474/2003 | nao_verificada | Artigo 2º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00938_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-22;3474", sourceId := 15437, snapshot := "txt/15437.txt", sha256 := "48eee4ab8ba41d6f83a5e8dee4076b7e2043f763e7f7d1f9bc6cf272ab675712", trechoExato := "Artigo 2º - O Chefe do Poder Executivo Municipal fica igualmente auto-", inicio := 1662, fim := 1732, linhaInicio := 36, linhaFim := 36, ponteiroJson := "" }]
theorem fmt_art_00938 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00938_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-00939 | LO 3474/2003 | nao_verificada | Artigo 3º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00939_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-22;3474", sourceId := 15437, snapshot := "txt/15437.txt", sha256 := "48eee4ab8ba41d6f83a5e8dee4076b7e2043f763e7f7d1f9bc6cf272ab675712", trechoExato := "Artigo 3º - Fica o Prefeito ainda autorizado a celebrar os documentos", inicio := 2507, fim := 2576, linhaInicio := 61, linhaFim := 61, ponteiroJson := "" }]
theorem fmt_art_00939 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00939_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 3 false true = false) := by decide +kernel

-- MCR-00940 | LO 3474/2003 | nao_verificada | Artigo 4º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00940_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-22;3474", sourceId := 15437, snapshot := "txt/15437.txt", sha256 := "48eee4ab8ba41d6f83a5e8dee4076b7e2043f763e7f7d1f9bc6cf272ab675712", trechoExato := "Artigo 4º - As despesas decorrentes com a execução desta Lei, correrão", inicio := 2691, fim := 2761, linhaInicio := 65, linhaFim := 65, ponteiroJson := "" }]
theorem fmt_art_00940 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00940_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 4 false true = false) := by decide +kernel

-- MCR-00941 | LO 3474/2003 | nao_verificada | Artigo 5º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00941_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-22;3474", sourceId := 15437, snapshot := "txt/15437.txt", sha256 := "48eee4ab8ba41d6f83a5e8dee4076b7e2043f763e7f7d1f9bc6cf272ab675712", trechoExato := "Artigo 5º - O Poder Executivo fiscalizará e acompanhará o disposto na", inicio := 2891, fim := 2960, linhaInicio := 69, linhaFim := 69, ponteiroJson := "" }]
theorem fmt_art_00941 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00941_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 5 false true = false) := by decide +kernel

-- MCR-00942 | LO 3474/2003 | nao_verificada | Artigo 6º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00942_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-22;3474", sourceId := 15437, snapshot := "txt/15437.txt", sha256 := "48eee4ab8ba41d6f83a5e8dee4076b7e2043f763e7f7d1f9bc6cf272ab675712", trechoExato := "Artigo 6º - Esta Lei entrará em vigor na data de sua publicação, revo-", inicio := 3104, fim := 3174, linhaInicio := 73, linhaFim := 73, ponteiroJson := "" }]
theorem fmt_art_00942 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00942_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 6 false true = false) := by decide +kernel

-- MCR-00943 | LO 3473/2003 | nao_verificada | Artigo 1º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00943_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-03;3473", sourceId := 15435, snapshot := "txt/15435.txt", sha256 := "4b1ac8d5c6e191bf723d79115f5e9b065ed29fd445d2df24c001747bb65b01d8", trechoExato := "Artigo 1º - O Artigo 2º, da Lei nº 3.439, de 03 de outubro de 2002, que", inicio := 468, fim := 539, linhaInicio := 17, linhaFim := 17, ponteiroJson := "" }]
theorem fmt_art_00943 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00943_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 1 false true = false) := by decide +kernel

-- MCR-00944 | LO 3473/2003 | nao_verificada | Artigo 2º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00944_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-03;3473", sourceId := 15435, snapshot := "txt/15435.txt", sha256 := "4b1ac8d5c6e191bf723d79115f5e9b065ed29fd445d2df24c001747bb65b01d8", trechoExato := "Artigo 2º - Esta Lei entrará em vigor na data de sua publicação, revo-", inicio := 2005, fim := 2075, linhaInicio := 61, linhaFim := 61, ponteiroJson := "" }]
theorem fmt_art_00944 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00944_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-00945 | LO 3473/2003 | nao_verificada | Remissão à norma revogada LO 3439/2002
def rem_norma_rev_00945_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "remissao_origem", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-04-03;3473", sourceId := 15435, snapshot := "txt/15435.txt", sha256 := "4b1ac8d5c6e191bf723d79115f5e9b065ed29fd445d2df24c001747bb65b01d8", trechoExato := "Artigo 2º, da Lei nº 3.439, de 03 de outubro de 2002", inicio := 482, fim := 534, linhaInicio := 17, linhaFim := 17, ponteiroJson := "" }, { papel := "revogacao_alvo", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2002-10-03;3439", sourceId := 15285, snapshot := "txt/15285.txt", sha256 := "fd9a6b54aba38fe34ae8f1169e130017908a095e6002fa2d84d61729082d2013", trechoExato := "(Revogada pela Lei", inicio := 52, fim := 70, linhaInicio := 4, linhaFim := 4, ponteiroJson := "" }]
def rem_norma_rev_00945_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00945 : BrLaw.Evidencia.RegraSobreDadosExtraidos rem_norma_rev_00945_evidencias (BrLaw.avaliar rem_norma_rev_00945_alvo ⟨1, 200, 0, 0⟩ = .normaRevogada) := by decide +kernel

-- MCR-00946 | LO 3472/2003 | nao_verificada | Artigo 1º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00946_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-03-26;3472", sourceId := 15434, snapshot := "txt/15434.txt", sha256 := "14bcd09925020c857613a1a2de267cdd76379cef04c40bbcc615b2d48274abc3", trechoExato := "Artigo 1º - Objetivando estabelecer a busca de conhecimento inter-", inicio := 520, fim := 586, linhaInicio := 18, linhaFim := 18, ponteiroJson := "" }]
theorem fmt_art_00946 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00946_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 1 false true = false) := by decide +kernel

-- MCR-00947 | LO 3472/2003 | nao_verificada | Artigo 2º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00947_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-03-26;3472", sourceId := 15434, snapshot := "txt/15434.txt", sha256 := "14bcd09925020c857613a1a2de267cdd76379cef04c40bbcc615b2d48274abc3", trechoExato := "Artigo 2º - Fica também autorizado a receber um servidor do Município", inicio := 809, fim := 878, linhaInicio := 23, linhaFim := 23, ponteiroJson := "" }]
theorem fmt_art_00947 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00947_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-00948 | LO 3472/2003 | nao_verificada | Artigo 3º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00948_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-03-26;3472", sourceId := 15434, snapshot := "txt/15434.txt", sha256 := "14bcd09925020c857613a1a2de267cdd76379cef04c40bbcc615b2d48274abc3", trechoExato := "Artigo 3º - Cada Município arcará com a remuneração do seu servidor,", inicio := 1009, fim := 1077, linhaInicio := 27, linhaFim := 27, ponteiroJson := "" }]
theorem fmt_art_00948 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00948_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 3 false true = false) := by decide +kernel

-- MCR-00949 | LO 3472/2003 | nao_verificada | Artigo 4º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00949_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-03-26;3472", sourceId := 15434, snapshot := "txt/15434.txt", sha256 := "14bcd09925020c857613a1a2de267cdd76379cef04c40bbcc615b2d48274abc3", trechoExato := "Artigo 4º - O servidor deverá apresentar relatório anual das suas ativi-", inicio := 1116, fim := 1188, linhaInicio := 30, linhaFim := 30, ponteiroJson := "" }]
theorem fmt_art_00949 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00949_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 4 false true = false) := by decide +kernel

-- MCR-00950 | LO 3471/2003 | nao_verificada | Artigo 1º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00950_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-03-18;3471", sourceId := 15433, snapshot := "txt/15433.txt", sha256 := "24080078a7254100fe3f0d60d47856f2ae52ac971bf0e88873a90095faecb685", trechoExato := "Artigo 1º - Fica o Chefe do Executivo Municipal autorizado a alterar a", inicio := 431, fim := 501, linhaInicio := 16, linhaFim := 16, ponteiroJson := "" }]
theorem fmt_art_00950 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00950_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 1 false true = false) := by decide +kernel

-- MCR-00951 | LO 3471/2003 | nao_verificada | Artigo 2º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00951_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-03-18;3471", sourceId := 15433, snapshot := "txt/15433.txt", sha256 := "24080078a7254100fe3f0d60d47856f2ae52ac971bf0e88873a90095faecb685", trechoExato := "Artigo 2º - Fica também o Chefe do Executivo Municipal autorizado a al-", inicio := 906, fim := 977, linhaInicio := 34, linhaFim := 34, ponteiroJson := "" }]
theorem fmt_art_00951 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00951_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-00952 | LO 3471/2003 | nao_verificada | Artigo 3º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00952_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-03-18;3471", sourceId := 15433, snapshot := "txt/15433.txt", sha256 := "24080078a7254100fe3f0d60d47856f2ae52ac971bf0e88873a90095faecb685", trechoExato := "Artigo 3º - Para atender as despesas decorrentes desta Lei, fica o Pre-", inicio := 1163, fim := 1234, linhaInicio := 39, linhaFim := 39, ponteiroJson := "" }]
theorem fmt_art_00952 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00952_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 3 false true = false) := by decide +kernel

-- MCR-00953 | LO 3471/2003 | nao_verificada | Artigo 4º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00953_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-03-18;3471", sourceId := 15433, snapshot := "txt/15433.txt", sha256 := "24080078a7254100fe3f0d60d47856f2ae52ac971bf0e88873a90095faecb685", trechoExato := "Artigo 4º - Servirá de recurso para cobertura do Crédito Adicional Espe-", inicio := 1926, fim := 1998, linhaInicio := 57, linhaFim := 57, ponteiroJson := "" }]
theorem fmt_art_00953 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00953_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 4 false true = false) := by decide +kernel

-- MCR-00954 | LO 3471/2003 | nao_verificada | Artigo 5º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00954_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-03-18;3471", sourceId := 15433, snapshot := "txt/15433.txt", sha256 := "24080078a7254100fe3f0d60d47856f2ae52ac971bf0e88873a90095faecb685", trechoExato := "Artigo 5º - Esta Lei entrará em vigor na data de sua publicação, revo-", inicio := 2423, fim := 2493, linhaInicio := 66, linhaFim := 66, ponteiroJson := "" }]
theorem fmt_art_00954 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00954_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 5 false true = false) := by decide +kernel

-- MCR-00955 | LO 3470/2003 | nao_verificada | Cláusula genérica de revogação vedada após LC 107/2001 (20030314)
def rev_gen_00955_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "clausula_revogacao_generica", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-03-14;3470", sourceId := 15497, snapshot := "txt/15497.txt", sha256 := "31fcfbe1def4c1edbb2e58e5840ccc070908cf447449b56c166fa835f11df5ff", trechoExato := "revogadas as disposições em\ncontrário", inicio := 576, fim := 613, linhaInicio := 23, linhaFim := 24, ponteiroJson := "" }, { papel := "data_norma", tipoFonte := .catalogoSapl, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-03-14;3470", sourceId := 15497, snapshot := "catalog.json?source_id=15497", sha256 := "fc049ed12a11121a6d906defa576d54c96be70364fa1137334e787e8850ee1f8", trechoExato := "\"data\":\"2003-03-14\"", inicio := 12, fim := 31, linhaInicio := 1, linhaFim := 1, ponteiroJson := "/data" }]
theorem rev_gen_00955 : BrLaw.Evidencia.RegraSobreDadosExtraidos rev_gen_00955_evidencias (BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030314 = true) := by decide +kernel

-- MCR-00956 | LO 3469/2003 | nao_verificada | Cláusula genérica de revogação vedada após LC 107/2001 (20030314)
def rev_gen_00956_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "clausula_revogacao_generica", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-03-14;3469", sourceId := 15431, snapshot := "txt/15431.txt", sha256 := "f94910c2da2957dc2020d313e6148799338db29ad12852944b3aad1031fb0bcf", trechoExato := "revogadas as disposições em\ncontrário", inicio := 6414, fim := 6451, linhaInicio := 139, linhaFim := 140, ponteiroJson := "" }, { papel := "data_norma", tipoFonte := .catalogoSapl, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-03-14;3469", sourceId := 15431, snapshot := "catalog.json?source_id=15431", sha256 := "6a4220a0249ceb420d1f74cf81d5222810bcb5ef2e0d1ab6b7a58d3fcff8129d", trechoExato := "\"data\":\"2003-03-14\"", inicio := 12, fim := 31, linhaInicio := 1, linhaFim := 1, ponteiroJson := "/data" }]
theorem rev_gen_00956 : BrLaw.Evidencia.RegraSobreDadosExtraidos rev_gen_00956_evidencias (BrLaw.Regras.clausulaRevogacaoGenericaProibida 20030314 = true) := by decide +kernel

-- MCR-00957 | LO 3468/2003 | nao_verificada | Artigo 1º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00957_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-03-13;3468", sourceId := 15432, snapshot := "txt/15432.txt", sha256 := "d8a6a5256f7e0a763316e231d000376fd2583d0617d8cb7afcc8e6056980319f", trechoExato := "Artigo 1º - Fica o Chefe do Executivo Municipal autorizado a alterar a", inicio := 432, fim := 502, linhaInicio := 16, linhaFim := 16, ponteiroJson := "" }]
theorem fmt_art_00957 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00957_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 1 false true = false) := by decide +kernel

-- MCR-00958 | LO 3468/2003 | nao_verificada | Artigo 2º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00958_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-03-13;3468", sourceId := 15432, snapshot := "txt/15432.txt", sha256 := "d8a6a5256f7e0a763316e231d000376fd2583d0617d8cb7afcc8e6056980319f", trechoExato := "Artigo 2º - Fica também o Chefe do Executivo Municipal autorizado a al-", inicio := 1140, fim := 1211, linhaInicio := 40, linhaFim := 40, ponteiroJson := "" }]
theorem fmt_art_00958 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00958_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 2 false true = false) := by decide +kernel

-- MCR-00959 | LO 3468/2003 | nao_verificada | Artigo 3º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00959_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-03-13;3468", sourceId := 15432, snapshot := "txt/15432.txt", sha256 := "d8a6a5256f7e0a763316e231d000376fd2583d0617d8cb7afcc8e6056980319f", trechoExato := "Artigo 3º - Para atender as despesas decorrentes do Artigo 1º, fica", inicio := 1397, fim := 1464, linhaInicio := 45, linhaFim := 45, ponteiroJson := "" }]
theorem fmt_art_00959 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00959_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 3 false true = false) := by decide +kernel

-- MCR-00960 | LO 3468/2003 | nao_verificada | Artigo 4º: LC 95/1998, art. 10, I prevê a abreviatura 'Art.' em vez de 'Artigo'
def fmt_art_00960_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "artigo_formatacao", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-03-13;3468", sourceId := 15432, snapshot := "txt/15432.txt", sha256 := "d8a6a5256f7e0a763316e231d000376fd2583d0617d8cb7afcc8e6056980319f", trechoExato := "Artigo 4º - Servirá de recurso para cobertura do Crédito Adicional Espe-", inicio := 2609, fim := 2681, linhaInicio := 72, linhaFim := 72, ponteiroJson := "" }]
theorem fmt_art_00960 : BrLaw.Evidencia.RegraSobreDadosExtraidos fmt_art_00960_evidencias (BrLaw.Regras.formatacaoArtigoLC95Valida 4 false true = false) := by decide +kernel

end BrLaw.Achados.Mcr012
