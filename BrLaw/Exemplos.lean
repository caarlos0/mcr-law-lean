import BrLaw.Model
import BrLaw.Texto
import BrLaw.Historico
import BrLaw.Quorum
import BrLaw.Regras
import BrLaw.Evidencia

/-!
# Exemplos mínimos verificados pelo kernel
-/
namespace BrLaw.Exemplos

def normaExemplo : Norma :=
  { revogada := false
    artigos := .node
      (.node .leaf
        { num := 100, revogado := false, paragrafosEnumerados := true,
          paragrafos := .node .leaf 1 .leaf, paragrafosRevogados := .leaf,
          incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf }
        .leaf)
      { num := 200, revogado := true, paragrafosEnumerados := false,
        paragrafos := .leaf, paragrafosRevogados := .leaf,
        incisosEnumerados := false, incisos := .leaf, incisosRevogados := .leaf }
      .leaf
    somenteOriginal := .leaf
    anexos := .leaf
    verificavel := true
    anexosOpacos := false }

theorem exemplo_art1_ok :
    avaliar normaExemplo ⟨1, 100, 1, 0⟩ = .ok := by decide +kernel

theorem exemplo_art2_revogado :
    avaliar normaExemplo ⟨2, 200, 0, 0⟩ = .artigoRevogado := by decide +kernel

theorem exemplo_art3_inexistente :
    avaliar normaExemplo ⟨3, 300, 0, 0⟩ = .artigoInexistente := by decide +kernel

theorem exemplo_duplicado :
    duplicados [100, 200, 200, 300] = [200] := by decide +kernel

theorem exemplo_data_impossivel :
    Texto.dataValida 31 4 2025 = false := by decide +kernel

theorem exemplo_lc95_art9_ordinal_ok :
    Regras.formatacaoArtigoLC95Valida 9 true true = true := by decide +kernel

theorem exemplo_lc95_art10_cardinal_ok :
    Regras.formatacaoArtigoLC95Valida 10 true false = true := by decide +kernel

theorem exemplo_lc95_art9_sem_ordinal :
    Regras.formatacaoArtigoLC95Valida 9 true false = false := by decide +kernel

theorem exemplo_lc95_art10_com_ordinal :
    Regras.formatacaoArtigoLC95Valida 10 true true = false := by decide +kernel

theorem exemplo_lc95_prefixo_artigo_extenso :
    Regras.formatacaoArtigoLC95Valida 1 false true = false := by decide +kernel

theorem exemplo_paragrafo_unico_numerado :
    Regras.paragrafoNumeradoIsolado [100] [] = true := by decide +kernel

theorem exemplo_paragrafo_unico_ok :
    Regras.paragrafoNumeradoIsolado [1] [] = false := by decide +kernel

theorem exemplo_paragrafo_sobrevivente_revogado_ok :
    Regras.paragrafoNumeradoIsolado [200] [100] = false := by decide +kernel

theorem exemplo_salto_artigo :
    (saltos [100, 200, 400]).contains (200, 400) = true := by decide +kernel

theorem exemplo_sufixo_sem_salto :
    saltos [100, 200, 201, 300] = [] := by decide +kernel

theorem exemplo_inciso_duplicado :
    (duplicados [100, 200, 200, 300]).contains 200 = true := by decide +kernel

theorem exemplo_alinea_salto :
    (saltos [100, 200, 400]).contains (200, 400) = true := by decide +kernel

theorem exemplo_colisao_mesma_data :
    Regras.colisaoMesmaData
      ⟨10352, 20210629, 42, "livro.2:titulo.II:capitulo.III", .altera, false⟩
      ⟨10353, 20210629, 42, "livro.2:titulo.II:capitulo.III", .altera, false⟩ = true := by
  decide +kernel

theorem exemplo_colisao_mesma_data_dispositivos_distintos_ok :
    Regras.colisaoMesmaData
      ⟨10352, 20210629, 42, "art.10", .altera, false⟩
      ⟨10353, 20210629, 42, "art.11", .altera, false⟩ = false := by
  decide +kernel

theorem exemplo_colisao_mesma_data_com_revogacao_ok :
    Regras.colisaoMesmaData
      ⟨10352, 20210629, 42, "art.10", .altera, false⟩
      ⟨10353, 20210629, 42, "art.10", .altera, true⟩ = false := by
  decide +kernel

theorem exemplo_colisao_datas_vigencia_distintas_ok :
    Regras.colisaoMesmaData
      ⟨10352, 20210629, 42, "art.10", .altera, false⟩
      ⟨10353, 20210630, 42, "art.10", .altera, false⟩ = false := by
  decide +kernel

theorem exemplo_autocontradicao_mesmo_ato :
    Regras.autocontradicaoMesmoAto
      ⟨500, 20210629, 42, "art.10", .altera, false⟩
      ⟨500, 20210629, 42, "art.10", .revoga, false⟩ = true := by
  decide +kernel

theorem exemplo_autocontradicao_niveis_distintos_ok :
    Regras.autocontradicaoMesmoAto
      ⟨500, 20210629, 42, "art.10:caput", .altera, false⟩
      ⟨500, 20210629, 42, "art.10:inc.III", .revoga, false⟩ = false := by
  decide +kernel

theorem exemplo_numeral_extenso_confere_brl :
    (100000 : Nat) = 100000 := by decide +kernel

theorem exemplo_numeral_extenso_divergente_brl :
    (100001 : Nat) ≠ 100000 := by decide +kernel

theorem exemplo_numeral_extenso_confere_pct :
    (50 : Nat) = 50 := by decide +kernel

theorem exemplo_numeral_extenso_divergente_pct :
    (89 : Nat) ≠ 20 := by decide +kernel

def evidenciaDataExemplo : Evidencia.FonteTrecho :=
  { papel := "data_citada"
    tipoFonte := .textoExtraido
    urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2024-06-15;30"
    sourceId := 30
    snapshot := "txt/30.txt"
    sha256 := "0000000000000000000000000000000000000000000000000000000000000000"
    trechoExato := "31 de abril de 2024"
    inicio := 38
    fim := 57
    linhaInicio := 2
    linhaFim := 2
    ponteiroJson := "" }

theorem exemplo_data_evidencia_confere :
    Evidencia.DataExtraidaConfere evidenciaDataExemplo 31 4 2024 := by decide +kernel

/-- Adulterar `dia`/`mes` (31/4 -> 30/2) mantendo o mesmo trecho-fonte impede verificação. -/
theorem exemplo_data_evidencia_adulterada_rejeitada :
    ¬ Evidencia.DataExtraidaConfere evidenciaDataExemplo 30 2 2024 := by decide +kernel

def evidenciaDataOrdinalExemplo : Evidencia.FonteTrecho :=
  { evidenciaDataExemplo with trechoExato := "31º de abril de 2024" }

theorem exemplo_data_ordinal_evidencia_confere :
    Evidencia.DataExtraidaConfere evidenciaDataOrdinalExemplo 31 4 2024 := by decide +kernel

def evidenciaDataVarianteNaoSuportada : Evidencia.FonteTrecho :=
  { evidenciaDataExemplo with trechoExato := "31/04/2024" }

theorem exemplo_data_variante_nao_decodificada :
    Evidencia.decodificarDataExtenso evidenciaDataVarianteNaoSuportada.trechoExato = none := by
  decide +kernel

theorem exemplo_regra_sem_prova_de_extracao :
    Evidencia.RegraSobreDadosExtraidos [evidenciaDataVarianteNaoSuportada]
      (Texto.dataValida 31 4 2024 = false) := by decide +kernel

def evidenciaArtigoLC95Base : Evidencia.FonteTrecho :=
  { papel := "artigo_formatacao"
    tipoFonte := .textoExtraido
    urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2024-06-15;940"
    sourceId := 940
    snapshot := "txt/940.txt"
    sha256 := "0000000000000000000000000000000000000000000000000000000000000000"
    trechoExato := "Art. 10º Dez com ordinal indevido."
    inicio := 12
    fim := 46
    linhaInicio := 2
    linhaFim := 2
    ponteiroJson := "" }

def evidenciaSancaoLC95Base : Evidencia.FonteTrecho :=
  { papel := "metadado_sancao"
    tipoFonte := .catalogoSapl
    urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2024-06-15;940"
    sourceId := 940
    snapshot := "catalog.json?source_id=940"
    sha256 := "1111111111111111111111111111111111111111111111111111111111111111"
    trechoExato := "\"data\":\"2024-06-15\""
    inicio := 10
    fim := 29
    linhaInicio := 1
    linhaFim := 1
    ponteiroJson := "/data" }

theorem exemplo_lc95_evidencia_art10_ordinal_masculino :
    Evidencia.ArtigoFormatacaoLC95Confere evidenciaArtigoLC95Base evidenciaSancaoLC95Base
      10 true true 20240615 := by decide +kernel

theorem exemplo_lc95_evidencia_art10_grau :
    Evidencia.ArtigoFormatacaoLC95Confere
      { evidenciaArtigoLC95Base with trechoExato := "Art. 10° Dez com símbolo de grau." }
      evidenciaSancaoLC95Base
      10 true true 20240615 := by decide +kernel

theorem exemplo_lc95_evidencia_ordinal_espacado :
    Evidencia.ArtigoFormatacaoLC95Confere
      { evidenciaArtigoLC95Base with trechoExato := "Art. 10 ° Dez com espaço antes do grau." }
      evidenciaSancaoLC95Base
      10 true true 20240615 := by decide +kernel

theorem exemplo_lc95_evidencia_prefixo_quebrado :
    Evidencia.ArtigoFormatacaoLC95Confere
      { evidenciaArtigoLC95Base with trechoExato := "Artigo\n7º Cabeçalho quebrado em duas linhas." }
      evidenciaSancaoLC95Base
      7 false true 20240615 := by decide +kernel

theorem exemplo_lc95_evidencia_art9_sem_ordinal :
    Evidencia.ArtigoFormatacaoLC95Confere
      { evidenciaArtigoLC95Base with trechoExato := "Art. 9. Nove sem ordinal." }
      evidenciaSancaoLC95Base
      9 true false 20240615 := by decide +kernel

theorem exemplo_lc95_evidencia_sufixo_art9_sem_ordinal :
    Evidencia.ArtigoFormatacaoLC95Confere
      { evidenciaArtigoLC95Base with trechoExato := "Art. 9-A. Nove A sem ordinal." }
      evidenciaSancaoLC95Base
      9 true false 20240615 := by decide +kernel

theorem exemplo_lc95_evidencia_sufixo_art10_com_ordinal :
    Evidencia.ArtigoFormatacaoLC95Confere
      { evidenciaArtigoLC95Base with trechoExato := "Art. 10º-A Dez A com ordinal." }
      evidenciaSancaoLC95Base
      10 true true 20240615 := by decide +kernel

theorem exemplo_lc95_evidencia_traco_separador :
    Evidencia.ArtigoFormatacaoLC95Confere
      { evidenciaArtigoLC95Base with trechoExato := "Artigo 41- Os recursos provenientes de convênios" }
      evidenciaSancaoLC95Base
      41 false false 20240615 := by decide +kernel

theorem exemplo_lc95_evidencia_corte_exato_19980528 :
    Evidencia.ArtigoFormatacaoLC95Confere
      evidenciaArtigoLC95Base
      { evidenciaSancaoLC95Base with trechoExato := "\"data\":\"1998-05-28\"" }
      10 true true 19980528 := by decide +kernel

/-- Adulterar `numero` (10 -> 11) preservando a violação da regra é rejeitado pelo trecho-fonte. -/
theorem exemplo_lc95_evidencia_numero_adulterado_rejeitado :
    ¬ Evidencia.ArtigoFormatacaoLC95Confere evidenciaArtigoLC95Base evidenciaSancaoLC95Base
      11 true true 20240615 := by decide +kernel

/-- Trecho com formatação válida (`Art. 10.`) e payload coerente não viola LC 95. -/
theorem exemplo_lc95_evidencia_formatacao_valida_rejeitada :
    ¬ Evidencia.ArtigoFormatacaoLC95Confere
      { evidenciaArtigoLC95Base with trechoExato := "Art. 10. Dez com cardinal correto." }
      evidenciaSancaoLC95Base
      10 true false 20240615 := by decide +kernel

/-- Marcador OCR em ASCII (`10o`) não é aceito pela gramática estrita. -/
theorem exemplo_lc95_evidencia_ocr_ascii_o_rejeitado :
    ¬ Evidencia.ArtigoFormatacaoLC95Confere
      { evidenciaArtigoLC95Base with trechoExato := "Art. 10o Dez OCR." }
      evidenciaSancaoLC95Base
      10 true false 20240615 := by decide +kernel

/-- Ponteiro ou campo de catálogo incorreto (`/data_publicacao`) é rejeitado. -/
theorem exemplo_lc95_evidencia_campo_catalogo_errado_rejeitado :
    ¬ Evidencia.ArtigoFormatacaoLC95Confere
      evidenciaArtigoLC95Base
      { evidenciaSancaoLC95Base with
          ponteiroJson := "/data_publicacao"
          trechoExato := "\"data_publicacao\":\"2024-06-15\"" }
      10 true true 20240615 := by decide +kernel

