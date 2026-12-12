import BrLaw.Evidencia.Base
import BrLaw.Evidencia.Estrutura
import BrLaw.Evidencia.Tecnica
import BrLaw.Evidencia.Delegacao
import BrLaw.Evidencia.Salario
import BrLaw.Evidencia.Valores
import BrLaw.Evidencia.Remissoes
import BrLaw.Evidencia.Anexos
import BrLaw.Evidencia.Lrf
import BrLaw.Evidencia.Tributario
import BrLaw.Regras

/-!
# BrLaw.Evidencia: vínculo entre achados formais e texto-fonte exato

Cada achado pode carregar trechos exatos da fonte (`FonteTrecho`) com localização
(offsets em codepoints, linhas ou ponteiro JSON) e hash SHA-256 do snapshot analisado.

Fronteira explícita de verificação:
* O kernel do Lean (`decide +kernel`) prova a decodificação lexical dos trechos citados
  em `FonteTrecho` e o resultado da regra formal sobre os valores decodificados.
* O kernel NÃO busca arquivos externos, NÃO valida SHA-256 nem offsets contra o texto
  completo em disco (isso permanece no pipeline Python), NÃO prova completude da busca
  em toda a norma nem fidelidade de OCR ao documento oficial.
* `DataExtraidaConfere` verifica data por extenso impossível no calendário.
* `PalavraRepetidaExtraidaConfere`, `DuplicadoExtraidoConfere`, `SaltoExtraidoConfere`,
  `CoexistenciaParagrafoUnicoConfere` e `ParagrafoUnicoNumeradoConfere` verificam no
  kernel do Lean a extração a partir de recortes contíguos limitados de `FonteTrecho`.
* `ArtigoFormatacaoLC95Confere` verifica o cabeçalho de artigo (`decodificarCabecalhoArtigoLC95`)
  e o campo canônico `/data` (`decodificarDataSancao`) do mesmo registro de origem com
  violação de `formatacaoArtigoLC95Valida` a partir de `inicioVigenciaLC95`.
* `ClausulaRevogacaoGenericaConfere` verifica a cláusula genérica de revogação no texto-fonte
  (`ehClausulaRevogacaoGenerica`) e o campo canônico `/data` (`decodificarDataSancao`) da mesma
  norma com `clausulaRevogacaoGenericaProibida = true` (LC 107/2001).
* `AnexoNormativoAusenteConfere` verifica a referência expressa ao anexo da própria norma
  (`ehReferenciaAnexoProprio`), o fecho completo com cláusula de vigência e assinatura sem
  marcador de truncamento (`ehFechoNormaCompletoPartes`) e `BrLaw.Regras.anexoAusente`.
* `ComandoAlteradorDivergenteConfere` verifica que ambos os trechos exatos (`textoComando` e
  `textoTranscrito`) ocorrem no mesmo recorte da lei alteradora com `posComando < posTranscrito`,
  sem `Art.` não citado da lei alteradora no intervalo, com comando de artigo singular e prefixo
  explícito `Art.`/`Artigo` na linha transcrita, provando `comandoDivergente`.
* `PublicacaoAnteriorSancaoExtraidaConfere` verifica par canônico `/data` e `/data_publicacao`
  do mesmo registro de catálogo e `publicacaoAnteriorSancao`.
* `PrazoVencidoExtraidoConfere` verifica frase de prazo com verbo gatilho + `/data_publicacao`
  da mesma norma e `prazoVencidoNaPublicacao`.
* `NumeralExtensoDivergenteExtraidoConfere` verifica par numeral/extenso (com `/data` da
  mesma norma quando a moeda histórica depende da janela temporal) e divergência numérica.
* `CreditoAdicionalSomaIncorretaExtraidaConfere` verifica bloco contíguo de crédito adicional
  (cabeçalho, dotações ordenadas e TOTAL igual ao declarado) e `somaConfere = false`.
* `FaixaMultaInvertidaExtraidaConfere` verifica faixa de multa ancorada (extremos e unidade)
  e `faixaOrdenada = false`.
* `RemissaoNormaRevogadaConfere`, `RemissaoFuturaConfere`, `RevogacaoDuplicadaConfere` e
  `RemissaoArtigoRevogadoConfere` decodificam os trechos-fonte e campos de catálogo
  diretamente no kernel antes de avaliar a regra.
* `RegraSobreDadosExtraidos` explicita que o kernel verificou apenas a regra formal
  sobre os dados extraídos, sem prova formal da extração textual.
-/
namespace BrLaw.Evidencia

example : ehFechoNormaCompletoPartes ["Entra em vi", "gor. Prefei", "ta"] = true := by decide +kernel
example : ehFechoNormaCompletoPartes ["Entra em vigor. Prefeita. Down", "load anexo"] = false := by decide +kernel

example : decodificarCitacaoDispositivo "art. 1º desta Lei" =
    some { modo := .internaExplicita, caminho := { artigo := 100, paragrafo := 0, inciso := 0, alinea := 0 } } := by decide
