import BrLaw.Regras.Estrutura
import BrLaw.Regras.Tecnica
import BrLaw.Regras.Remissoes
import BrLaw.Regras.Valores
import BrLaw.Regras.Salario
import BrLaw.Regras.Anexos
import BrLaw.Regras.Delegacao
import BrLaw.Regras.Lrf
import BrLaw.Regras.Tributario

/-!
# BrLaw.Regras: verificações formais de hierarquia, técnica legislativa, grafo e orçamento

Regras adicionais verificáveis pelo kernel do Lean (`decide +kernel`):
* hierarquia normativa (CF/88 art. 59; Lei Orgânica): Lei Ordinária não pode alterar ou revogar
  Lei Complementar nem a Lei Orgânica;
* conflito estrutural da LC 95/1998 (art. 10, II): o mesmo artigo não pode ter `Parágrafo único`
  e parágrafos numerados (`§ 1º`, `§ 2º`, ...);
* revogação duplicada: norma já revogada integralmente em data anterior revogada de novo;
* remissão futura: norma não consolidada cita norma promulgada em ano posterior;
* aritmética orçamentária (Lei Federal 4.320/1964, art. 43): soma exata em centavos das parcelas
  de crédito adicional deve igualar o valor total declarado;
* linha do tempo de publicação: data de publicação anterior à data de sanção;
* cláusula genérica de revogação ("Revogam-se as disposições em contrário") vedada após a
  LC 107/2001 (27/04/2001), que alterou o art. 9º da LC 95/1998.
-/
namespace BrLaw.Regras