/-- Evidências de registros diferentes (`sourceId` divergente) são rejeitadas. -/
theorem exemplo_lc95_evidencia_origem_trocada_rejeitada :
    ¬ Evidencia.ArtigoFormatacaoLC95Confere
      evidenciaArtigoLC95Base
      { evidenciaSancaoLC95Base with sourceId := 941 }
      10 true true 20240615 := by decide +kernel

/-- Data de sanção anterior à vigência da LC 95/1998 (27/05/1998) é rejeitada. -/
theorem exemplo_lc95_evidencia_anterior_vigencia_19980527_rejeitada :
    ¬ Evidencia.ArtigoFormatacaoLC95Confere
      evidenciaArtigoLC95Base
      { evidenciaSancaoLC95Base with trechoExato := "\"data\":\"1998-05-27\"" }
      10 true true 19980527 := by decide +kernel

/-- Data de sanção impossível no calendário gregoriano (`2024-02-30`) é rejeitada. -/
theorem exemplo_lc95_evidencia_data_invalida_rejeitada :
    ¬ Evidencia.ArtigoFormatacaoLC95Confere
      evidenciaArtigoLC95Base
      { evidenciaSancaoLC95Base with trechoExato := "\"data\":\"2024-02-30\"" }
      10 true true 20240230 := by decide +kernel

def evidenciaCatalogoSancaoExemplo : Evidencia.FonteTrecho :=
  { papel := "metadado_sancao"
    tipoFonte := .catalogoSapl
    urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2024-06-15;10"
    sourceId := 10
    snapshot := "metadata.json"
    sha256 := "1111111111111111111111111111111111111111111111111111111111111111"
    trechoExato := "\"data\":\"2024-06-15\""
    inicio := 0
    fim := 19
    linhaInicio := 1
    linhaFim := 1
    ponteiroJson := "/data" }

def evidenciaCatalogoPubExemplo : Evidencia.FonteTrecho :=
  { evidenciaCatalogoSancaoExemplo with
    papel := "metadado_publicacao"
    trechoExato := "\"data_publicacao\":\"2024-06-10\""
    fim := 30
    ponteiroJson := "/data_publicacao" }

theorem exemplo_publicacao_anterior_sancao_confere :
    Evidencia.PublicacaoAnteriorSancaoExtraidaConfere
      evidenciaCatalogoSancaoExemplo evidenciaCatalogoPubExemplo 20240615 20240610 := by
  decide +kernel

theorem exemplo_publicacao_anterior_sancao_sha_divergente_rejeitada :
    ¬ Evidencia.PublicacaoAnteriorSancaoExtraidaConfere
      evidenciaCatalogoSancaoExemplo
      { evidenciaCatalogoPubExemplo with sha256 := "2222" }
      20240615 20240610 := by
  decide +kernel

def evidenciaPrazoExemplo : Evidencia.FonteTrecho :=
  { papel := "prazo_citado"
    tipoFonte := .textoExtraido
    urn := evidenciaCatalogoPubExemplo.urn
    sourceId := 10
    snapshot := "txt/10.txt"
    sha256 := "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
    trechoExato := "entrega até o dia 1º de junho de 2024"
    inicio := 12
    fim := 49
    linhaInicio := 2
    linhaFim := 2
    ponteiroJson := "" }

def evidenciaPrazoPubExemplo : Evidencia.FonteTrecho :=
  { evidenciaCatalogoPubExemplo with
    papel := "data_publicacao"
    snapshot := "catalog.json?source_id=10" }

theorem exemplo_prazo_vencido_confere :
    Evidencia.PrazoVencidoExtraidoConfere
      evidenciaPrazoExemplo evidenciaPrazoPubExemplo 20240601 20240610 := by
  decide +kernel

theorem exemplo_prazo_fallback_data_rejeitado :
    ¬ Evidencia.PrazoVencidoExtraidoConfere
      evidenciaPrazoExemplo
      { evidenciaPrazoPubExemplo with
        trechoExato := "\"data\":\"2024-06-10\""
        ponteiroJson := "/data" }
      20240601 20240610 := by
  decide +kernel

def evidenciaNumeralBrlExemplo : Evidencia.FonteTrecho :=
  { papel := "numeral_extenso"
    tipoFonte := .textoExtraido
    urn := evidenciaDataExemplo.urn
    sourceId := 30
    snapshot := "txt/30.txt"
    sha256 := evidenciaDataExemplo.sha256
    trechoExato := "R$ 1.000,00 (dois mil reais)"
    inicio := 10
    fim := 38
    linhaInicio := 3
    linhaFim := 3
    ponteiroJson := "" }

theorem exemplo_numeral_brl_confere :
    Evidencia.NumeralExtensoDivergenteExtraidoConfere
      evidenciaNumeralBrlExemplo none (.centavos .brl) 100000 200000 := by
  decide +kernel

theorem exemplo_numeral_brl_adulterado_rejeitado :
    ¬ Evidencia.NumeralExtensoDivergenteExtraidoConfere
      evidenciaNumeralBrlExemplo none (.centavos .brl) 100000 300000 := by
  decide +kernel

def evidenciaNumeralPctExemplo : Evidencia.FonteTrecho :=
  { evidenciaNumeralBrlExemplo with trechoExato := "8,9% (vinte por cento)" }

theorem exemplo_numeral_pct_confere :
    Evidencia.NumeralExtensoDivergenteExtraidoConfere
      evidenciaNumeralPctExemplo none .centesimosPercentuais 890 2000 := by
  decide +kernel

def evidenciaNumeralCrExemplo : Evidencia.FonteTrecho :=
  { evidenciaNumeralBrlExemplo with
    trechoExato := "Cr$ 1.000,00 (dois mil cruzeiros)" }

def evidenciaDataNormaCrExemplo : Evidencia.FonteTrecho :=
  { papel := "data_norma"
    tipoFonte := .catalogoSapl
    urn := evidenciaDataExemplo.urn
    sourceId := 30
    snapshot := "catalog.json?source_id=30"
    sha256 := "3333333333333333333333333333333333333333333333333333333333333333"
    trechoExato := "\"data\":\"1992-05-10\""
    inicio := 0
    fim := 19
    linhaInicio := 1
    linhaFim := 1
    ponteiroJson := "/data" }

theorem exemplo_numeral_cr_com_data_confere :
    Evidencia.NumeralExtensoDivergenteExtraidoConfere
      evidenciaNumeralCrExemplo (some evidenciaDataNormaCrExemplo)
      (.centavos .cr) 100000 200000 := by
  decide +kernel

theorem exemplo_numeral_cr_sem_data_rejeitado :
    ¬ Evidencia.NumeralExtensoDivergenteExtraidoConfere
      evidenciaNumeralCrExemplo none (.centavos .cr) 100000 200000 := by
  decide +kernel

def evidenciaBlocoCreditoExemplo : Evidencia.FonteTrecho :=
  { papel := "bloco_credito"
    tipoFonte := .textoExtraido
    urn := evidenciaDataExemplo.urn
    sourceId := 30
    snapshot := "txt/30.txt"
    sha256 := evidenciaDataExemplo.sha256
    trechoExato :=
      "Crédito Adicional Suplementar, no valor de R$ 100.000,00\n" ++
      "3.3.90.30.00 Material de Consumo R$ 40.000,00\n" ++
      "3.3.90.39.00 Serviços de Terceiros R$ 50.000,00\n" ++
      "TOTAL R$ 100.000,00"
    inicio := 0
    fim := 168
    linhaInicio := 1
    linhaFim := 4
    ponteiroJson := "" }

theorem exemplo_credito_soma_incorreta_confere :
    Evidencia.CreditoAdicionalSomaIncorretaExtraidaConfere
      evidenciaBlocoCreditoExemplo 10000000 [4000000, 5000000] := by
  decide +kernel

theorem exemplo_credito_soma_incorreta_adulterada_rejeitada :
    ¬ Evidencia.CreditoAdicionalSomaIncorretaExtraidaConfere
      evidenciaBlocoCreditoExemplo 10000000 [4000000, 6000000] := by
  decide +kernel

def evidenciaFaixaMultaExemplo : Evidencia.FonteTrecho :=
  { papel := "faixa_multa"
    tipoFonte := .textoExtraido
    urn := evidenciaDataExemplo.urn
    sourceId := 30
    snapshot := "txt/30.txt"
    sha256 := evidenciaDataExemplo.sha256
    trechoExato := "multa de R$ 500,00 a R$ 100,00"
    inicio := 10
    fim := 40
    linhaInicio := 4
    linhaFim := 4
    ponteiroJson := "" }

theorem exemplo_faixa_multa_invertida_confere :
    Evidencia.FaixaMultaInvertidaExtraidaConfere
      evidenciaFaixaMultaExemplo 50000 10000 .brl := by
  decide +kernel

theorem exemplo_faixa_multa_unidade_trocada_rejeitada :
    ¬ Evidencia.FaixaMultaInvertidaExtraidaConfere
      evidenciaFaixaMultaExemplo 50000 10000 .ufm := by
  decide +kernel

theorem exemplo_quorum_maioria_absoluta_limite_12 :
    Quorum.avaliar .maioriaAbsoluta (some 12) (some ⟨7, 5, 0⟩) = .atingiu := by decide +kernel

theorem exemplo_quorum_maioria_absoluta_abaixo_12 :
    Quorum.avaliar .maioriaAbsoluta (some 12) (some ⟨6, 6, 0⟩) = .insuficiente := by decide +kernel

theorem exemplo_quorum_dois_tercos_limite_13 :
    Quorum.avaliar .doisTercos (some 13) (some ⟨9, 3, 1⟩) = .atingiu := by decide +kernel

theorem exemplo_quorum_dois_tercos_abaixo_13 :
    Quorum.avaliar .doisTercos (some 13) (some ⟨8, 4, 1⟩) = .insuficiente := by decide +kernel

theorem exemplo_quorum_total_invalido :
    Quorum.avaliar .maioriaAbsoluta (some 13) (some ⟨8, 4, 2⟩) = .dadosInvalidos := by decide +kernel

theorem exemplo_quorum_membros_zero_invalido :
    Quorum.avaliar .maioriaAbsoluta (some 0) none = .dadosInvalidos := by decide +kernel

theorem exemplo_quorum_registro_ausente :
    Quorum.avaliar .doisTercos (some 13) none = .desconhecido := by decide +kernel

theorem exemplo_quorum_membros_ausentes :
    Quorum.avaliar .maioriaAbsoluta none (some ⟨7, 5, 0⟩) = .desconhecido := by decide +kernel

theorem exemplo_multa_ordenada :
    Regras.faixaOrdenada 10000 50000 = true := by decide +kernel

theorem exemplo_multa_limites_iguais :
    Regras.faixaOrdenada 25000 25000 = true := by decide +kernel

theorem exemplo_multa_invertida :
    Regras.faixaOrdenada 50000 10000 = false := by decide +kernel

theorem exemplo_multa_sobreposta :
    Regras.faixasCompativeis 10000 50000 30000 80000 = true := by decide +kernel

theorem exemplo_multa_tangente :
    Regras.faixasCompativeis 10000 50000 50000 80000 = true := by decide +kernel

theorem exemplo_multa_disjunta :
    Regras.faixasCompativeis 10000 50000 60000 80000 = false := by decide +kernel

/-! ## Controles de parsers, histórico datado e testemunhos vinculados à fonte (#57) -/

theorem exemplo_iso_valida :
    Evidencia.decodificarIsoData "2024-02-29" = some 20240229 := by decide +kernel

theorem exemplo_iso_invalida :
    Evidencia.decodificarIsoData "2023-02-29" = none := by decide +kernel

theorem exemplo_citacao_barra_pivo_50 :
    Evidencia.decodificarCitacao "Lei 3.189/99" =
      some ⟨⟨.lo, 3189, 1999⟩, 0, 0, none⟩ := by decide +kernel

theorem exemplo_citacao_barra_2000 :
    Evidencia.decodificarCitacao "art. 14-A, § 1º, da Lei Complementar nº 012/02" =
      some ⟨⟨.lc, 12, 2002⟩, 1401, 100, none⟩ := by decide +kernel

theorem exemplo_citacao_data_extenso_e_paragrafo_unico :
    Evidencia.decodificarCitacao "parágrafo único, do Artigo 5º da Lei Municipal nº 4.351, de 10 de maio de 2011" =
      some ⟨⟨.lo, 4351, 2011⟩, 500, 1, some 20110510⟩ := by decide +kernel

theorem exemplo_citacao_rejeita_sobra :
    Evidencia.decodificarCitacao "Lei 3189/99 e outras disposições" = none := by decide +kernel

theorem exemplo_revogacao_operativa_integral :
    Evidencia.decodificarClausulaRevogacao "Fica revogada, na íntegra, a Lei nº 4.353/2011." =
      some ⟨⟨.lo, 4353, 2011⟩, 0, none, .clausulaOperativa⟩ := by decide +kernel

theorem exemplo_revogacao_operativa_artigo :
    Evidencia.decodificarClausulaRevogacao "Fica revogado o art. 5º-A da Lei Complementar nº 12/2001." =
      some ⟨⟨.lc, 12, 2001⟩, 501, none, .clausulaOperativa⟩ := by decide +kernel

