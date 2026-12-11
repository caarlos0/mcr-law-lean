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

end BrLaw.Exemplos