example : decodificarCitacaoDispositivo "parágrafo único do art. 2º da Lei nº 100/2020" =
    some { modo := .nomeada { tipo := .lo, numero := 100, ano := 2020 } none,
           caminho := { artigo := 200, paragrafo := 1, inciso := 0, alinea := 0 } } := by decide
example : decodificarCitacaoDispositivo "inciso II-A do caput do art. 3º da presente Lei" =
    some { modo := .internaExplicita, caminho := { artigo := 300, paragrafo := 0, inciso := 201, alinea := 0 } } := by decide
example : decodificarCitacaoDispositivo "alínea \"a\" do inciso II do § 1º do art. 4º desta Lei" =
    some { modo := .internaExplicita, caminho := { artigo := 400, paragrafo := 100, inciso := 200, alinea := 100 } } := by decide
example : decodificarCitacaoDispositivo "alínea a do art. 4º desta Lei" = none := by decide
example : decodificarCitacaoDispositivo "inciso IIV do art. 4º desta Lei" = none := by decide
example : decodificarCitacaoDispositivo "art. 2º da mesma Lei" = none := by decide

example : decodificarDataExtenso "31 de abril de 2024" = some (31, 4, 2024) := by decide
example : decodificarDataExtenso "31 de Março de 2024" = some (31, 3, 2024) := by decide
example : decodificarDataExtenso "31º de abril de 2024" = some (31, 4, 2024) := by decide
example : decodificarDataExtenso "31/04/2024" = none := by decide
example : decodificarCabecalhoArtigo "Art. 1º Dispõe sobre o tema." = some 100 := by decide
example : decodificarCabecalhoArtigo "Art.\u00a01º Um." = some 100 := by decide
example : decodificarCabecalhoArtigo "Art. 14-A. Texto incluído." = some 1401 := by decide
example : decodificarCabecalhoArtigo "Art. 12-l. Malformado." = none := by decide
example : decodificarCabecalhoArtigo "Art. 1º--A texto." = none := by decide
example : decodificarCabecalhoArtigo "Art. 2º, Par. 1º, Alínea I da Lei 4.320/64" = none := by decide
example : decodificarCabecalhoParagrafo "§ 1º Primeiro." = some 100 := by decide
example : decodificarCabecalhoParagrafo "§ 1º--A texto." = none := by decide
example : decodificarCabecalhoParagrafo "Parágrafo único. Único." = some 1 := by decide
example : decodificarCabecalhoParagrafo "Parágrafo único do art. 2º." = none := by decide
example : decodificarRomanoCanonico "XIV" = some 14 := by decide
example : decodificarRomanoCanonico "CCLXXXVIII" = some 288 := by decide
example : decodificarRomanoCanonico "MMMDCCCLXXXVIII" = some 3888 := by decide
example : decodificarRomanoCanonico "IIV" = none := by decide
example : decodificarCabecalhoInciso "IV - quarto;" = some 400 := by decide
example : decodificarCabecalhoInciso "V- ações;" = some 500 := by decide
example : decodificarCabecalhoInciso "VII-" = some 700 := by decide
example : decodificarCabecalhoInciso "XI- 25 cargos;" = some 1100 := by decide
example : decodificarCabecalhoInciso "V– ações;" = some 500 := by decide
example : decodificarCabecalhoInciso "II-A - acrescido;" = some 201 := by decide
example : decodificarCabecalhoInciso "II-A- acrescido;" = some 201 := by decide
example : decodificarCabecalhoInciso "V-a malformado;" = none := by decide
example : decodificarCabecalhoInciso "V-1 malformado;" = none := by decide
example : decodificarCabecalhoInciso "V-Ab malformado;" = none := by decide
example : decodificarCabecalhoInciso "V-- malformado;" = none := by decide
example : decodificarCabecalhoInciso "IIV- inválido;" = none := by decide
example : decodificarCabecalhoInciso "IIV - inválido;" = none := by decide
example : decodificarCabecalhoInciso "D) ambíguo;" = none := by decide
example : decodificarCabecalhoAlinea "a) primeira;" = some 100 := by decide
example : decodificarCabecalhoAlinea "b-A) segunda;" = some 201 := by decide
example : decodificarCabecalhoAlinea "b- texto;" = none := by decide
example : decodificarCabecalhoAlinea "b-a) malformado;" = none := by decide
example : ¬ SaltoExtraidoConfere
    { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "", sourceId := 1,
      snapshot := "", sha256 := "", inicio := 0, fim := 33, linhaInicio := 1, linhaFim := 4,
      trechoExato := "I - item:\na) Um;\nb)Dois;\nc) Três." }
    .alinea 100 300 := by decide