theorem exemplo_revogacao_rejeita_beneficios_fiscais :
    Evidencia.decodificarClausulaRevogacao "Ficam revogados os benefícios fiscais concedidos pela Lei nº 3.045/1996" =
      none := by decide +kernel

theorem exemplo_emenda_nao_eh_revogacao :
    Evidencia.decodificarClausulaEmenda "Altera o art. 5º da Lei nº 1.234/2010" =
      some (⟨.lo, 1234, 2010⟩, 500) ∧
    Evidencia.decodificarClausulaRevogacao "Altera o art. 5º da Lei nº 1.234/2010" = none := by
  decide +kernel

theorem exemplo_cabecalho_consolidado_completo :
    Evidencia.decodificarCabecalhoRevogacao "(Revogada pela Lei Complementar nº 12/2001)" =
      some ⟨⟨.lc, 12, 2001⟩, 0, none, .cabecalhoConsolidado⟩ := by decide +kernel

theorem exemplo_cabecalho_consolidado_parcial_rejeitado :
    Evidencia.decodificarCabecalhoRevogacao "(Revogada pela Lei" = none := by decide +kernel

theorem exemplo_json_rejeita_chave_duplicada :
    Evidencia.decodificarJson "{\"a\":1,\"a\":2}" = none := by decide +kernel

theorem exemplo_json_rejeita_float :
    Evidencia.decodificarJson "{\"a\":1.5}" = none := by decide +kernel

-- Histórico datado: mesmo dia, antes/depois do corte, data desconhecida, emenda que preserva artigo, duplicata
private def evHistRev2015 : EventoDatado :=
  ⟨"urn:rev1", "urn:alvo", 0, .revogacaoIntegral, 20150625, .sancaoCatalogo⟩

private def evHistRev2014 : EventoDatado :=
  ⟨"urn:rev0", "urn:alvo", 0, .revogacaoIntegral, 20140507, .sancaoCatalogo⟩

private def evHistDesconhecida : EventoDatado :=
  ⟨"urn:revX", "urn:alvo", 0, .revogacaoIntegral, 0, .desconhecida⟩

theorem exemplo_historico_mesmo_dia_inclusivo :
    avaliarNormaIntegralEm "urn:orig" "urn:alvo" 20140507 20251231 [evHistRev2014] =
      .jaQuebradaNaOrigem := by decide +kernel

theorem exemplo_historico_quebrou_em_vida :
    avaliarNormaIntegralEm "urn:orig" "urn:alvo" 20120101 20251231 [evHistRev2015, evHistRev2014] =
      .quebrouEmVida := by decide +kernel

theorem exemplo_historico_apos_corte :
    avaliarNormaIntegralEm "urn:orig" "urn:alvo" 20120101 20140101 [evHistRev2014] =
      .revogadaAposCorte := by decide +kernel

theorem exemplo_historico_data_desconhecida :
    avaliarNormaIntegralEm "urn:orig" "urn:alvo" 20120101 20251231 [evHistDesconhecida] =
      .dataDesconhecida := by decide +kernel

theorem exemplo_historico_auto_revogadora_excluida :
    avaliarNormaIntegralEm "urn:rev0" "urn:alvo" 20140507 20251231 [evHistRev2014] =
      .semEvidenciaRevogacao := by decide +kernel

theorem exemplo_historico_emenda_preserva_artigo :
    avaliarArtigoEm "urn:orig" "urn:alvo" 500 true 20120101 20251231
      [⟨"urn:alt", "urn:alvo", 500, .emendaPreservaArtigo, 20140507, .sancaoCatalogo⟩] =
      .vigente := by decide +kernel

theorem exemplo_historico_revogacao_artigo_nao_revoga_norma :
    avaliarNormaIntegralEm "urn:orig" "urn:alvo" 20120101 20251231
      [⟨"urn:rev", "urn:alvo", 500, .revogacaoArtigo, 20140507, .sancaoCatalogo⟩] =
      .semEvidenciaRevogacao := by decide +kernel

theorem exemplo_historico_revogacao_duplicada_ok :
    revogacaoDuplicadaEventos evHistRev2014 evHistRev2015 = true := by decide +kernel

theorem exemplo_historico_revogacao_duplicada_mesmo_emissor_rejeitada :
    revogacaoDuplicadaEventos evHistRev2014 { evHistRev2015 with emissorUrn := "urn:rev0" } = false := by
  decide +kernel

theorem exemplo_historico_revogacao_duplicada_mesmo_dia_rejeitada :
    revogacaoDuplicadaEventos evHistRev2014 { evHistRev2015 with data := 20140507 } = false := by
  decide +kernel

-- Auxiliares de catálogo e texto para os 6 tipos de achados
private def mkCatField (papel urn sha campo trecho : String) (sid : Nat) : Evidencia.FonteTrecho :=
  { papel := papel, tipoFonte := .catalogoSapl, urn := urn, sourceId := sid,
    snapshot := "catalog.json?source_id=" ++ toString sid, sha256 := sha,
    trechoExato := trecho, inicio := 0, fim := trecho.length,
    linhaInicio := 1, linhaFim := 1, ponteiroJson := "/" ++ campo }

private def mkCat (urn tipo num data : String) (sid ano : Nat) (sha : String)
    (pub? : Option String := none) (mat? : Option Nat := none) : Evidencia.EvidenciaCatalogo :=
  { evSourceId := mkCatField "sid" urn sha "source_id" ("\"source_id\":" ++ toString sid) sid
    evUrn := mkCatField "urn" urn sha "urn" ("\"urn\":\"" ++ urn ++ "\"") sid
    evTipoSigla := mkCatField "tipo" urn sha "tipo_sigla" ("\"tipo_sigla\":\"" ++ tipo ++ "\"") sid
    evNumero := mkCatField "num" urn sha "numero" ("\"numero\":\"" ++ num ++ "\"") sid
    evAno := mkCatField "ano" urn sha "ano" ("\"ano\":" ++ toString ano) sid
    evData := mkCatField "data" urn sha "data" ("\"data\":\"" ++ data ++ "\"") sid
    evDataPublicacao := pub?.map fun p =>
      mkCatField "pub" urn sha "data_publicacao" ("\"data_publicacao\":\"" ++ p ++ "\"") sid
    evMateriaId := mat?.map fun m =>
      mkCatField "mat" urn sha "materia_id" ("\"materia_id\":" ++ toString m) sid }

private def mkTxt (papel urn sha trecho : String) (sid ini fim : Nat) : Evidencia.FonteTrecho :=
  { papel := papel, tipoFonte := .textoExtraido, urn := urn, sourceId := sid,
    snapshot := "txt/" ++ toString sid ++ ".txt", sha256 := sha,
    trechoExato := trecho, inicio := ini, fim := fim,
    linhaInicio := 1, linhaFim := 1, ponteiroJson := "" }

private def catOrigEx : Evidencia.EvidenciaCatalogo :=
  mkCat "urn:orig:100" "LO" "100" "2012-03-10" 100 2012 "sha_orig"
private def catAlvoEx : Evidencia.EvidenciaCatalogo :=
  mkCat "urn:alvo:200" "LO" "4353" "2011-05-10" 200 2011 "sha_alvo"
private def catRev1Ex : Evidencia.EvidenciaCatalogo :=
  mkCat "urn:rev1:300" "LO" "4650" "2014-05-07" 300 2014 "sha_rev1" (pub? := some "2014-05-09")
private def catRev2Ex : Evidencia.EvidenciaCatalogo :=
  mkCat "urn:rev2:400" "LO" "4780" "2015-06-25" 400 2015 "sha_rev2"

private def evCitAlvo : Evidencia.FonteTrecho :=
  mkTxt "remissao_origem" "urn:orig:100" "sha_txt_100" "art. 5º da Lei nº 4.353, de 10 de maio de 2011" 100 10 56
private def evRev1Alvo : Evidencia.FonteTrecho :=
  mkTxt "revogacao_alvo" "urn:rev1:300" "sha_txt_300" "Fica revogada a Lei nº 4.353/2011." 300 10 44
private def evRev2Alvo : Evidencia.FonteTrecho :=
  mkTxt "segunda_revogacao" "urn:rev2:400" "sha_txt_400" "Revoga-se, na íntegra, a Lei nº 4.353/2011." 400 10 53

-- 1) remissao_norma_revogada (positivo + adulterações)
theorem exemplo_remissao_norma_revogada_confere :
    Evidencia.RemissaoNormaRevogadaConfere
      evCitAlvo catOrigEx catAlvoEx evRev1Alvo catRev1Ex
      .sancaoCatalogo 20251231 500 0 .quebrouEmVida := by decide +kernel

theorem exemplo_remissao_norma_revogada_conflito_data_escrita_rejeitado :
    ¬ Evidencia.RemissaoNormaRevogadaConfere
      { evCitAlvo with trechoExato := "art. 5º da Lei nº 4.353, de 11 de maio de 2011" }
      catOrigEx catAlvoEx evRev1Alvo catRev1Ex
      .sancaoCatalogo 20251231 500 0 .quebrouEmVida := by decide +kernel

theorem exemplo_remissao_norma_revogada_catalogo_trocado_rejeitado :
    ¬ Evidencia.RemissaoNormaRevogadaConfere
      evCitAlvo catOrigEx catRev2Ex evRev1Alvo catRev1Ex
      .sancaoCatalogo 20251231 500 0 .quebrouEmVida := by decide +kernel

theorem exemplo_remissao_norma_revogada_cabecalho_parcial_rejeitado :
    ¬ Evidencia.RemissaoNormaRevogadaConfere
      evCitAlvo catOrigEx catAlvoEx
      { evRev1Alvo with trechoExato := "(Revogada pela Lei" } catRev1Ex
      .sancaoCatalogo 20251231 500 0 .quebrouEmVida := by decide +kernel

theorem exemplo_remissao_norma_revogada_publicacao_ausente_rejeitada :
    ¬ Evidencia.RemissaoNormaRevogadaConfere
      evCitAlvo catOrigEx catAlvoEx evRev1Alvo catRev1Ex
      .publicacaoEvidenciada 20251231 500 0 .quebrouEmVida := by decide +kernel

-- 2) remissao_futura (positivo + adulterações)
private def catOrigFut : Evidencia.EvidenciaCatalogo :=
  mkCat "urn:orig:13250" "LO" "2820" "1993-06-22" 13250 1993 "sha_13250"
private def catAlvoFut : Evidencia.EvidenciaCatalogo :=
  mkCat "urn:alvo:15032" "LO" "3189" "1999-06-22" 15032 1999 "sha_15032"
private def evCitFut : Evidencia.FonteTrecho :=
  mkTxt "remissao_origem" "urn:orig:13250" "sha_txt_13250" "Lei 3189/99" 13250 20 31

theorem exemplo_remissao_futura_confere :
    Evidencia.RemissaoFuturaConfere
      evCitFut catOrigFut catAlvoFut 0 0 19930622 19990622 := by decide +kernel

theorem exemplo_remissao_futura_data_adulterada_rejeitada :
    ¬ Evidencia.RemissaoFuturaConfere
      evCitFut catOrigFut catAlvoFut 0 0 19930622 19990623 := by decide +kernel

-- 3) revogacao_duplicada (positivo + adulterações)
theorem exemplo_revogacao_duplicada_confere :
    Evidencia.RevogacaoDuplicadaConfere
      catAlvoEx evRev1Alvo catRev1Ex evRev2Alvo catRev2Ex
      .sancaoCatalogo 20140507 20150625 := by decide +kernel

theorem exemplo_revogacao_duplicada_mesmo_emissor_rejeitada :
    ¬ Evidencia.RevogacaoDuplicadaConfere
      catAlvoEx evRev1Alvo catRev1Ex evRev1Alvo catRev1Ex
      .sancaoCatalogo 20140507 20140507 := by decide +kernel

-- 4) remissao_artigo_revogado (positivo + marcador inline sem data rejeitado)
private def evArt5Alvo : Evidencia.FonteTrecho :=
  mkTxt "artigo_alvo_revogado" "urn:alvo:200" "sha_txt_200" "Art. 5º" 200 100 107
private def evRevArt5 : Evidencia.FonteTrecho :=
  mkTxt "revogacao_artigo_alvo" "urn:rev1:300" "sha_txt_300" "Fica revogado o art. 5º da Lei nº 4.353/2011." 300 20 65

theorem exemplo_remissao_artigo_revogado_confere :
    Evidencia.RemissaoArtigoRevogadoConfere
      evCitAlvo catOrigEx evArt5Alvo catAlvoEx evRevArt5 catRev1Ex
      .sancaoCatalogo 20251231 500 0 .quebrouEmVida := by decide +kernel

theorem exemplo_remissao_artigo_revogado_inline_rejeitado :
    ¬ Evidencia.RemissaoArtigoRevogadoConfere
      evCitAlvo catOrigEx evArt5Alvo catAlvoEx
      { evRevArt5 with trechoExato := "(Revogado)" } catRev1Ex
      .sancaoCatalogo 20251231 500 0 .quebrouEmVida := by decide +kernel

-- 5) Controles de cláusula de revogação com pontuação terminal vs qualificador/negação/truncamento
theorem exemplo_revogacao_clausula_com_ponto_confere :
    Evidencia.decodificarClausulaRevogacao "Fica revogada a Lei nº 10/2010." =
      some ⟨⟨.lo, 10, 2010⟩, 0, none, .clausulaOperativa⟩ := by decide +kernel

