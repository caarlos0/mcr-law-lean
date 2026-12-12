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

-- LO 3494/2003 | nao_verificada | Salto na numeração de incisos em Art. 5: I seguido de III
def salto_inc_605661bb4501d306_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "inciso_anterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-07-10;3494", sourceId := 15443, snapshot := "txt/15443.txt", sha256 := "ffcc82684f5511e1cc575992542d2e89677fe9e7caed7f4271907f0979dad8d1", trechoExato := "I - texto de lei;", inicio := 3461, fim := 3478, linhaInicio := 63, linhaFim := 63, ponteiroJson := "" }, { papel := "inciso_posterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2003-07-10;3494", sourceId := 15443, snapshot := "txt/15443.txt", sha256 := "ffcc82684f5511e1cc575992542d2e89677fe9e7caed7f4271907f0979dad8d1", trechoExato := "III - demonstrativo da receita, segundo as categorias econômicas;", inicio := 3556, fim := 3621, linhaInicio := 66, linhaFim := 66, ponteiroJson := "" }]
theorem salto_inc_605661bb4501d306 : BrLaw.Evidencia.RegraSobreDadosExtraidos salto_inc_605661bb4501d306_evidencias ((BrLaw.saltos [100, 300, 400, 500, 600, 700]).contains (100, 300) = true) := by decide +kernel

-- LC 129/2021 | nao_verificada | Salto na numeração de incisos em Art. 239: I seguido de IV
def salto_inc_7a28eb4f36f87970_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "inciso_anterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2021-06-29;129", sourceId := 10353, snapshot := "txt/10353.txt", sha256 := "a8722af6d9f4ca7a882da4556b91d40ad5b42c32e8319f6de91f1fd9b9ee5af0", trechoExato := "I- os contratos translativos de bens imóveis realizados entre a União e o", inicio := 19259, fim := 19332, linhaInicio := 468, linhaFim := 468, ponteiroJson := "" }, { papel := "inciso_posterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2021-06-29;129", sourceId := 10353, snapshot := "txt/10353.txt", sha256 := "a8722af6d9f4ca7a882da4556b91d40ad5b42c32e8319f6de91f1fd9b9ee5af0", trechoExato := "IV - templos de qualquer culto, independente da fé professada.", inicio := 19834, fim := 19896, linhaInicio := 480, linhaFim := 480, ponteiroJson := "" }]
theorem salto_inc_7a28eb4f36f87970 : BrLaw.Evidencia.RegraSobreDadosExtraidos salto_inc_7a28eb4f36f87970_evidencias ((BrLaw.saltos [100, 400]).contains (100, 400) = true) := by decide +kernel

-- LO 5726/2026 | verificada_no_kernel | Salto na numeração de incisos em Art. 4: III seguido de V
def salto_inc_95b7bca297fd128d_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2026-12-03;5726", sourceId := 15977, snapshot := "txt/15977.txt", sha256 := "7548f21446fc1a12c8625d33229ce9d465bafaeae46064a122d86860509ed3c4", trechoExato := "III - as políticas municipais de inclusão social, educação, saúde, meio\nambiente e desenvolvimento urbano;\nV - os demais planos setoriais vigentes.", inicio := 5525, fim := 5672, linhaInicio := 98, linhaFim := 100, ponteiroJson := "" }
theorem salto_inc_95b7bca297fd128d : BrLaw.Evidencia.SaltoExtraidoConfere salto_inc_95b7bca297fd128d_evidencia .inciso 300 500 := by decide +kernel

-- LO 5720/2026 | verificada_no_kernel | Salto na numeração de incisos em Art. 55: III seguido de V
def salto_inc_d24632c125fd6e6c_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2026-10-27;5720", sourceId := 15098, snapshot := "txt/15098.txt", sha256 := "458d043c9cd6c8de18d804ce90689041b9b33abe3dec0864ef3681918bdd134c", trechoExato := "III - recursos de cofinanciamentos, convênios, ajustes, emendas e\ninstrumentos legalmente admitidos;\nV - doações, legados, auxílios e contribuições legalmente aceitos;", inicio := 35986, fim := 36153, linhaInicio := 632, linhaFim := 634, ponteiroJson := "" }
theorem salto_inc_d24632c125fd6e6c : BrLaw.Evidencia.SaltoExtraidoConfere salto_inc_d24632c125fd6e6c_evidencia .inciso 300 500 := by decide +kernel