example : podeAlterar .leiOrdinaria .leiComplementar = false := by decide
example : podeAlterar .leiComplementar .leiOrdinaria = true := by decide
example : conflitoParagrafoUnico [1, 100, 200] = true := by decide
example : conflitoParagrafoUnico [100, 200] = false := by decide
example : formatacaoArtigoLC95Valida 9 true true = true := by decide
example : formatacaoArtigoLC95Valida 10 true false = true := by decide
example : formatacaoArtigoLC95Valida 9 true false = false := by decide
example : formatacaoArtigoLC95Valida 10 true true = false := by decide
example : formatacaoArtigoLC95Valida 1 false true = false := by decide
example : paragrafoNumeradoIsolado [100] [] = true := by decide
example : paragrafoNumeradoIsolado [1] [] = false := by decide
example : paragrafoNumeradoIsolado [200] [100] = false := by decide
example : paragrafoNumeradoIsolado [100, 200] [] = false := by decide
example : revogacaoDuplicada 20100510 20150801 = true := by decide
example : remissaoFutura 20100510 20150801 = true := by decide
example : somaConfere 100000 [40000, 50000] = false := by decide
example : somaConfere 100000 [40000, 60000] = true := by decide
example : publicacaoAnteriorSancao 20200510 20200501 = true := by decide
example : vigenciaAnteriorSancao ⟨20160201, 20160218, 20160218, false⟩ = true := by decide
example : vigenciaAnteriorSancao ⟨20160201, 20160218, 20160218, true⟩ = false := by decide
example : vigenciaAnteriorSancao ⟨20130501, 20130511, 20130422, false⟩ = false := by decide
example : vigenciaAnteriorSancao ⟨20160218, 20160218, 20160218, false⟩ = false := by decide
example : vigenciaAnteriorSancao ⟨20160230, 20160318, 20160318, false⟩ = false := by decide
example : clausulaRevogacaoGenericaProibida 20050101 = true := by decide
example : clausulaRevogacaoGenericaProibida 19950101 = false := by decide
example : violaVedacaoSalarioMinimo ⟨20230316, .indexadorAuxilioBolsaTaxa, 1000⟩ = true := by decide
example : violaVedacaoSalarioMinimo ⟨19881005, .indexadorAuxilioBolsaTaxa, 10000⟩ = true := by decide
example : violaVedacaoSalarioMinimo ⟨19881004, .indexadorAuxilioBolsaTaxa, 10000⟩ = false := by decide
example : violaVedacaoSalarioMinimo ⟨20230316, .pisoRemuneratorioConstitucional, 10000⟩ = false := by decide
example : violaVedacaoSalarioMinimo ⟨20230316, .criterioRendaAssistencial, 30000⟩ = false := by decide
example : violaVedacaoSalarioMinimo ⟨20230316, .multaAdministrativa, 50000⟩ = false := by decide
example : violaVedacaoSalarioMinimo ⟨20230316, .indexadorAuxilioBolsaTaxa, 0⟩ = false := by decide
example : faixaOrdenada 10000 50000 = true := by decide
example : faixaOrdenada 25000 25000 = true := by decide
example : faixaOrdenada 50000 10000 = false := by decide
example : faixasCompativeis 10000 50000 30000 80000 = true := by decide
example : faixasCompativeis 10000 50000 50000 80000 = true := by decide
example : faixasCompativeis 10000 50000 60000 80000 = false := by decide
example : ehAnoEleitoralMunicipal 2000 = true := by decide
example : ehAnoEleitoralMunicipal 2020 = true := by decide
example : ehAnoEleitoralMunicipal 2021 = false := by decide
example : ehAnoEleitoralMunicipal 1996 = false := by decide
example : fimMandatoMunicipal 2020 = 20201231 := by decide
example : fimMandatoMunicipal 2021 = 20241231 := by decide
example : fimMandatoMunicipal 2024 = 20241231 := by decide
example : dentroUltimos180DiasMandato 20200704 = false := by decide
example : dentroUltimos180DiasMandato 20200705 = true := by decide
example : dentroUltimos180DiasMandato 20201008 = true := by decide
example : dentroUltimos180DiasMandato 20201231 = true := by decide
example : dentroUltimos180DiasMandato 20120627 = false := by decide
example : violaLrfArt21 { dataSancao := 20201008, dataEficacia := 20210101, valorAnteriorCentavos := 2600000, valorNovoCentavos := 2653560 } = true := by decide
example : violaLrfArt21 { dataSancao := 20201008, dataEficacia := 20210101, valorAnteriorCentavos := 2600000, valorNovoCentavos := 2600000 } = false := by decide
example : violaLrfArt21 { dataSancao := 20000926, dataEficacia := 20010101, valorAnteriorCentavos := 955000, valorNovoCentavos := 900000 } = false := by decide
example : violaLrfArt21 { dataSancao := 20200527, dataEficacia := 20210101, valorAnteriorCentavos := 2600000, valorNovoCentavos := 2653560 } = false := by decide
example : violaLrfArt21 { dataSancao := 20200528, dataEficacia := 20210101, valorAnteriorCentavos := 2600000, valorNovoCentavos := 2653560 } = true := by decide
example : violaLrfArt21 { dataSancao := 20240603, dataEficacia := 20250101, valorAnteriorCentavos := 2653560, valorNovoCentavos := 3211500 } = true := by decide
example : violaLrfArt21 { dataSancao := 20160603, dataEficacia := 20170101, valorAnteriorCentavos := 1477740, valorNovoCentavos := 2600000 } = false := by decide
example : colisaoMesmaData
    ⟨10352, 20210629, 42, "livro.2:titulo.II:capitulo.III", .altera, false⟩
    ⟨10353, 20210629, 42, "livro.2:titulo.II:capitulo.III", .altera, false⟩ = true := by decide
example : colisaoMesmaData
    ⟨10352, 20210629, 42, "art.10", .altera, false⟩
    ⟨10353, 20210629, 42, "art.11", .altera, false⟩ = false := by decide
example : colisaoMesmaData
    ⟨10352, 20210629, 42, "art.10", .altera, false⟩
    ⟨10353, 20210629, 42, "art.10", .altera, true⟩ = false := by decide