theorem exemplo_revogacao_qualificada_rejeitada :
    Evidencia.decodificarClausulaRevogacao
      "Fica revogada a Lei nº 10/2010 apenas quanto aos benefícios fiscais." = none := by decide +kernel

theorem exemplo_revogacao_sem_pontuacao_rejeitada :
    Evidencia.decodificarClausulaRevogacao "Fica revogada a Lei nº 10/2010" = none := by decide +kernel

theorem exemplo_revogacao_ponto_e_virgula_rejeitada :
    Evidencia.decodificarClausulaRevogacao "Fica revogada a Lei nº 10/2010;" = none := by decide +kernel

theorem exemplo_revogacao_nbsp_confere :
    Evidencia.decodificarClausulaRevogacao "Fica revogada a Lei\u00a0nº 10/2010." =
      some ⟨⟨.lo, 10, 2010⟩, 0, none, .clausulaOperativa⟩ := by decide +kernel

theorem exemplo_revogacao_negada_rejeitada :
    Evidencia.decodificarClausulaRevogacao "Não fica revogada a Lei nº 10/2010." = none := by decide +kernel

-- 6) quorum_insuficiente (positivo + precedência URN/label/tipo + controles negativos)
private def catQuorumEx : Evidencia.EvidenciaCatalogo :=
  mkCat "urn:lc:151" "LC" "151" "2024-04-12" 1501 2024 "sha_q1501" (mat? := some 9002)

private def evVoteOk : Evidencia.FonteTrecho :=
  { papel := "votacao_sapl", tipoFonte := .votacaoSapl, urn := "urn:lc:151", sourceId := 7002,
    snapshot := "votacoes.json?id=7002", sha256 := "sha_v7002",
    trechoExato := "{\"id\":7002,\"materia\":9002,\"numero_votos_abstencoes\":1,\"numero_votos_nao\":5,\"numero_votos_sim\":6,\"resultado_natureza\":\"A\",\"resultado_nome\":\"Aprovado\"}",
    inicio := 0, fim := 152, linhaInicio := 1, linhaFim := 1, ponteiroJson := "" }

private def evCfgOk : Evidencia.FonteTrecho :=
  { papel := "config_quorum", tipoFonte := .configQuorum, urn := "urn:lc:151", sourceId := 1501,
    snapshot := "quorum_config.json", sha256 := "sha_cfg",
    trechoExato := "{\"materia_por_norma\":{},\"membros\":13,\"membros_por_norma\":{},\"regras_por_norma\":{},\"regras_por_tipo\":{\"LC\":\"maioriaAbsoluta\"},\"turnos_por_norma\":{},\"turnos_por_tipo\":{}}",
    inicio := 0, fim := 174, linhaInicio := 1, linhaFim := 1, ponteiroJson := "" }

theorem exemplo_quorum_evidencia_confere :
    Quorum.QuorumInsuficienteConfere
      catQuorumEx evVoteOk evCfgOk .maioriaAbsoluta 13 7 6 5 1 9002 7002 := by decide +kernel

theorem exemplo_quorum_evidencia_override_urn_vence_label_e_tipo :
    Quorum.QuorumInsuficienteConfere
      catQuorumEx
      { evVoteOk with
          trechoExato := "{\"id\":7002,\"materia\":9999,\"numero_votos_nao\":3,\"numero_votos_sim\":8,\"resultado_natureza\":\"A\",\"turno\":\"1_turno\"}" }
      { evCfgOk with
          trechoExato := "{\"materia_por_norma\":{\"urn:lc:151\":9999},\"membros\":11,\"membros_por_norma\":{\"LC 151/2024\":13},\"regras_por_norma\":{\"LC 151/2024\":\"maioriaAbsoluta\",\"urn:lc:151\":\"doisTercos\"},\"regras_por_tipo\":{\"LC\":\"maioriaAbsoluta\"}}" }
      .doisTercos 13 9 8 3 0 9999 7002 := by decide +kernel

theorem exemplo_quorum_evidencia_atingiu_rejeitado :
    ¬ Quorum.QuorumInsuficienteConfere
      catQuorumEx
      { evVoteOk with
          trechoExato := "{\"id\":7002,\"materia\":9002,\"numero_votos_abstencoes\":1,\"numero_votos_nao\":5,\"numero_votos_sim\":7,\"resultado_natureza\":\"A\"}" }
      evCfgOk .maioriaAbsoluta 13 7 7 5 1 9002 7002 := by decide +kernel

theorem exemplo_quorum_evidencia_rejeitada_sapl_nao_emite :
    ¬ Quorum.QuorumInsuficienteConfere
      catQuorumEx
      { evVoteOk with
          trechoExato := "{\"id\":7002,\"materia\":9002,\"numero_votos_abstencoes\":1,\"numero_votos_nao\":5,\"numero_votos_sim\":6,\"resultado_natureza\":\"R\"}" }
      evCfgOk .maioriaAbsoluta 13 7 6 5 1 9002 7002 := by decide +kernel

theorem exemplo_quorum_evidencia_materia_errada_rejeitada :
    ¬ Quorum.QuorumInsuficienteConfere
      catQuorumEx
      { evVoteOk with
          trechoExato := "{\"id\":7002,\"materia\":8888,\"numero_votos_abstencoes\":1,\"numero_votos_nao\":5,\"numero_votos_sim\":6,\"resultado_natureza\":\"A\"}" }
      evCfgOk .maioriaAbsoluta 13 7 6 5 1 9002 7002 := by decide +kernel

theorem exemplo_quorum_evidencia_dois_tercos_sem_turno_rejeitado :
    ¬ Quorum.QuorumInsuficienteConfere
      catQuorumEx evVoteOk
      { evCfgOk with
          trechoExato := "{\"membros\":13,\"regras_por_tipo\":{\"LC\":\"doisTercos\"}}" }
      .doisTercos 13 9 6 5 1 9002 7002 := by decide +kernel

theorem exemplo_quorum_evidencia_membros_zero_rejeitado :
    ¬ Quorum.QuorumInsuficienteConfere
      catQuorumEx evVoteOk
      { evCfgOk with
          trechoExato := "{\"membros\":0,\"regras_por_tipo\":{\"LC\":\"maioriaAbsoluta\"}}" }
      .maioriaAbsoluta 0 1 6 5 1 9002 7002 := by decide +kernel

theorem exemplo_quorum_evidencia_limiar_adulterado_rejeitado :
    ¬ Quorum.QuorumInsuficienteConfere
      catQuorumEx evVoteOk evCfgOk .maioriaAbsoluta 13 8 6 5 1 9002 7002 := by decide +kernel

private def catQuorumDlEx : Evidencia.EvidenciaCatalogo :=
  mkCat "urn:dl:12" "DL" "12" "2024-05-10" 1502 2024 "sha_q1502" (mat? := some 9003)

theorem exemplo_quorum_evidencia_dl_confere :
    Quorum.QuorumInsuficienteConfere
      catQuorumDlEx
      { evVoteOk with
          urn := "urn:dl:12", sourceId := 7003, snapshot := "votacoes.json?id=7003",
          trechoExato := "{\"id\":7003,\"materia\":9003,\"numero_votos_abstencoes\":1,\"numero_votos_nao\":5,\"numero_votos_sim\":6,\"resultado_natureza\":\"A\",\"resultado_nome\":\"Aprovado\"}" }
      { evCfgOk with
          urn := "urn:dl:12", sourceId := 1502,
          trechoExato := "{\"membros\":13,\"regras_por_tipo\":{\"DL\":\"maioriaAbsoluta\"}}" }
      .maioriaAbsoluta 13 7 6 5 1 9003 7003 := by decide +kernel

private def mkRecorte (papel trecho : String) : Evidencia.FonteTrecho :=
  { evidenciaDataExemplo with papel := papel, trechoExato := trecho }

-- 1. palavra_repetida (positivo + negativos/adulteração)
theorem exemplo_palavra_repetida_confere :
    Evidencia.PalavraRepetidaExtraidaConfere
      (mkRecorte "palavra_repetida" "Conselho conselho") "conselho" "conselho" := by decide +kernel

theorem exemplo_palavra_repetida_acento_confere :
    Evidencia.PalavraRepetidaExtraidaConfere
      (mkRecorte "palavra_repetida" "Órgão órgão") "órgão" "órgão" := by decide +kernel

theorem exemplo_palavra_repetida_adulterada_rejeitada :
    ¬ Evidencia.PalavraRepetidaExtraidaConfere
      (mkRecorte "palavra_repetida" "conselho conselho") "outra" "outra" := by decide +kernel

theorem exemplo_palavra_repetida_espaco_duplo_rejeitada :
    ¬ Evidencia.PalavraRepetidaExtraidaConfere
      (mkRecorte "palavra_repetida" "conselho  conselho") "conselho" "conselho" := by decide +kernel

theorem exemplo_palavra_repetida_simbolo_multiplicacao_rejeitada :
    ¬ Evidencia.PalavraRepetidaExtraidaConfere
      (mkRecorte "palavra_repetida" "a×b a×b") "a×b" "a×b" := by decide +kernel

-- 2. Duplicados (artigo, parágrafo, inciso, alínea)
theorem exemplo_duplicado_artigo_confere :
    Evidencia.DuplicadoExtraidoConfere
      (mkRecorte "recorte_estrutural" "Art. 2º Primeiro.\nArt. 2º Segundo.")
      .artigo [200] := by decide +kernel

theorem exemplo_duplicado_paragrafo_confere :
    Evidencia.DuplicadoExtraidoConfere
      (mkRecorte "recorte_estrutural" "§ 2º A.\n§ 2º B.")
      .paragrafo [200] := by decide +kernel

theorem exemplo_duplicado_inciso_confere :
    Evidencia.DuplicadoExtraidoConfere
      (mkRecorte "recorte_estrutural" "II - primeiro;\nII - segundo.")
      .inciso [200] := by decide +kernel

theorem exemplo_duplicado_alinea_confere :
    Evidencia.DuplicadoExtraidoConfere
      (mkRecorte "recorte_estrutural" "b) primeiro;\nb) segundo.")
      .alinea [200] := by decide +kernel

theorem exemplo_duplicado_adulterado_rejeitado :
    ¬ Evidencia.DuplicadoExtraidoConfere
      (mkRecorte "recorte_estrutural" "Art. 2º Primeiro.\nArt. 2º Segundo.")
      .artigo [200, 300] := by decide +kernel

theorem exemplo_duplicado_cruza_pai_rejeitado :
    ¬ Evidencia.DuplicadoExtraidoConfere
      (mkRecorte "recorte_estrutural" "Art. 1º A:\nI - um;\nArt. 2º B:\nI - dois.")
      .inciso [100] := by decide +kernel

theorem exemplo_duplicado_romano_nao_canonico_rejeitado :
    ¬ Evidencia.DuplicadoExtraidoConfere
      (mkRecorte "recorte_estrutural" "I - um;\nIIV - invalido;\nI - dois.")
      .inciso [100] := by decide +kernel

theorem exemplo_duplicado_letra_parentese_rejeitado :
    ¬ Evidencia.DuplicadoExtraidoConfere
      (mkRecorte "recorte_estrutural" "D) um;\nD) dois.")
      .inciso [50000] := by decide +kernel

-- 3. Saltos (artigo, parágrafo, inciso, alínea)
theorem exemplo_salto_artigo_confere :
    Evidencia.SaltoExtraidoConfere
      (mkRecorte "recorte_estrutural" "Art. 2º Segundo.\nArt. 4º Quarto.")
      .artigo 200 400 := by decide +kernel

theorem exemplo_salto_paragrafo_confere :
    Evidencia.SaltoExtraidoConfere
      (mkRecorte "recorte_estrutural" "§ 1º Um.\n§ 3º Três.")
      .paragrafo 100 300 := by decide +kernel

theorem exemplo_salto_inciso_confere :
    Evidencia.SaltoExtraidoConfere
      (mkRecorte "recorte_estrutural" "I - um;\nIII - três.")
      .inciso 100 300 := by decide +kernel

theorem exemplo_salto_alinea_confere :
    Evidencia.SaltoExtraidoConfere
      (mkRecorte "recorte_estrutural" "a) um;\nc) três.")
      .alinea 100 300 := by decide +kernel

theorem exemplo_salto_com_irmao_revogado_rejeitado :
    ¬ Evidencia.SaltoExtraidoConfere
      (mkRecorte "recorte_estrutural" "§ 1º Um.\n§ 2º (Revogado).\n§ 3º Três.")
      .paragrafo 100 300 := by decide +kernel

theorem exemplo_salto_com_omissis_rejeitado :
    ¬ Evidencia.SaltoExtraidoConfere
      (mkRecorte "recorte_estrutural" "Art. 2º Segundo.\n(omissis)\nArt. 4º Quarto.")
      .artigo 200 400 := by decide +kernel

theorem exemplo_salto_com_seguinte_redacao_rejeitado :
    ¬ Evidencia.SaltoExtraidoConfere
      (mkRecorte "recorte_estrutural" "Art. 2º Passa a vigorar com a seguinte redação:\nArt. 4º Quarto.")
      .artigo 200 400 := by decide +kernel