-- LO 4540/2013 | verificada_no_kernel | Salto na numeração de incisos em Art. 1, parágrafo único: V seguido de VII
private def salto_inc_d269e21d9a876787_c0 : String := "V. Conservação de vias públicas com recapeamento, pintura e\nconserto e confecção de meio-fios, limpeza, manutenção e desobstrução de\n"
private def salto_inc_d269e21d9a876787_c1 : String := "bueiros, bocas de lobo e galerias pluviais, tapa buracos e recuperação de\npasseios e calçadas;\n\x0c           VI. Recuperação de estradas rurais e urbanas bem como reparos\n"
private def salto_inc_d269e21d9a876787_c2 : String := "e manutenção em pontes, bueiros e passadores, roçada e limpeza nas\nmargens de estradas vicinais e rodovias pavimentadas do Município;\n\n             VII. Acesso às propriedades rurais;"
def salto_inc_d269e21d9a876787_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2013-05-11;4540", sourceId := 1510, snapshot := "txt/1510.txt", sha256 := "e1e656fc0c587ad9da68afd89728bfcde136d7948ce5c7e8c991cf2bc7d80a5c", trechoExato := "", inicio := 1683, fim := 2168, linhaInicio := 45, linhaFim := 53, ponteiroJson := "", trechoPartes := [salto_inc_d269e21d9a876787_c0, salto_inc_d269e21d9a876787_c1, salto_inc_d269e21d9a876787_c2] }
private def salto_inc_d269e21d9a876787_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 133, lineCount := 2, prevRefArt := false, prevRefSub := false }
private theorem salto_inc_d269e21d9a876787_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial salto_inc_d269e21d9a876787_c0 = some (salto_inc_d269e21d9a876787_s0, [(.cabecalho .inciso 500 false, false), (.texto, false)]) := by decide +kernel
private def salto_inc_d269e21d9a876787_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 302, lineCount := 5, prevRefArt := false, prevRefSub := false }
private theorem salto_inc_d269e21d9a876787_p1 : BrLaw.Evidencia.escanearParte salto_inc_d269e21d9a876787_s0 salto_inc_d269e21d9a876787_c1 = some (salto_inc_d269e21d9a876787_s1, [(.texto, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def salto_inc_d269e21d9a876787_s2 : BrLaw.Evidencia.CursorScan := { curFragsRev := [[Char.ofNat 59, Char.ofNat 115, Char.ofNat 105, Char.ofNat 97, Char.ofNat 114, Char.ofNat 117, Char.ofNat 114, Char.ofNat 32, Char.ofNat 115, Char.ofNat 101, Char.ofNat 100, Char.ofNat 97, Char.ofNat 100, Char.ofNat 101, Char.ofNat 105, Char.ofNat 114, Char.ofNat 112, Char.ofNat 111, Char.ofNat 114, Char.ofNat 112, Char.ofNat 32, Char.ofNat 115, Char.ofNat 224, Char.ofNat 32, Char.ofNat 111, Char.ofNat 115, Char.ofNat 115, Char.ofNat 101, Char.ofNat 99, Char.ofNat 65, Char.ofNat 32, Char.ofNat 46, Char.ofNat 73, Char.ofNat 73, Char.ofNat 86, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32, Char.ofNat 32]], charCount := 485, lineCount := 8, prevRefArt := false, prevRefSub := false }
private theorem salto_inc_d269e21d9a876787_p2 : BrLaw.Evidencia.escanearParte salto_inc_d269e21d9a876787_s1 salto_inc_d269e21d9a876787_c2 = some (salto_inc_d269e21d9a876787_s2, [(.texto, false), (.texto, false), (.texto, false)]) := by decide +kernel
private theorem salto_inc_d269e21d9a876787_fim : BrLaw.Evidencia.finalizarScan salto_inc_d269e21d9a876787_s2 = some (.cabecalho .inciso 700 false, false) := by decide +kernel
theorem salto_inc_d269e21d9a876787 : BrLaw.Evidencia.SaltoExtraidoConfere salto_inc_d269e21d9a876787_evidencia .inciso 500 700 := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_inc_d269e21d9a876787_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_inc_d269e21d9a876787_p1 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_inc_d269e21d9a876787_p2 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty salto_inc_d269e21d9a876787_s2))))
  exact BrLaw.Evidencia.saltoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 salto_inc_d269e21d9a876787_fim (by decide +kernel)

-- LO 4780/2015 | nao_verificada | Salto na numeração de incisos em Art. 7: I seguido de III
def salto_inc_faed28f054b5d320_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "inciso_anterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2015-08-25;4780", sourceId := 1858, snapshot := "txt/1858.txt", sha256 := "777f87ded391e03c5ad74de3c69ae508a9a822713d5a645a3399aa17a751105c", trechoExato := "I - estabelecer diretrizes de sua área;", inicio := 5021, fim := 5060, linhaInicio := 98, linhaFim := 98, ponteiroJson := "" }, { papel := "inciso_posterior", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2015-08-25;4780", sourceId := 1858, snapshot := "txt/1858.txt", sha256 := "777f87ded391e03c5ad74de3c69ae508a9a822713d5a645a3399aa17a751105c", trechoExato := "III - desenvolver estudos e pesquisas visando o aperfeiçoamento das", inicio := 5217, fim := 5284, linhaInicio := 101, linhaFim := 101, ponteiroJson := "" }]
theorem salto_inc_faed28f054b5d320 : BrLaw.Evidencia.RegraSobreDadosExtraidos salto_inc_faed28f054b5d320_evidencias ((BrLaw.saltos [100, 300, 500]).contains (100, 300) = true) := by decide +kernel

end BrLaw.Achados.Mcr
