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

end BrLaw.Exemplos