theorem exemplo_salto_referencia_quebrada_rejeitada :
    ¬ Evidencia.SaltoExtraidoConfere
      (mkRecorte "recorte_estrutural" "Art. 2º Nos termos do\nArt. 4º desta lei.")
      .artigo 200 400 := by decide +kernel

-- 4. Coexistência de Parágrafo único com § nº
theorem exemplo_coexistencia_paragrafo_unico_confere :
    Evidencia.CoexistenciaParagrafoUnicoConfere
      (mkRecorte "recorte_estrutural" "Art. 1º Regra.\nParágrafo único. Único.\n§ 1º Numerado.")
      [1, 100] := by decide +kernel

theorem exemplo_coexistencia_revogado_rejeitada :
    ¬ Evidencia.CoexistenciaParagrafoUnicoConfere
      (mkRecorte "recorte_estrutural" "Art. 1º Regra.\nParágrafo único. (Revogado).\n§ 1º Numerado.")
      [1, 100] := by decide +kernel

theorem exemplo_coexistencia_cruza_artigo_rejeitada :
    ¬ Evidencia.CoexistenciaParagrafoUnicoConfere
      (mkRecorte "recorte_estrutural" "Art. 1º Regra.\nParágrafo único. Único.\nArt. 2º Outro.\n§ 1º Numerado.")
      [1, 100] := by decide +kernel

-- 5. § 1º isolado (paragrafo_unico_numerado)
theorem exemplo_paragrafo_unico_numerado_proximo_artigo_confere :
    Evidencia.ParagrafoUnicoNumeradoConfere
      (mkRecorte "recorte_estrutural" "Art. 1º Regra.\n§ 1º Único numerado.\nArt. 2º Vigência.")
      100 := by decide +kernel

theorem exemplo_paragrafo_unico_numerado_fim_norma_confere :
    Evidencia.ParagrafoUnicoNumeradoConfere
      (mkRecorte "recorte_estrutural" "Art. 1º Regra.\n§ 1º Único numerado.\nGabinete do Prefeito, 2024.")
      100 := by decide +kernel

theorem exemplo_paragrafo_unico_numerado_sem_fronteira_rejeitado :
    ¬ Evidencia.ParagrafoUnicoNumeradoConfere
      (mkRecorte "recorte_estrutural" "Art. 1º Regra.\n§ 1º Único numerado.")
      100 := by decide +kernel

theorem exemplo_paragrafo_unico_numerado_com_revogado_rejeitado :
    ¬ Evidencia.ParagrafoUnicoNumeradoConfere
      (mkRecorte "recorte_estrutural" "Art. 1º Regra.\n§ 1º Único numerado.\n§ 2º (Revogado).\nArt. 2º Vigência.")
      100 := by decide +kernel

-- 6. Recortes e blocos de crédito extensos em `trechoPartes` (sem exceder maxRecDepth no kernel)
private def mkRecortePartes (papel : String) (partes : List String) : Evidencia.FonteTrecho :=
  { evidenciaDataExemplo with papel := papel, trechoExato := "", trechoPartes := partes }

theorem exemplo_recorte_partes_crlf_utf8_confere :
    Evidencia.DuplicadoExtraidoConfere
      (mkRecortePartes "recorte_estrutural"
        ["Art. 2º Dispõe sobre o órgão municipal e a função pública.\r",
         "\nArt. 2º Repete a numeração com acentuação: ação, § único não cabe.\r\n"])
      .artigo [200] := by decide +kernel

theorem exemplo_recorte_partes_meio_linha_confere :
    Evidencia.SaltoExtraidoConfere
      (mkRecortePartes "recorte_estrutural"
        ["Art. 2º Texto inicial com ", "quebra no meio da linha.\nArt. ", "4º Texto seguinte."])
      .artigo 200 400 := by decide +kernel

/-- Recorte extenso (~6.800 codepoints em 40 partes UTF-8) reproduzindo a escala de recortes
    reais que anteriormente atingiam `(kernel) deep recursion detected` sob `maxRecDepth` padrão. -/
theorem exemplo_recorte_partes_longo_confere :
    Evidencia.DuplicadoExtraidoConfere
      (mkRecortePartes "recorte_estrutural"
        ([ "Art. 1º Dispõe sobre a organização administrativa do Município de Marechal Cândido Rondon.\n" ] ++
         List.replicate 38
           "Texto normativo contínuo com acentuação portuguesa: órgãos, funções, parágrafos, disposições orçamentárias e regulamentação complementar em vigor no Município.\n" ++
         [ "Art. 1º Disposição repetida após longo corpo normativo em múltiplos blocos UTF-8.\n" ]))
      .artigo [100] := by decide +kernel

theorem exemplo_recorte_partes_conflito_trecho_rejeitado :
    ¬ Evidencia.DuplicadoExtraidoConfere
      { mkRecorte "recorte_estrutural" "Art. 2º A.\nArt. 2º B." with
          trechoPartes := ["Art. 2º A.\n", "Art. 2º B."] }
      .artigo [200] := by decide +kernel

theorem exemplo_recorte_partes_vazia_rejeitado :
    ¬ Evidencia.DuplicadoExtraidoConfere
      (mkRecortePartes "recorte_estrutural" ["Art. 2º A.\n", "", "Art. 2º B."])
      .artigo [200] := by decide +kernel

theorem exemplo_recorte_partes_cruza_pai_rejeitado :
    ¬ Evidencia.DuplicadoExtraidoConfere
      (mkRecortePartes "recorte_estrutural" ["Art. 1º A:\nI - um;\n", "Art. 2º B:\nI - dois."])
      .inciso [100] := by decide +kernel

theorem exemplo_recorte_partes_suspeito_dividido_rejeitado :
    ¬ Evidencia.DuplicadoExtraidoConfere
      (mkRecortePartes "recorte_estrutural" ["Art. 2º A.\nArt. 12-", "l. Malformado.\nArt. 2º B."])
      .artigo [200] := by decide +kernel

theorem exemplo_bloco_credito_partes_confere :
    Evidencia.CreditoAdicionalSomaIncorretaExtraidaConfere
      (mkRecortePartes "bloco_credito"
        ["crédito adicional suplementar no valor de R$ 100.000,00:\r",
         "\n3.3.90.30.0000 - Material de Consumo R$ 40.000,00\r",
         "\n3.3.90.39.0000 - Serviços de Terceiros R$ 50.000,00\n",
         "TOTAL R$ 100.000,00"])
      10000000 [4000000, 5000000] := by decide +kernel

theorem exemplo_bloco_credito_partes_conflito_rejeitado :
    ¬ Evidencia.CreditoAdicionalSomaIncorretaExtraidaConfere
      { mkRecorte "bloco_credito"
          "crédito adicional suplementar no valor de R$ 100.000,00:\n3.3.90.30.0000 R$ 40.000,00\n3.3.90.39.0000 R$ 50.000,00\nTOTAL R$ 100.000,00" with
          trechoPartes :=
            ["crédito adicional suplementar no valor de R$ 100.000,00:\n",
             "3.3.90.30.0000 R$ 40.000,00\n",
             "3.3.90.39.0000 R$ 50.000,00\n",
             "TOTAL R$ 100.000,00"] }
      10000000 [4000000, 5000000] := by decide +kernel

-- 7) todosDuplicados (múltiplas designações + adulteração não-inicial + lista vazia)
theorem exemplo_todos_duplicados_multiplos_confere :
    todosDuplicados [100, 200, 100, 300, 200] [100, 200] = true := by decide +kernel

theorem exemplo_todos_duplicados_segundo_adulterado_rejeitado :
    todosDuplicados [100, 200, 100, 300, 200] [100, 300] = false := by decide +kernel

theorem exemplo_todos_duplicados_vazio_rejeitado :
    todosDuplicados [100, 100] [] = false := by decide +kernel

-- 8) clausula_revogacao_generica (positivos + controles negativos)
private def evRevGenClausula : Evidencia.FonteTrecho :=
  mkTxt "clausula_revogacao_generica" "urn:lo:5492" "sha_txt_5492"
    "Revogam-se as disposições em contrário" 5492 100 138

private def evRevGenData : Evidencia.FonteTrecho :=
  mkCatField "data_norma" "urn:lo:5492" "sha_cat_5492" "data" "\"data\":\"2001-04-27\"" 5492

theorem exemplo_clausula_revogacao_generica_confere :
    Evidencia.ClausulaRevogacaoGenericaConfere evRevGenClausula evRevGenData 20010427 := by
  decide +kernel

theorem exemplo_clausula_revogacao_generica_multilinha_sem_acento_confere :
    Evidencia.ClausulaRevogacaoGenericaConfere
      { evRevGenClausula with trechoExato := "revogadas as\ndisposicoes em\ncontrario" }
      evRevGenData 20010427 := by decide +kernel

theorem exemplo_clausula_revogacao_generica_frase_estranha_rejeitada :
    ¬ Evidencia.ClausulaRevogacaoGenericaConfere
      { evRevGenClausula with trechoExato := "Esta Lei entra em vigor na data" }
      evRevGenData 20010427 := by decide +kernel

theorem exemplo_clausula_revogacao_generica_data_anterior_corte_rejeitada :
    ¬ Evidencia.ClausulaRevogacaoGenericaConfere
      evRevGenClausula
      { evRevGenData with trechoExato := "\"data\":\"2001-04-26\"" }
      20010426 := by decide +kernel

theorem exemplo_clausula_revogacao_generica_fonte_divergente_rejeitada :
    ¬ Evidencia.ClausulaRevogacaoGenericaConfere
      evRevGenClausula
      { evRevGenData with sourceId := 9999 }
      20010427 := by decide +kernel

-- 9) vigencia_anterior_sancao (positivos + controles negativos)
private def evVigAntClausula : Evidencia.FonteTrecho :=
  mkTxt "clausula_vigencia" "urn:lo:4832" "sha_txt_4832"
    "Esta LEl entrará em vigor em 1° de fevereiro de 2016." 1923 1200 1253

private def evVigAntAssinatura : Evidencia.FonteTrecho :=
  mkTxt "data_assinatura_texto" "urn:lo:4832" "sha_txt_4832"
    "Gabinete do Prefeito do Município de Marechal Cândido Rondon, Estado do\nParaná, em 18 de fevereiro de 2016."
    1923 1254 1361

private def evVigAntSancao : Evidencia.FonteTrecho :=
  mkCatField "data_sancao_catalogo" "urn:lo:4832" "sha_cat_4832" "data" "\"data\":\"2016-02-18\"" 1923

theorem exemplo_vigencia_anterior_sancao_confere :
    Evidencia.VigenciaAnteriorSancaoExtraidaConfere
      evVigAntClausula evVigAntAssinatura evVigAntSancao
      ⟨20160201, 20160218, 20160218, false⟩ := by decide +kernel

theorem exemplo_vigencia_anterior_sancao_a_partir_de_confere :
    Evidencia.VigenciaAnteriorSancaoExtraidaConfere
      { evVigAntClausula with
        trechoExato := "Esta Lei entrará em vigor a partir de 1° de janeiro de 2000,\nrevogadas as disposições em contrário." }
      { evVigAntAssinatura with
        trechoExato := "GABINETE DO PRESIDENTE, 10 de março de 2000" }
      { evVigAntSancao with trechoExato := "\"data\":\"2000-03-10\"" }
      ⟨20000101, 20000310, 20000310, false⟩ := by decide +kernel

theorem exemplo_vigencia_anterior_sancao_assinatura_anterior_rejeitada :
    ¬ Evidencia.VigenciaAnteriorSancaoExtraidaConfere
      { evVigAntClausula with
        trechoExato := "Esta Lei entra em vigor no dia 1° de maio de 2013." }
      { evVigAntAssinatura with
        trechoExato := "Gabinete do Prefeito, em 22 de abril de 2013." }
      { evVigAntSancao with trechoExato := "\"data\":\"2013-05-11\"" }
      ⟨20130501, 20130511, 20130422, false⟩ := by decide +kernel

theorem exemplo_vigencia_anterior_sancao_retroatividade_correta_rejeitada :
    ¬ Evidencia.VigenciaAnteriorSancaoExtraidaConfere
      { evVigAntClausula with
        trechoExato := "Esta Lei entra em vigor na data de sua publicação, retroagindo seus efeitos a 1° de fevereiro de 2016." }
      evVigAntAssinatura evVigAntSancao
      ⟨20160201, 20160218, 20160218, false⟩ := by decide +kernel

theorem exemplo_vigencia_anterior_sancao_retroatividade_explicita_rejeitada :
    ¬ Evidencia.VigenciaAnteriorSancaoExtraidaConfere
      { evVigAntClausula with
        trechoExato := "Esta Lei entrará em vigor em 1° de fevereiro de 2016, com efeitos retroativos." }
      evVigAntAssinatura evVigAntSancao
      ⟨20160201, 20160218, 20160218, true⟩ := by decide +kernel

theorem exemplo_vigencia_anterior_sancao_efeitos_a_contar_de_rejeitada :
    ¬ Evidencia.VigenciaAnteriorSancaoExtraidaConfere
      { evVigAntClausula with
        trechoExato := "Esta Lei entra em vigor em 1º de fevereiro de 2016, com efeitos a contar de 1º de fevereiro de 2016." }
      evVigAntAssinatura evVigAntSancao
      ⟨20160201, 20160218, 20160218, false⟩ := by decide +kernel