example : colisaoMesmaData
    ⟨10352, 20210629, 42, "art.10", .altera, false⟩
    ⟨10353, 20210630, 42, "art.10", .altera, false⟩ = false := by decide
example : autocontradicaoMesmoAto
    ⟨500, 20210629, 42, "art.10", .altera, false⟩
    ⟨500, 20210629, 42, "art.10", .revoga, false⟩ = true := by decide
example : autocontradicaoMesmoAto
    ⟨500, 20210629, 42, "art.10:caput", .altera, false⟩
    ⟨500, 20210629, 42, "art.10:inc.III", .revoga, false⟩ = false := by decide
example : colisaoNormativaSimultanea
    ⟨10352, 20210629, 42, "art.10", .altera, false⟩
    ⟨10353, 20210629, 42, "art.10", .revoga, false⟩ = true := by decide
example : ({ artigo := 100, paragrafo := 0, inciso := 0, alinea := 0 } : CaminhoDispositivo).valido = true := by decide
example : ({ artigo := 100, paragrafo := 1, inciso := 200, alinea := 100 } : CaminhoDispositivo).valido = true := by decide
example : ({ artigo := 100, paragrafo := 0, inciso := 0, alinea := 100 } : CaminhoDispositivo).valido = false := by decide
example : ({ artigo := 0, paragrafo := 100, inciso := 0, alinea := 0 } : CaminhoDispositivo).valido = false := by decide
example : remissaoDispositivoDuplicadoValida
    { artigo := 100, paragrafo := 0, inciso := 200, alinea := 0 }
    { caminho := { artigo := 100, paragrafo := 0, inciso := 200, alinea := 0 }, pos1 := 1, pos2 := 4 } = true := by decide
example : remissaoDispositivoDuplicadoValida
    { artigo := 100, paragrafo := 0, inciso := 200, alinea := 0 }
    { caminho := { artigo := 100, paragrafo := 0, inciso := 200, alinea := 0 }, pos1 := 4, pos2 := 4 } = false := by decide
example : anexoAusente
    { textoCompleto := true, anexosReferenciados := ["ANEXO I"], anexosPresentes := [] }
    "ANEXO I" := by decide
example : ¬ anexoAusente
    { textoCompleto := false, anexosReferenciados := ["ANEXO I"], anexosPresentes := [] }
    "ANEXO I" := by decide
example : ¬ anexoAusente
    { textoCompleto := true, anexosReferenciados := ["ANEXO I"], anexosPresentes := ["ANEXO I"] }
    "ANEXO I" := by decide
example : ¬ anexoAusente
    { textoCompleto := true, anexosReferenciados := ["ANEXO II"], anexosPresentes := [] }
    "ANEXO I" := by decide
example : creditoIlegal { ehLoa := false, tetoCentavos := none, fonte := .ausente } := by decide
example : creditoIlegal { ehLoa := false, tetoCentavos := none, fonte := .dotacaoGenerica } := by decide
example : creditoIlegal { ehLoa := false, tetoCentavos := some 6000000, fonte := .delegadaDecreto } := by decide
example : creditoIlegal { ehLoa := false, tetoCentavos := some 10000000, fonte := .art43Especificada 8000000 } := by decide
example : ¬ creditoIlegal { ehLoa := true, tetoCentavos := none, fonte := .ausente } := by decide
example : ¬ creditoIlegal { ehLoa := false, ehExtraordinario := true, tetoCentavos := none, fonte := .ausente } := by decide
example : ¬ creditoIlegal { ehLoa := false, tetoCentavos := some 10000000, fonte := .art43Especificada 10000000 } := by decide
example : ¬ creditoIlegal { ehLoa := false, tetoCentavos := some 10000000, fonte := .art43Especificada 12000000 } := by decide
example : violaReservaLegal { materia := .fixacaoMultaSemFaixa, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := false } := by decide
example : violaReservaLegal { materia := .reducaoTributaria, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := false } := by decide
example : violaReservaLegal { materia := .atualizacaoTabelaIptuSemIndice, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := false } := by decide
example : ¬ violaReservaLegal { materia := .atualizacaoTabelaIptuSemIndice, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := true } := by decide
example : ¬ violaReservaLegal { materia := .fixacaoMultaSemFaixa, instrumento := .leiOrdinaria, possuiLimiteInflacaoOuFaixaLegal := false } := by decide
example : comandoDivergente ⟨12200, 8800, "Art. 1º O Art. 122 passa a vigorar:", "Art. 88."⟩ := by decide
example : ¬ comandoDivergente ⟨12200, 12200, "Art. 1º O Art. 122 passa a vigorar:", "Art. 122."⟩ := by decide

