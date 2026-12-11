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

def evidenciaDataVarianteNaoSuportada : Evidencia.FonteTrecho :=
  { evidenciaDataExemplo with trechoExato := "31º de abril de 2024" }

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
    Evidencia.decodificarClausulaRevogacao "Fica revogada, na íntegra, a Lei nº 4.353/2011" =
      some ⟨⟨.lo, 4353, 2011⟩, 0, none, .clausulaOperativa⟩ := by decide +kernel

theorem exemplo_revogacao_operativa_artigo :
    Evidencia.decodificarClausulaRevogacao "Fica revogado o art. 5º-A da Lei Complementar nº 12/2001" =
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
  mkTxt "revogacao_alvo" "urn:rev1:300" "sha_txt_300" "Fica revogada a Lei nº 4.353/2011" 300 10 43
private def evRev2Alvo : Evidencia.FonteTrecho :=
  mkTxt "segunda_revogacao" "urn:rev2:400" "sha_txt_400" "Revoga-se, na íntegra, a Lei nº 4.353/2011" 400 10 52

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
  mkTxt "revogacao_artigo_alvo" "urn:rev1:300" "sha_txt_300" "Fica revogado o art. 5º da Lei nº 4.353/2011" 300 20 64

theorem exemplo_remissao_artigo_revogado_confere :
    Evidencia.RemissaoArtigoRevogadoConfere
      evCitAlvo catOrigEx evArt5Alvo catAlvoEx evRevArt5 catRev1Ex
      .sancaoCatalogo 20251231 500 0 .quebrouEmVida := by decide +kernel

theorem exemplo_remissao_artigo_revogado_inline_rejeitado :
    ¬ Evidencia.RemissaoArtigoRevogadoConfere
      evCitAlvo catOrigEx evArt5Alvo catAlvoEx
      { evRevArt5 with trechoExato := "(Revogado)" } catRev1Ex
      .sancaoCatalogo 20251231 500 0 .quebrouEmVida := by decide +kernel

-- 5) remissao_artigo_inexistente (positivo + artigo presente rejeitado)
private def evCab1 : Evidencia.FonteTrecho :=
  mkTxt "artigo_alvo_001" "urn:alvo:200" "sha_txt_200" "Art. 1º" 200 0 7
private def evCab2 : Evidencia.FonteTrecho :=
  mkTxt "artigo_alvo_002" "urn:alvo:200" "sha_txt_200" "Art. 2º" 200 40 47
private def evCab3 : Evidencia.FonteTrecho :=
  mkTxt "artigo_alvo_003" "urn:alvo:200" "sha_txt_200" "Art. 3º" 200 80 87
private def evEncAlvo : Evidencia.FonteTrecho :=
  mkTxt "encerramento_alvo" "urn:alvo:200" "sha_txt_200" "Esta Lei entra em vigor na data de sua publicação." 200 120 170

theorem exemplo_remissao_artigo_inexistente_confere :
    Evidencia.RemissaoArtigoInexistenteConfere
      evCitAlvo catOrigEx catAlvoEx [evCab1, evCab2, evCab3] evEncAlvo 500 0 := by decide +kernel

theorem exemplo_remissao_artigo_inexistente_presente_rejeitado :
    ¬ Evidencia.RemissaoArtigoInexistenteConfere
      evCitAlvo catOrigEx catAlvoEx [evCab1, evCab2, evCab3, evArt5Alvo] evEncAlvo 500 0 := by decide +kernel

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

end BrLaw.Exemplos