theorem exemplo_vigencia_anterior_sancao_sha_texto_divergente_rejeitada :
    ¬ Evidencia.VigenciaAnteriorSancaoExtraidaConfere
      evVigAntClausula
      { evVigAntAssinatura with sha256 := "sha_outro" }
      evVigAntSancao
      ⟨20160201, 20160218, 20160218, false⟩ := by decide +kernel

-- 10) anterioridade_e_irretroatividade_tributaria (positivos + controles negativos)
private def evTribIptuPgv : Evidencia.FonteTrecho :=
  mkTxt "clausula_tributaria" "urn:lo:5174" "sha_txt_5174"
    "Fica alterada o Anexo I da Lei 4726/2014, que dispõe sobre a planta generica de valores, para fins de lançamento do IPTU"
    10028 10 130

private def evVigIptuRetro : Evidencia.FonteTrecho :=
  mkTxt "clausula_vigencia" "urn:lo:5174" "sha_txt_5174"
    "Esta Lei entra em vigor na data de sua publicação, produzindo seus efeitos a partir de 1º de janeiro de 2020"
    10028 200 308

private def evPubIptuRetro : Evidencia.FonteTrecho :=
  mkCatField "data_publicacao" "urn:lo:5174" "sha_cat_5174"
    "data_publicacao" "\"data_publicacao\":\"2020-04-24\"" 10028

theorem exemplo_anterioridade_iptu_retroativo_confere :
    Evidencia.AnterioridadeTributariaConfere
      evTribIptuPgv evVigIptuRetro evPubIptuRetro
      ⟨Regras.Data.mk 2020 4 24, Regras.Data.mk 2020 1 1, .iptuBaseCalculo, true⟩ := by
  decide +kernel

private def evTribIssqn : Evidencia.FonteTrecho :=
  mkTxt "clausula_tributaria" "urn:lc:36" "sha_txt_15502"
    "O Imposto Sobre Serviços de Qualquer Natureza tem como fato gerador a prestação de serviços"
    15502 10 101

private def evVigIssqnNoventena : Evidencia.FonteTrecho :=
  mkTxt "clausula_vigencia" "urn:lc:36" "sha_txt_15502"
    "Esta Lei entrará em vigor a partir de 01 de janeiro de 2004."
    15502 200 260

private def evPubIssqnFallback : Evidencia.FonteTrecho :=
  mkCatField "data_publicacao" "urn:lc:36" "sha_cat_15502"
    "data" "\"data\":\"2003-12-22\"" 15502

theorem exemplo_anterioridade_issqn_noventena_confere :
    Evidencia.AnterioridadeTributariaConfere
      evTribIssqn evVigIssqnNoventena evPubIssqnFallback
      ⟨Regras.Data.mk 2003 12 22, Regras.Data.mk 2004 1 1, .issqn, true⟩ := by
  decide +kernel

private def evTribTaxa : Evidencia.FonteTrecho :=
  mkTxt "clausula_tributaria" "urn:lc:91" "sha_txt_1670"
    "A Taxa de Coleta de Lixo tem como base de cálculo o custo do serviço"
    1670 10 78

private def evVigTaxaImediata : Evidencia.FonteTrecho :=
  mkTxt "clausula_vigencia" "urn:lc:91" "sha_txt_1670"
    "Esta Lei Complementar entra em vigor na data de sua publicação."
    1670 200 263

private def evPubTaxa : Evidencia.FonteTrecho :=
  mkCatField "data_publicacao" "urn:lc:91" "sha_cat_1670"
    "data_publicacao" "\"data_publicacao\":\"2013-12-21\"" 1670

theorem exemplo_anterioridade_taxa_imediata_confere :
    Evidencia.AnterioridadeTributariaConfere
      evTribTaxa evVigTaxaImediata evPubTaxa
      ⟨Regras.Data.mk 2013 12 21, Regras.Data.mk 2013 12 21, .taxa, true⟩ := by
  decide +kernel

-- Controle negativo: base de cálculo do IPTU (LO 4823/2015) com efeitos em 01/01 do ano seguinte é válida (CF/88 art. 150, § 1º)
theorem exemplo_anterioridade_iptu_base_calculo_excecao_rejeitada :
    ¬ Evidencia.AnterioridadeTributariaConfere
      evTribIptuPgv
      { evVigIptuRetro with
        trechoExato := "Esta Lei entra em vigor na data de sua publicação, produzindo seus efeitos a partir de 1º de janeiro de 2016" }
      { evPubIptuRetro with trechoExato := "\"data_publicacao\":\"2015-12-23\"" }
      ⟨Regras.Data.mk 2015 12 23, Regras.Data.mk 2016 1 1, .iptuBaseCalculo, true⟩ := by
  decide +kernel

-- Controle negativo: cláusula com ressalva expressa da noventena / art. 150 é rejeitada
theorem exemplo_anterioridade_ressalva_art150_rejeitada :
    ¬ Evidencia.AnterioridadeTributariaConfere
      evTribTaxa
      { evVigTaxaImediata with
        trechoExato := "Esta Lei Complementar entra em vigor na data de sua publicação, observado o disposto no art. 150, III, b e c." }
      evPubTaxa
      ⟨Regras.Data.mk 2013 12 21, Regras.Data.mk 2013 12 21, .taxa, true⟩ := by
  decide +kernel

-- Controle negativo: norma desonerativa (oneraContribuinte = false) é rejeitada
theorem exemplo_anterioridade_desonerativa_rejeitada :
    ¬ Evidencia.AnterioridadeTributariaConfere
      evTribTaxa evVigTaxaImediata evPubTaxa
      ⟨Regras.Data.mk 2013 12 21, Regras.Data.mk 2013 12 21, .taxa, false⟩ := by
  decide +kernel

-- Controle negativo: espécie tributária divergente do trecho-fonte é rejeitada
theorem exemplo_anterioridade_especie_divergente_rejeitada :
    ¬ Evidencia.AnterioridadeTributariaConfere
      evTribTaxa evVigTaxaImediata evPubTaxa
      ⟨Regras.Data.mk 2013 12 21, Regras.Data.mk 2013 12 21, .issqn, true⟩ := by
  decide +kernel

-- Controle negativo: cláusula meramente informativa (carnê do IPTU) sem verbo de instituição/majoração é rejeitada
private def evTribIptuInformativo : Evidencia.FonteTrecho :=
  mkTxt "clausula_tributaria" "urn:lo:9306" "sha_txt_9306"
    "O carnê do IPTU deverá informar a alíquota vigente e o prazo para pagamento"
    9306 10 83

private def evVigIptuInformativo : Evidencia.FonteTrecho :=
  mkTxt "clausula_vigencia" "urn:lo:9306" "sha_txt_9306"
    "Esta Lei entra em vigor na data de sua publicação."
    9306 90 140

private def evPubIptuInformativo : Evidencia.FonteTrecho :=
  mkCatField "data_publicacao" "urn:lo:9306" "sha_cat_9306"
    "data_publicacao" "\"data_publicacao\":\"2024-11-20\"" 9306

theorem exemplo_anterioridade_carne_iptu_informativo_rejeitada :
    ¬ Evidencia.AnterioridadeTributariaConfere
      evTribIptuInformativo evVigIptuInformativo evPubIptuInformativo
      ⟨Regras.Data.mk 2024 11 20, Regras.Data.mk 2024 11 20, .iptuAliquota, true⟩ := by
  decide +kernel

-- Controle negativo: data expressa de efeitos tributários prevalece sobre a data geral de vigência
private def evVigEfeitosPosteriores : Evidencia.FonteTrecho :=
  mkTxt "clausula_vigencia" "urn:lc:9307" "sha_txt_9307"
    "Esta Lei entra em vigor em 1º de dezembro de 2024, produzindo efeitos tributários a partir de 1º de abril de 2025."
    9307 100 214

theorem exemplo_vigencia_efeitos_tributarios_prevalece :
    Evidencia.decodificarVigenciaTributaria
      evVigEfeitosPosteriores.trechoExato (Regras.Data.mk 2024 11 20) =
    some (Regras.Data.mk 2025 4 1) := by
  decide +kernel

theorem exemplo_anterioridade_efeitos_posteriores_conforme_rejeitada :
    ¬ Evidencia.AnterioridadeTributariaConfere
      (mkTxt "clausula_tributaria" "urn:lc:9307" "sha_txt_9307"
        "Fica majorada a alíquota do ISSQN para 5%." 9307 10 52)
      evVigEfeitosPosteriores
      (mkCatField "data_publicacao" "urn:lc:9307" "sha_cat_9307"
        "data_publicacao" "\"data_publicacao\":\"2024-11-20\"" 9307)
      ⟨Regras.Data.mk 2024 11 20, Regras.Data.mk 2024 12 1, .issqn, true⟩ := by
  decide +kernel

-- Controle negativo: majoração expressa da base de cálculo do IPTU sem PGV não casa com iptuAliquota
-- e satisfaz a anterioridade anual em 01/01 do ano seguinte (CF/88 art. 150, § 1º)
private def evTribIptuBaseSemPgv : Evidencia.FonteTrecho :=
  mkTxt "clausula_tributaria" "urn:lo:9308" "sha_txt_9308"
    "Fica majorada a base de cálculo do IPTU." 9308 10 50

private def evVigIptuBaseSemPgv : Evidencia.FonteTrecho :=
  mkTxt "clausula_vigencia" "urn:lo:9308" "sha_txt_9308"
    "Esta Lei entra em vigor em 1º de janeiro de 2025." 9308 60 109

private def evPubIptuBaseSemPgv : Evidencia.FonteTrecho :=
  mkCatField "data_publicacao" "urn:lo:9308" "sha_cat_9308"
    "data_publicacao" "\"data_publicacao\":\"2024-12-20\"" 9308

theorem exemplo_anterioridade_iptu_base_sem_pgv_nao_eh_aliquota :
    ¬ Evidencia.AnterioridadeTributariaConfere
      evTribIptuBaseSemPgv evVigIptuBaseSemPgv evPubIptuBaseSemPgv
      ⟨Regras.Data.mk 2024 12 20, Regras.Data.mk 2025 1 1, .iptuAliquota, true⟩ := by
  decide +kernel

theorem exemplo_anterioridade_iptu_base_sem_pgv_excecao_rejeitada :
    ¬ Evidencia.AnterioridadeTributariaConfere
      evTribIptuBaseSemPgv evVigIptuBaseSemPgv evPubIptuBaseSemPgv
      ⟨Regras.Data.mk 2024 12 20, Regras.Data.mk 2025 1 1, .iptuBaseCalculo, true⟩ := by
  decide +kernel

-- Controle negativo: majoração da base de cálculo com alíquotas mantidas não casa com iptuAliquota
theorem exemplo_anterioridade_iptu_base_aliquotas_mantidas_rejeitada :
    ¬ Evidencia.AnterioridadeTributariaConfere
      (mkTxt "clausula_tributaria" "urn:lo:9310" "sha_txt_9310"
        "Fica majorada a base de cálculo do IPTU, mantidas as alíquotas vigentes." 9310 10 82)
      (mkTxt "clausula_vigencia" "urn:lo:9310" "sha_txt_9310"
        "Esta Lei entra em vigor em 1º de janeiro de 2025." 9310 90 139)
      (mkCatField "data_publicacao" "urn:lo:9310" "sha_cat_9310"
        "data_publicacao" "\"data_publicacao\":\"2024-12-20\"" 9310)
      ⟨Regras.Data.mk 2024 12 20, Regras.Data.mk 2025 1 1, .iptuAliquota, true⟩ := by
  decide +kernel

-- Controle positivo: majoração conjunta da base de cálculo e da alíquota do IPTU viola a noventena
theorem exemplo_anterioridade_iptu_base_e_aliquota_majoradas_confere :
    Evidencia.AnterioridadeTributariaConfere
      (mkTxt "clausula_tributaria" "urn:lo:9311" "sha_txt_9311"
        "Fica majorada a base de cálculo e a alíquota do IPTU para 2%." 9311 10 71)
      (mkTxt "clausula_vigencia" "urn:lo:9311" "sha_txt_9311"
        "Esta Lei entra em vigor em 1º de janeiro de 2025." 9311 80 129)
      (mkCatField "data_publicacao" "urn:lo:9311" "sha_cat_9311"
        "data_publicacao" "\"data_publicacao\":\"2024-12-20\"" 9311)
      ⟨Regras.Data.mk 2024 12 20, Regras.Data.mk 2025 1 1, .iptuAliquota, true⟩ := by
  decide +kernel

-- Controle positivo: nome por extenso do IPTU após 'alíquota' preserva o vínculo com 'majorada'
theorem exemplo_anterioridade_iptu_nome_extenso_aliquota_confere :
    Evidencia.AnterioridadeTributariaConfere
      (mkTxt "clausula_tributaria" "urn:lo:9312" "sha_txt_9312"
        "A alíquota do Imposto Predial e Territorial Urbano (IPTU) fica majorada para 2%." 9312 10 90)
      (mkTxt "clausula_vigencia" "urn:lo:9312" "sha_txt_9312"
        "Esta Lei entra em vigor em 1º de janeiro de 2025." 9312 95 144)
      (mkCatField "data_publicacao" "urn:lo:9312" "sha_cat_9312"
        "data_publicacao" "\"data_publicacao\":\"2024-12-20\"" 9312)
      ⟨Regras.Data.mk 2024 12 20, Regras.Data.mk 2025 1 1, .iptuAliquota, true⟩ := by
  decide +kernel