example : decodificarCabecalhoArtigoLC95 "Art. 10º Dez." = some (10, true, true) := by decide
example : decodificarCabecalhoArtigoLC95 "Art. 1 ° Um." = some (1, true, true) := by decide
example : decodificarCabecalhoArtigoLC95 "Artigo\n7º Quebra." = some (7, false, true) := by decide
example : decodificarCabecalhoArtigoLC95 "Artigo 41- Os recursos" = some (41, false, false) := by decide
example : decodificarClausulaDelegacao
    "Art. 3º A fixação do valor e do procedimento para fiscalização e aplicação da multa serão definidos pelo Poder Executivo Municipal através de Decreto." =
    some { materia := .fixacaoMultaSemFaixa, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := false } := by decide +kernel
example : decodificarClausulaDelegacao
    "§ 4° O Poder Executivo fica autorizado a estabelecer, por Decreto, redução sobre o ISSQN Fixo limitada a 20% (vinte por cento) do tributo." =
    some { materia := .reducaoTributaria, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := false } := by decide +kernel
example : decodificarClausulaDelegacao
    "Art. 20 A atualização do Anexo 11 e Anexo 111 - Tabela de Valores por m2 se fará através de Decreto do Executivo Municipal." =
    some { materia := .atualizacaoTabelaIptuSemIndice, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := false } := by decide +kernel
example : decodificarClausulaDelegacao
    "Art. 2º A atualização monetária da Tabela de Valores por m² se fará por Decreto, limitada ao INPC." =
    some { materia := .atualizacaoTabelaIptuSemIndice, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := true } := by decide +kernel
example : decodificarClausulaDelegacao
    "Art. 5º O valor da multa será fixado por Decreto, observados o mínimo de 10 UFM e o máximo de 100 UFM." =
    some { materia := .fixacaoMultaSemFaixa, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := true } := by decide +kernel
example : decodificarClausulaDelegacao
    "Art. 1º O valor da multa será fixado por Decreto entre 0,5% e 2,5% do valor da operação." =
    some { materia := .fixacaoMultaSemFaixa, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := true } := by decide +kernel
example : decodificarClausulaDelegacao
    "Art. 4º Fica o Poder Executivo autorizado a regulamentar esta Lei por Decreto no prazo de 90 dias." = none := by decide +kernel
example : decodificarClausulaDelegacao
    "Art. 1º É vedado ao Poder Executivo fixar por Decreto o valor da multa." = none := by decide +kernel
example : decodificarClausulaDelegacao
    "Art. 1º O Poder Executivo não poderá fixar por Decreto o valor da multa." = none := by decide +kernel
example : DelegacaoDecretoReservaLegalConfere
    { papel := "clausula_delegacao_decreto", tipoFonte := .textoExtraido, urn := "", sourceId := 10992,
      snapshot := "txt/10992.txt", sha256 := "", inicio := 0, fim := 150, linhaInicio := 1, linhaFim := 2,
      trechoExato := "Art. 3º A fixação do valor e do procedimento para fiscalização e aplicação da multa serão definidos pelo Poder Executivo Municipal através de Decreto." }
    { materia := .fixacaoMultaSemFaixa, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := false } := by decide +kernel
example : ¬ DelegacaoDecretoReservaLegalConfere
    { papel := "clausula_delegacao_decreto", tipoFonte := .textoExtraido, urn := "", sourceId := 10028,
      snapshot := "txt/10028.txt", sha256 := "", inicio := 0, fim := 99, linhaInicio := 1, linhaFim := 1,
      trechoExato := "Art. 2º A atualização monetária da Tabela de Valores por m² se fará por Decreto, limitada ao INPC." }
    { materia := .atualizacaoTabelaIptuSemIndice, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := true } := by decide +kernel
example : decodificarCabecalhoArtigoLC95 "Art. 9º-A Nove A." = some (9, true, true) := by decide
example : decodificarCabecalhoArtigoLC95 "Art. 1o OCR." = none := by decide
example : decodificarCabecalhoArtigoLC95 "Art 9. Bare." = none := by decide

example : decodificarDataSancao "\"data\":\"1998-05-28\"" = some 19980528 := by decide
example : decodificarDataSancao "\"data\":\"2024-02-30\"" = none := by decide

example : ehFormulaSancao "sanciono a seguinte LEI" = true := by decide
example : ehFormulaSancao "sanciono seguinte LEI" = true := by decide
example : ehFormulaSancao "promulgo a seguinte LEI" = true := by decide
example : ehFormulaSancao "aprovou a seguinte LEI" = false := by decide
example : decodificarValorBrl "R$ 26.535,60" = some 2653560 := by decide
example : decodificarValorBrl "R$\n26.000,00" = some 2600000 := by decide
example : decodificarValorBrl "R$7.654,50" = some 765450 := by decide
example : decodificarValorBrl "26.535,60" = none := by decide
example : decodificarDataExtensoDia "1º de janeiro de 2021" = some 20210101 := by decide
example : decodificarDataExtensoDia "1 ° de janeiro de 2021" = some 20210101 := by decide
example : decodificarDataExtensoDia "31 de fevereiro de 2021" = none := by decide

end BrLaw.Evidencia