-- Anterioridade e irretroatividade tributária (CF/88 art. 150, III, a/b/c e § 1º)
example : diasEntre (Data.mk 2003 12 22) (Data.mk 2004 1 1) = 10 := by decide
example : diasEntre (Data.mk 2020 2 28) (Data.mk 2020 3 1) = 2 := by decide
example : diasEntre (Data.mk 2021 2 28) (Data.mk 2021 3 1) = 1 := by decide
example : diasEntre (Data.mk 2021 1 1) (Data.mk 2021 4 1) = 90 := by decide
example : diasEntre (Data.mk 2020 1 1) (Data.mk 2020 4 1) = 91 := by decide

-- LO 5174/2020 (PGV IPTU publicada em 24/04/2020 com efeitos em 01/01/2020): viola irretroatividade e anual
example : violaIrretroatividade ⟨Data.mk 2020 4 24, Data.mk 2020 1 1, .iptuBaseCalculo, true⟩ := by decide
example : violaAnterioridadeAnual ⟨Data.mk 2020 4 24, Data.mk 2020 1 1, .iptuBaseCalculo, true⟩ := by decide
example : ¬ violaNoventena ⟨Data.mk 2020 4 24, Data.mk 2020 1 1, .iptuBaseCalculo, true⟩ := by decide

-- LO 4823/2015 (PGV IPTU em 23/12/2015 com efeitos em 01/01/2016): válida (art. 150, § 1º)
example : ¬ violaAnterioridadeOuIrretroatividade ⟨Data.mk 2015 12 23, Data.mk 2016 1 1, .iptuBaseCalculo, true⟩ := by decide

-- LC 36/2003 (ISSQN em 22/12/2003 com efeitos em 01/01/2004): viola noventena (10 dias após EC 42/2003)
example : violaNoventena ⟨Data.mk 2003 12 22, Data.mk 2004 1 1, .issqn, true⟩ := by decide
example : ¬ violaAnterioridadeAnual ⟨Data.mk 2003 12 22, Data.mk 2004 1 1, .issqn, true⟩ := by decide

-- Pré-EC 42/2003 (18/12/2003 com efeitos em 01/01/2004): noventena ainda não vigia
example : ¬ violaAnterioridadeOuIrretroatividade ⟨Data.mk 2003 12 18, Data.mk 2004 1 1, .contribuicao, true⟩ := by decide

-- Lei exclusivamente desonerativa (ex.: LC 124/2020): nunca viola
example : ¬ violaAnterioridadeOuIrretroatividade ⟨Data.mk 2020 12 10, Data.mk 2020 12 10, .taxa, false⟩ := by decide

-- Fronteira exata da noventena: 89 dias viola, 90 dias (em exercício seguinte) respeita
example : violaNoventena ⟨Data.mk 2023 10 4, Data.mk 2024 1 1, .taxa, true⟩ := by decide
example : ¬ violaAnterioridadeOuIrretroatividade ⟨Data.mk 2023 10 3, Data.mk 2024 1 1, .taxa, true⟩ := by decide

end BrLaw.Regras