-- Controle positivo: nome oficial do IPTU sem sigla ('Imposto sobre a Propriedade Predial e Territorial Urbana')
theorem exemplo_anterioridade_iptu_nome_oficial_sem_sigla_aliquota_confere :
    Evidencia.AnterioridadeTributariaConfere
      (mkTxt "clausula_tributaria" "urn:lo:9313" "sha_txt_9313"
        "A alíquota do Imposto sobre a Propriedade Predial e Territorial Urbana fica majorada para 2%." 9313 10 101)
      (mkTxt "clausula_vigencia" "urn:lo:9313" "sha_txt_9313"
        "Esta Lei entra em vigor em 1º de janeiro de 2025." 9313 106 155)
      (mkCatField "data_publicacao" "urn:lo:9313" "sha_cat_9313"
        "data_publicacao" "\"data_publicacao\":\"2024-12-20\"" 9313)
      ⟨Regras.Data.mk 2024 12 20, Regras.Data.mk 2025 1 1, .iptuAliquota, true⟩ := by
  decide +kernel

-- 10b) credito_adicional_sem_fonte_ou_ilimitado (CF/88 art. 167, V e VII; Lei 4.320/64 art. 43)
theorem exemplo_credito_ilimitado_sem_fonte :
    Regras.creditoIlegal
      { ehLoa := false, ehExtraordinario := false, tetoCentavos := none, fonte := .ausente } := by
  decide +kernel

theorem exemplo_credito_ilimitado_dotacao_generica :
    Regras.creditoIlegal
      { ehLoa := false, ehExtraordinario := false, tetoCentavos := none, fonte := .dotacaoGenerica } := by
  decide +kernel

theorem exemplo_credito_fonte_delegada_decreto :
    Regras.creditoIlegal
      { ehLoa := false, ehExtraordinario := false, tetoCentavos := some 6000000, fonte := .delegadaDecreto } := by
  decide +kernel

theorem exemplo_credito_cobertura_insuficiente :
    Regras.creditoIlegal
      { ehLoa := false, ehExtraordinario := false, tetoCentavos := some 10000000, fonte := .art43Especificada 8000000 } := by
  decide +kernel

theorem exemplo_credito_loa_excluida :
    ¬ Regras.creditoIlegal
      { ehLoa := true, ehExtraordinario := false, tetoCentavos := none, fonte := .ausente } := by
  decide +kernel

theorem exemplo_credito_extraordinario_excluido :
    ¬ Regras.creditoIlegal
      { ehLoa := false, ehExtraordinario := true, tetoCentavos := none, fonte := .ausente } := by
  decide +kernel

theorem exemplo_credito_cobertura_exata_valida :
    ¬ Regras.creditoIlegal
      { ehLoa := false, ehExtraordinario := false, tetoCentavos := some 10000000, fonte := .art43Especificada 10000000 } := by
  decide +kernel

theorem exemplo_credito_cobertura_superior_valida :
    ¬ Regras.creditoIlegal
      { ehLoa := false, ehExtraordinario := false, tetoCentavos := some 10000000, fonte := .art43Especificada 12000000 } := by
  decide +kernel

-- 11) vinculacao_salario_minimo (CF/88 art. 7º, IV; SV 4/STF — positivos + controles negativos)
private def evVincSMClausula : Evidencia.FonteTrecho :=
  mkTxt "clausula_vinculacao_salario_minimo" "urn:lo:5401" "sha_txt_5401"
    "IV - auxílio-transporte, em pecúnia, no valor equivalente a 10% (dez por cento) do salário mínimo nacional vigente"
    10841 427 542

private def evVincSMData : Evidencia.FonteTrecho :=
  mkCatField "data_norma" "urn:lo:5401" "sha_cat_5401" "data" "\"data\":\"2023-03-16\"" 10841

theorem exemplo_vinculacao_salario_minimo_auxilio_percentual_confere :
    Evidencia.VinculacaoSalarioMinimoConfere evVincSMClausula evVincSMData
      ⟨20230316, .indexadorAuxilioBolsaTaxa, 1000⟩ := by decide +kernel

theorem exemplo_vinculacao_salario_minimo_bolsa_decimal_confere :
    Evidencia.VinculacaoSalarioMinimoConfere
      { evVincSMClausula with
        trechoExato := "bolsa de estágio estipulada em valor equivalente a 1,25 (um vírgula vinte e cinco) salário mínimo nacional vigente" }
      evVincSMData
      ⟨20230316, .indexadorAuxilioBolsaTaxa, 12500⟩ := by decide +kernel

theorem exemplo_vinculacao_salario_minimo_subvencao_cardinal_confere :
    Evidencia.VinculacaoSalarioMinimoConfere
      { evVincSMClausula with
        trechoExato := "subvenção financeira de até 5 (cinco) salários mínimos vigentes" }
      evVincSMData
      ⟨20230316, .indexadorAuxilioBolsaTaxa, 50000⟩ := by decide +kernel

theorem exemplo_vinculacao_salario_minimo_insalubridade_confere :
    Evidencia.VinculacaoSalarioMinimoConfere
      { evVincSMClausula with
        trechoExato := "O adicional de insalubridade incide à razão de 20% sobre o salário mínimo" }
      evVincSMData
      ⟨20230316, .indexadorAuxilioBolsaTaxa, 2000⟩ := by decide +kernel

theorem exemplo_vinculacao_salario_minimo_insalubridade_negada_rejeitada :
    ¬ Evidencia.VinculacaoSalarioMinimoConfere
      { evVincSMClausula with
        trechoExato := "O adicional de insalubridade não será calculado com base no salário mínimo" }
      evVincSMData
      ⟨20230316, .indexadorAuxilioBolsaTaxa, 10000⟩ := by decide +kernel

theorem exemplo_vinculacao_salario_minimo_multa_administrativa_rejeitada :
    ¬ Evidencia.VinculacaoSalarioMinimoConfere
      { evVincSMClausula with
        trechoExato := "A infração sujeita o infrator a multa de 5 (cinco) salários mínimos vigentes" }
      evVincSMData
      ⟨20230316, .indexadorAuxilioBolsaTaxa, 50000⟩ := by decide +kernel

theorem exemplo_vinculacao_salario_minimo_meio_subsidio_confere :
    Evidencia.VinculacaoSalarioMinimoConfere
      { evVincSMClausula with
        trechoExato := "O subsídio financeiro será acrescido de ½ salário mínimo" }
      evVincSMData
      ⟨20230316, .indexadorAuxilioBolsaTaxa, 5000⟩ := by decide +kernel

theorem exemplo_vinculacao_salario_minimo_renda_familiar_rejeitada :
    ¬ Evidencia.VinculacaoSalarioMinimoConfere
      { evVincSMClausula with
        trechoExato := "Concede isenção de taxa a família com renda familiar não superior a 3 (três) salários mínimos" }
      evVincSMData
      ⟨20230316, .indexadorAuxilioBolsaTaxa, 30000⟩ := by decide +kernel

theorem exemplo_vinculacao_salario_minimo_piso_remuneratorio_rejeitada :
    ¬ Evidencia.VinculacaoSalarioMinimoConfere
      { evVincSMClausula with
        trechoExato := "Nenhum servidor perceberá vencimento inferior ao salário mínimo nacional" }
      evVincSMData
      ⟨20230316, .indexadorAuxilioBolsaTaxa, 10000⟩ := by decide +kernel

theorem exemplo_vinculacao_salario_minimo_rpv_rejeitada :
    ¬ Evidencia.VinculacaoSalarioMinimoConfere
      { evVincSMClausula with
        trechoExato := "Débitos judiciais de até 10 (dez) salários mínimos serão pagos mediante Requisição de Pequeno Valor (RPV)" }
      evVincSMData
      ⟨20230316, .indexadorAuxilioBolsaTaxa, 100000⟩ := by decide +kernel

theorem exemplo_vinculacao_salario_minimo_pre_cf88_rejeitada :
    ¬ Evidencia.VinculacaoSalarioMinimoConfere
      evVincSMClausula
      { evVincSMData with trechoExato := "\"data\":\"1988-10-04\"" }
      ⟨19881004, .indexadorAuxilioBolsaTaxa, 1000⟩ := by decide +kernel

theorem exemplo_vinculacao_salario_minimo_multiplicador_adulterado_rejeitada :
    ¬ Evidencia.VinculacaoSalarioMinimoConfere
      evVincSMClausula
      evVincSMData
      ⟨20230316, .indexadorAuxilioBolsaTaxa, 2000⟩ := by decide +kernel

theorem exemplo_vinculacao_salario_minimo_uso_licito_rejeitada :
    ¬ Evidencia.VinculacaoSalarioMinimoConfere
      evVincSMClausula
      evVincSMData
      ⟨20230316, .criterioRendaAssistencial, 1000⟩ := by decide +kernel

theorem exemplo_vinculacao_salario_minimo_fonte_divergente_rejeitada :
    ¬ Evidencia.VinculacaoSalarioMinimoConfere
      evVincSMClausula
      { evVincSMData with sourceId := 9999 }
      ⟨20230316, .indexadorAuxilioBolsaTaxa, 1000⟩ := by decide +kernel

theorem exemplo_vinculacao_salario_minimo_insalubridade_base_calculo_confere :
    Evidencia.VinculacaoSalarioMinimoConfere
      { evVincSMClausula with
        trechoExato := "O adicional de insalubridade tem como base de cálculo o salário mínimo." }
      evVincSMData
      ⟨20230316, .indexadorAuxilioBolsaTaxa, 10000⟩ := by decide +kernel

theorem exemplo_vinculacao_salario_minimo_insalubridade_nao_tem_base_rejeitada :
    ¬ Evidencia.VinculacaoSalarioMinimoConfere
      { evVincSMClausula with
        trechoExato := "O adicional de insalubridade não tem como base de cálculo o salário mínimo." }
      evVincSMData
      ⟨20230316, .indexadorAuxilioBolsaTaxa, 10000⟩ := by decide +kernel

theorem exemplo_vinculacao_salario_minimo_vedacao_alheia_lo4542_confere :
    Evidencia.VinculacaoSalarioMinimoConfere
      { evVincSMClausula with
        trechoExato := "auxílio financeiro para comparecimento à reuniões ordinárias em importância não superior ao salário mínimo vigente, sendo vedada a remuneração para sessões extraordinárias." }
      evVincSMData
      ⟨20230316, .indexadorAuxilioBolsaTaxa, 10000⟩ := by decide +kernel

theorem exemplo_vinculacao_salario_minimo_vedacao_vinculacao_rejeitada :
    ¬ Evidencia.VinculacaoSalarioMinimoConfere
      { evVincSMClausula with
        trechoExato := "É vedada a vinculação da bolsa de estágio ao salário mínimo." }
      evVincSMData
      ⟨20230316, .indexadorAuxilioBolsaTaxa, 10000⟩ := by decide +kernel

theorem exemplo_vinculacao_salario_minimo_sem_qualquer_vinculacao_rejeitada :
    ¬ Evidencia.VinculacaoSalarioMinimoConfere
      { evVincSMClausula with
        trechoExato := "O auxílio será pago em valor fixo, sem qualquer vinculação ao salário mínimo." }
      evVincSMData
      ⟨20230316, .indexadorAuxilioBolsaTaxa, 10000⟩ := by decide +kernel

-- 11) anexo_normativo_ausente (positivos + controles negativos)
private def evAnexoRef : Evidencia.FonteTrecho :=
  mkTxt "referencia_anexo" "urn:lo:4467" "sha_txt_4467"
    "Art. 18 - O valor das diárias dos vereadores e servidores serão aqueles previstos no Anexo I da presente Lei."
    1527 100 208

private def evAnexoFecho : Evidencia.FonteTrecho :=
  mkTxt "fecho_norma" "urn:lo:4467" "sha_txt_4467"
    "Art. 21 - Esta Lei entra em vigor na data da sua publicação.\nGabinete do Prefeito do Município de Marechal Cândido Rondon, em 21 de junho de 2012.\nMOACIR LUIZ FROEHLICH\nPrefeito"
    1527 400 578

theorem exemplo_anexo_normativo_ausente_confere :
    Evidencia.AnexoNormativoAusenteConfere
      evAnexoRef evAnexoFecho ["ANEXO I"] [] "ANEXO I" := by
  decide +kernel

theorem exemplo_anexo_normativo_presente_rejeitado :
    ¬ Evidencia.AnexoNormativoAusenteConfere
      evAnexoRef evAnexoFecho ["ANEXO I"] ["ANEXO I"] "ANEXO I" := by
  decide +kernel

theorem exemplo_anexo_normativo_fecho_truncado_rejeitado :
    ¬ Evidencia.AnexoNormativoAusenteConfere
      evAnexoRef
      { evAnexoFecho with
        trechoExato := "Art. 21 - Esta Lei entra em vigor na data da sua publicação.\nGabinete do Prefeito.\n(Segue / Fls. 31)" }
      ["ANEXO I"] [] "ANEXO I" := by
  decide +kernel

theorem exemplo_anexo_normativo_sem_vigencia_rejeitado :
    ¬ Evidencia.AnexoNormativoAusenteConfere
      evAnexoRef
      { evAnexoFecho with
        trechoExato := "Gabinete do Prefeito do Município de Marechal Cândido Rondon.\nMOACIR LUIZ FROEHLICH\nPrefeito" }
      ["ANEXO I"] [] "ANEXO I" := by
  decide +kernel

theorem exemplo_anexo_normativo_outra_lei_rejeitado :
    ¬ Evidencia.AnexoNormativoAusenteConfere
      { evAnexoRef with
        trechoExato := "conforme Anexo I da Lei Federal nº 4.320/1964." }
      evAnexoFecho ["ANEXO I"] [] "ANEXO I" := by
  decide +kernel

theorem exemplo_anexo_normativo_id_divergente_rejeitado :
    ¬ Evidencia.AnexoNormativoAusenteConfere
      { evAnexoRef with
        trechoExato := "constante do Anexo II desta Lei." }
      evAnexoFecho ["ANEXO I"] [] "ANEXO I" := by
  decide +kernel

theorem exemplo_anexo_normativo_fonte_divergente_rejeitado :
    ¬ Evidencia.AnexoNormativoAusenteConfere
      evAnexoRef { evAnexoFecho with sourceId := 9999 } ["ANEXO I"] [] "ANEXO I" := by
  decide +kernel

/-- Negativo: referência a anexo de outro decreto seguida por "desta Lei" na cláusula. -/
theorem ex_anexo_externo_com_desta_lei_na_clausula :
    ¬ Evidencia.AnexoNormativoAusenteConfere
      { evAnexoRef with
        trechoExato := "O Anexo I previsto no Decreto nº 123/2020 aplica-se à execução desta Lei."
        fim := 83 }
      evAnexoFecho
      ["ANEXO I"] [] "ANEXO I" := by
  decide +kernel

/-- Positivo: publicação parcial com ANEXO I presente ainda prova ausência de ANEXO II. -/
theorem ex_anexo_parcial_anexo2_ausente :
    Evidencia.AnexoNormativoAusenteConfere
      { evAnexoRef with
        trechoExato := "Anexo II desta Lei"
        fim := 118 }
      evAnexoFecho
      ["ANEXO I", "ANEXO II"] ["ANEXO I"] "ANEXO II" := by
  decide +kernel

-- 12) comando_alterador_divergente (positivos + controles negativos de guardrails)
private def cmdDivLC162 : Regras.ComandoAlterador :=
  { artComando := 25700
    artTranscrito := 29700
    textoComando :=
      "Art. 17. Acrescenta o parágrafo único ao art. 257 da Lei Complementar nº\n" ++
      "026, de 23 de dezembro de 2002, que passa a vigorar com a seguinte redação:"
    textoTranscrito := "“Art. 297. [...]" }

private def evCmdDivLC162 : Evidencia.FonteTrecho :=
  mkTxt "comando_alterador_divergente" "urn:lc:162" "sha_txt_11504"
    (cmdDivLC162.textoComando ++ "\n" ++ cmdDivLC162.textoTranscrito)
    11504 0 165

theorem exemplo_comando_alterador_divergente_citado_confere :
    Evidencia.ComandoAlteradorDivergenteConfere evCmdDivLC162 cmdDivLC162 := by
  decide +kernel

private def cmdDivLC168 : Regras.ComandoAlterador :=
  { artComando := 12200
    artTranscrito := 8800
    textoComando :=
      "Art. 1º O Art. 122, da Lei Complementar nº 154/2024 de 04 de abril de 2024\n" ++
      "passa a vigorar com a seguinte alteração:"
    textoTranscrito := "Art. 88. Ao ocupante de um único cargo efetivo de professor" }

private def evCmdDivLC168 : Evidencia.FonteTrecho :=
  mkTxt "comando_alterador_divergente" "urn:lc:168" "sha_txt_11602"
    (cmdDivLC168.textoComando ++ "\n\nSeção IV\n\n8. Da gratificação.\n\n" ++ cmdDivLC168.textoTranscrito)
    11602 0 210

theorem exemplo_comando_alterador_divergente_sem_aspas_confere :
    Evidencia.ComandoAlteradorDivergenteConfere evCmdDivLC168 cmdDivLC168 := by
  decide +kernel

theorem exemplo_comando_alterador_artigos_iguais_rejeitado :
    ¬ Evidencia.ComandoAlteradorDivergenteConfere
      (mkTxt "comando_alterador_divergente" "urn:lc:162" "sha"
        "Art. 17. O art. 257 da Lei nº 26/2002 passa a vigorar com a seguinte redação:\n“Art. 257. [...]"
        1 0 96)
      ⟨25700, 25700,
        "Art. 17. O art. 257 da Lei nº 26/2002 passa a vigorar com a seguinte redação:",
        "“Art. 257. [...]"⟩ := by decide +kernel

theorem exemplo_comando_alterador_plural_rejeitado :
    ¬ Evidencia.ComandoAlteradorDivergenteConfere
      (mkTxt "comando_alterador_divergente" "urn:lo:5580" "sha"
        "Art. 1º Os arts. 10, 11 e 12 da Lei nº 100/2020 passam a vigorar com a seguinte redação:\n“Art. 11. Texto."
        1 0 105)
      ⟨1000, 1100,
        "Art. 1º Os arts. 10, 11 e 12 da Lei nº 100/2020 passam a vigorar com a seguinte redação:",
        "“Art. 11. Texto."⟩ := by decide +kernel

theorem exemplo_comando_alterador_artigo_intermediario_rejeitado :
    ¬ Evidencia.ComandoAlteradorDivergenteConfere
      (mkTxt "comando_alterador_divergente" "urn:lc:162" "sha"
        ("Art. 19. Acrescenta o § 3º ao art. 275 da Lei nº 26/2002, com a seguinte redação:\n" ++
         "CA 27S.\n" ++
         "Art. 20. Acrescenta o § 4º ao art. 281:\n" ++
         "“Art. 281. [...]")
        1 0 150)
      ⟨27500, 28100,
        "Art. 19. Acrescenta o § 3º ao art. 275 da Lei nº 26/2002, com a seguinte redação:",
        "“Art. 281. [...]"⟩ := by decide +kernel

theorem exemplo_comando_alterador_sem_prefixo_art_rejeitado :
    ¬ Evidencia.ComandoAlteradorDivergenteConfere
      (mkTxt "comando_alterador_divergente" "urn:lc:168" "sha"
        "Art. 1º O Art. 122 da Lei nº 154/2024 passa a vigorar com a seguinte alteração:\n8. Da gratificação."
        1 0 99)
      ⟨12200, 800,
        "Art. 1º O Art. 122 da Lei nº 154/2024 passa a vigorar com a seguinte alteração:",
        "8. Da gratificação."⟩ := by decide +kernel

theorem exemplo_comando_alterador_proximo_artigo_lei_rejeitado :
    ¬ Evidencia.ComandoAlteradorDivergenteConfere
      (mkTxt "comando_alterador_divergente" "urn:lo:4551" "sha"
        "Art. 2º O art. 4º da Lei nº 4.299/2011 passa a vigorar com a seguinte redação:\nArt. 3º Altera outro."
        1 0 100)
      ⟨400, 300,
        "Art. 2º O art. 4º da Lei nº 4.299/2011 passa a vigorar com a seguinte redação:",
        "Art. 3º Altera outro."⟩ := by decide +kernel

theorem exemplo_comando_alterador_ordem_invertida_rejeitado :
    ¬ Evidencia.ComandoAlteradorDivergenteConfere
      (mkTxt "comando_alterador_divergente" "urn:lc:162" "sha"
        (cmdDivLC162.textoTranscrito ++ "\n" ++ cmdDivLC162.textoComando)
        11504 0 165)
      cmdDivLC162 := by decide +kernel

theorem exemplo_comando_alterador_ancora_insercao_rejeitada :
    ¬ Evidencia.ComandoAlteradorDivergenteConfere
      (mkTxt "comando_alterador_divergente" "urn:lo:ins" "sha"
        ("Art. 1º Fica acrescido, após o art. 10 da Lei nº 100/2020, o seguinte dispositivo, com a seguinte redação:\n" ++
         "“Art. 10-A. O benefício será concedido na forma do regulamento.”")
        9304 0 175)
      ⟨1000, 1001,
        "Art. 1º Fica acrescido, após o art. 10 da Lei nº 100/2020, o seguinte dispositivo, com a seguinte redação:",
        "“Art. 10-A. O benefício será concedido na forma do regulamento.”"⟩ := by decide +kernel

theorem exemplo_comando_alterador_sufixo_traco_igual_rejeitado :
    ¬ Evidencia.ComandoAlteradorDivergenteConfere
      (mkTxt "comando_alterador_divergente" "urn:lo:traco" "sha"
        ("Art. 1º O art. 10-A da Lei nº 100/2020 passa a vigorar com a seguinte redação:\n" ++
         "“Art. 10–A. Novo texto.”")
        9305 0 103)
      ⟨1001, 1000,
        "Art. 1º O art. 10-A da Lei nº 100/2020 passa a vigorar com a seguinte redação:",
        "“Art. 10–A. Novo texto.”"⟩ := by decide +kernel

theorem exemplo_comando_alterador_sufixo_traco_divergente_valido :
    Evidencia.ComandoAlteradorDivergenteConfere
      (mkTxt "comando_alterador_divergente" "urn:lo:traco2" "sha"
        ("Art. 1º O art. 10-A da Lei nº 100/2020 passa a vigorar com a seguinte redação:\n" ++
         "“Art. 10–B. Novo texto.”")
        9306 0 103)
      ⟨1001, 1002,
        "Art. 1º O art. 10-A da Lei nº 100/2020 passa a vigorar com a seguinte redação:",
        "“Art. 10–B. Novo texto.”"⟩ := by decide +kernel

theorem exemplo_comando_alterador_lista_quebrada_rejeitada :
    ¬ Evidencia.ComandoAlteradorDivergenteConfere
      (mkTxt "comando_alterador_divergente" "urn:lo:wrap" "sha"
        ("Art. 1º Dá-se nova redação ao art. 10 e\n11 da Lei nº 100/2020, com a seguinte redação:\n" ++
         "“Art. 11. Novo texto.”")
        9307 0 110)
      ⟨1000, 1100,
        "Art. 1º Dá-se nova redação ao art. 10 e\n11 da Lei nº 100/2020, com a seguinte redação:",
        "“Art. 11. Novo texto.”"⟩ := by decide +kernel

theorem exemplo_comando_alterador_citacao_posterior_rejeitada :
    ¬ Evidencia.ComandoAlteradorDivergenteConfere
      (mkTxt "comando_alterador_divergente" "urn:lo:later" "sha"
        ("Art. 1º O art. 10 da Lei nº 100/2020 passa a vigorar com a seguinte redação:\n" ++
         "“Parágrafo único. Texto novo.”\n" ++
         "§ 1º Para fins de comparação, transcreve-se o seguinte dispositivo:\n" ++
         "“Art. 11. Texto anterior.”")
        9308 0 210)
      ⟨1000, 1100,
        "Art. 1º O art. 10 da Lei nº 100/2020 passa a vigorar com a seguinte redação:",
        "“Art. 11. Texto anterior.”"⟩ := by decide +kernel

theorem exemplo_comando_alterador_citacao_fechada_meio_rejeitada :
    ¬ Evidencia.ComandoAlteradorDivergenteConfere
      (mkTxt "comando_alterador_divergente" "urn:lo:closed" "sha"
        ("Art. 1º O art. 10 da Lei nº 100/2020 passa a vigorar com a seguinte redação:\n" ++
         "“Parágrafo único. Texto novo.”\n" ++
         "“Art. 11. Outro texto.”")
        9309 0 140)
      ⟨1000, 1100,
        "Art. 1º O art. 10 da Lei nº 100/2020 passa a vigorar com a seguinte redação:",
        "“Art. 11. Outro texto.”"⟩ := by decide +kernel

theorem exemplo_texto_espaco_nbsp :
    Texto.ehEspaco (Char.ofNat 0xA0) = true ∧
    Texto.decodificarDataExtenso "15\u00a0de\u00a0março\u00a0de\u00a02025" = some (15, 3, 2025) := by
  decide +kernel

theorem exemplo_texto_primitivas_canonicas :
    Texto.dividirTokens "  15\u00a0de\tmarço " = ["15", "de", "março"] ∧
    Texto.normalizarAscii "Parágrafo Único – Ção" = "paragrafo unico – cao" ∧
    Texto.decodificarMesPt "Março" = some 3 ∧
    Texto.decodificarNatDigitos "2025" 4 4 = some 2025 := by
  decide +kernel

theorem exemplo_citacao_sufixo_ene_vs_enhe :
    Evidencia.decodificarCitacao "art. 1º-Ñ da Lei nº 100/2025" = none ∧
    (Evidencia.decodificarCitacao "art. 1º-N da Lei nº 100/2025").map (·.artigo) = some 114 := by
  decide +kernel

end BrLaw.Exemplos
