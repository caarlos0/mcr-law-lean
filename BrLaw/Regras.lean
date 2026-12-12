import BrLaw.Model
import BrLaw.Historico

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

/-- Grau hierárquico de espécies normativas municipais. -/
inductive Hierarquia where
  | leiOrdinaria
  | leiComplementar
  | leiOrganica
deriving Repr, DecidableEq

def Hierarquia.nivel : Hierarquia → Nat
  | .leiOrdinaria => 1
  | .leiComplementar => 2
  | .leiOrganica => 3

/-- Uma norma só pode alterar ou revogar outra de hierarquia igual ou inferior. -/
def podeAlterar (origem alvo : Hierarquia) : Bool :=
  origem.nivel ≥ alvo.nivel

/-- Conflito da LC 95/1998, art. 10, II: `Parágrafo único` (1) coexistindo com `§ nº` (≥ 100). -/
def conflitoParagrafoUnico (ps : List Desig) : Bool :=
  ps.contains 1 && ps.any (fun p => p ≥ 100)

/-- Data de entrada em vigor da LC 95/1998 (28/05/1998; vacatio legis de 90 dias após publicação em 27/02/1998). -/
def inicioVigenciaLC95 : Dia := 19980528

/-- LC 95/1998, art. 10, I: artigos usam abreviatura `Art.`, ordinal até o 9º e cardinal a partir do 10. -/
def formatacaoArtigoLC95Valida (numero : Nat) (usaPrefixoArt : Bool) (usaOrdinal : Bool) : Bool :=
  if !usaPrefixoArt then false
  else if numero == 0 then false
  else if numero ≤ 9 then usaOrdinal
  else !usaOrdinal

/-- LC 95/1998, art. 10, II: artigo com um único parágrafo ativo e sem outros parágrafos numerados
(inclusive revogados/vetados) deve usar `Parágrafo único` em vez de `§ 1º`. -/
def paragrafoNumeradoIsolado (ativos : List Desig) (revogados : List Desig) : Bool :=
  revogados.isEmpty && !ativos.contains 1 && ativos == [100]

/-- Revogação duplicada: a mesma norma sofre segunda revogação integral em data posterior. -/
def revogacaoDuplicada (primeira segunda : Dia) : Bool :=
  primeira != 0 && segunda != 0 && primeira < segunda

/-- Remissão futura: norma promulgada em `dataOrigem` cita norma promulgada depois (`dataAlvo`). -/
def remissaoFutura (dataOrigem dataAlvo : Dia) : Bool :=
  dataOrigem != 0 && dataAlvo != 0 && dataOrigem < dataAlvo

/-- Aritmética em centavos (Lei 4.320/1964, art. 43): soma das parcelas igual ao total declarado. -/
def somaConfere (declarado : Nat) (parcelas : List Nat) : Bool :=
  parcelas.foldl (· + ·) 0 == declarado

/-- Publicação registrada antes da sanção da norma. -/
def publicacaoAnteriorSancao (dataSancao dataPublicacao : Dia) : Bool :=
  dataSancao != 0 && dataPublicacao != 0 && dataPublicacao < dataSancao

/-- Cláusula de vigência com data fixa comparada à sanção no catálogo e à assinatura interna no texto. -/
structure ClausulaVigenciaFixa where
  dataVigencia : Dia
  dataSancaoCatalogo : Dia
  dataAssinaturaTexto : Dia
  declaraRetroatividade : Bool
deriving Repr, DecidableEq

/-- Vigência com data fixa estritamente anterior à sanção no catálogo e à assinatura interna,
    sem declaração expressa de efeitos retroativos (LINDB art. 1º; LC 95/1998 art. 8º; CF/88 art. 5º, XXXVI). -/
def vigenciaAnteriorSancao (v : ClausulaVigenciaFixa) : Bool :=
  !v.declaraRetroatividade &&
  dataValidaDia v.dataVigencia &&
  dataValidaDia v.dataSancaoCatalogo &&
  dataValidaDia v.dataAssinaturaTexto &&
  v.dataVigencia < v.dataSancaoCatalogo &&
  v.dataVigencia < v.dataAssinaturaTexto

/-- Data de entrada em vigor da LC 107/2001 (27/04/2001), que vedou cláusula genérica (LC 95/1998, art. 9º). -/
def inicioVedacaoRevogacaoGenerica : Dia := 20010427

/-- Norma promulgada a partir de 27/04/2001 não pode usar "revogam-se as disposições em contrário". -/
def clausulaRevogacaoGenericaProibida (dataNorma : Dia) : Bool :=
  dataNorma ≥ inicioVedacaoRevogacaoGenerica

/-- Data de promulgação da Constituição Federal de 1988 (05/10/1988), que vedou a vinculação
    do salário mínimo para qualquer fim (CF/88, art. 7º, IV, parte final; Súmula Vinculante nº 4/STF). -/
def inicioVedacaoSalarioMinimo : Dia := 19881005

/-- Finalidade do emprego do salário mínimo em dispositivo normativo. -/
inductive UsoSalarioMinimo where
  | pisoRemuneratorioConstitucional
  | criterioRendaAssistencial
  | multaAdministrativa
  | indexadorAuxilioBolsaTaxa
deriving Repr, DecidableEq

/-- Fatos estruturados de uma norma que referencia o salário mínimo. -/
structure NormaIndexacaoSM where
  dataNorma : Dia
  uso : UsoSalarioMinimo
  multiplicadorBps : Nat
deriving Repr, DecidableEq

/-- CF/88, art. 7º, IV (parte final) e Súmula Vinculante nº 4/STF (excluída a multa administrativa
    em múltiplos do salário mínimo, admitida pelo STF no Tema 1.244 / ARE 1409059):
    norma editada a partir de 05/10/1988 não pode usar o salário mínimo como indexador de
    remuneração, bolsa, auxílio, subsídio ou taxa (`multiplicadorBps > 0`). -/
def violaVedacaoSalarioMinimo (n : NormaIndexacaoSM) : Bool :=
  n.dataNorma ≥ inicioVedacaoSalarioMinimo &&
  n.uso == .indexadorAuxilioBolsaTaxa &&
  n.multiplicadorBps > 0

/-- Faixa de multa ordenada (valores em inteiros escalados com 2 casas decimais): `minVal ≤ maxVal`. -/
def faixaOrdenada (minVal maxVal : Nat) : Bool :=
  minVal ≤ maxVal

/-- Compatibilidade entre duas faixas ordenadas na mesma unidade: sobreposição inclusiva
    (`max lo1 lo2 ≤ min hi1 hi2`). -/
def faixasCompativeis (lo1 hi1 lo2 hi2 : Nat) : Bool :=
  faixaOrdenada lo1 hi1 && faixaOrdenada lo2 hi2 && max lo1 lo2 ≤ min hi1 hi2

/-! ## Anterioridade e irretroatividade tributária (CF/88 art. 150, III, a/b/c, § 1º; CTN art. 104) -/

/-- Espécie tributária municipal relevante para as exceções constitucionais do art. 150, § 1º. -/
inductive EspecieTributo where
  | iptuBaseCalculo
  | iptuAliquota
  | issqn
  | itbi
  | taxa
  | contribuicao
deriving Repr, DecidableEq

/-- Data gregoriana estruturada para regras tributárias temporais. -/
structure Data where
  ano : Nat
  mes : Nat
  dia : Nat
deriving Repr, DecidableEq

/-- `true` se `d` é uma data válida no calendário gregoriano (com `ano > 0`). -/
def Data.valida (d : Data) : Bool :=
  d.ano > 0 && BrLaw.Texto.dataValida d.dia d.mes d.ano

/-- Converte `Data` para `Dia` (`aaaammdd`). -/
def Data.paraDia (d : Data) : Dia :=
  d.ano * 10000 + d.mes * 100 + d.dia

/-- Converte `Dia` (`aaaammdd`) para `Data` quando válida. -/
def Data.deDia? (d : Dia) : Option Data :=
  if BrLaw.dataValidaDia d then
    some { ano := d / 10000, mes := (d / 100) % 100, dia := d % 100 }
  else
    none

instance : LT Data where
  lt a b := a.paraDia < b.paraDia

instance : LE Data where
  le a b := a.paraDia ≤ b.paraDia

instance (a b : Data) : Decidable (a < b) :=
  inferInstanceAs (Decidable (a.paraDia < b.paraDia))

instance (a b : Data) : Decidable (a ≤ b) :=
  inferInstanceAs (Decidable (a.paraDia ≤ b.paraDia))

private def diasAntesDoMes (mes ano : Nat) : Nat :=
  let bi := if BrLaw.Texto.bissexto ano then 1 else 0
  match mes with
  | 1 => 0
  | 2 => 31
  | 3 => 59 + bi
  | 4 => 90 + bi
  | 5 => 120 + bi
  | 6 => 151 + bi
  | 7 => 181 + bi
  | 8 => 212 + bi
  | 9 => 243 + bi
  | 10 => 273 + bi
  | 11 => 304 + bi
  | 12 => 334 + bi
  | _ => 0

/-- Número de dias desde a época gregoriana proleptica (`0001-01-01`). -/
def diasDesdeEpoca (d : Data) : Nat :=
  let y := d.ano - 1
  let diasAnos := y * 365 + y / 4 - y / 100 + y / 400
  diasAnos + diasAntesDoMes d.mes d.ano + d.dia

/-- Dias corridos entre `inicio` e `fim` (`0` quando `fim ≤ inicio`). -/
def diasEntre (inicio fim : Data) : Nat :=
  diasDesdeEpoca fim - diasDesdeEpoca inicio

/-- Data de promulgação da Constituição Federal de 1988 (05/10/1988). -/
def inicioConstituicao1988 : Data := Data.mk 1988 10 5

/-- Data de entrada em vigor da EC 42/2003 (19/12/2003), que introduziu a noventena
    no art. 150, III, `c` da CF/88. -/
def inicioNoventenaEC42 : Data := Data.mk 2003 12 19

/-- Norma tributária municipal analisada sob o art. 150, III, da CF/88. -/
structure NormaTributaria where
  publicacao : Data
  efeitos : Data
  especie : EspecieTributo
  oneraContribuinte : Bool
deriving Repr, DecidableEq

/-- CF/88 art. 150, III, `a`: vedação à cobrança com efeitos anteriores à publicação. -/
def violaIrretroatividade (n : NormaTributaria) : Prop :=
  n.oneraContribuinte = true ∧
  n.publicacao.valida = true ∧
  n.efeitos.valida = true ∧
  n.efeitos < n.publicacao

instance (n : NormaTributaria) : Decidable (violaIrretroatividade n) := by
  unfold violaIrretroatividade
  infer_instance

/-- CF/88 art. 150, III, `b`: anterioridade de exercício financeiro (efeitos no mesmo ano ou anterior). -/
def violaAnterioridadeAnual (n : NormaTributaria) : Prop :=
  n.oneraContribuinte = true ∧
  n.publicacao.valida = true ∧
  n.efeitos.valida = true ∧
  n.efeitos.ano ≤ n.publicacao.ano

instance (n : NormaTributaria) : Decidable (violaAnterioridadeAnual n) := by
  unfold violaAnterioridadeAnual
  infer_instance

/-- CF/88 art. 150, III, `c` e § 1º (EC 42/2003): anterioridade nonagesimal de 90 dias,
    excetuada a fixação da base de cálculo do IPTU (Planta Genérica de Valores). -/
def violaNoventena (n : NormaTributaria) : Prop :=
  n.oneraContribuinte = true ∧
  n.publicacao.valida = true ∧
  n.efeitos.valida = true ∧
  n.especie ≠ .iptuBaseCalculo ∧
  inicioNoventenaEC42 ≤ n.publicacao ∧
  diasEntre n.publicacao n.efeitos < 90

instance (n : NormaTributaria) : Decidable (violaNoventena n) := by
  unfold violaNoventena
  infer_instance

/-- Violação a qualquer das garantias do art. 150, III, `a`, `b` ou `c` da CF/88. -/
def violaAnterioridadeOuIrretroatividade (n : NormaTributaria) : Prop :=
  violaIrretroatividade n ∨ violaAnterioridadeAnual n ∨ violaNoventena n

instance (n : NormaTributaria) : Decidable (violaAnterioridadeOuIrretroatividade n) := by
  unfold violaAnterioridadeOuIrretroatividade
  infer_instance

/-- Operação normativa sobre um dispositivo específico de uma norma-alvo. -/
inductive OpNormativa where
  | altera
  | revoga
deriving Repr, DecidableEq

/-- Ação normativa sobre um dispositivo específico (`dispositivo` normalizado no mesmo nível estrutural),
    com sua data efetiva de entrada em vigor (`dataVigencia`). -/
structure AcaoDispositivo where
  normaId : Nat
  dataVigencia : Dia
  alvoId : Nat
  dispositivo : String
  op : OpNormativa
  revogaOutra : Bool
deriving Repr, DecidableEq

/-- LINDB art. 2º, § 1º; LC 95/1998 arts. 9º e 12: duas normas distintas que entram em vigor na mesma
    data atuam sobre o mesmo dispositivo da mesma norma-alvo (com ao menos uma alteração) sem que uma
    revogue expressamente a outra. -/
def colisaoMesmaData (a b : AcaoDispositivo) : Bool :=
  a.normaId != 0 &&
  b.normaId != 0 &&
  a.normaId != b.normaId &&
  a.dataVigencia != 0 &&
  a.dataVigencia == b.dataVigencia &&
  a.alvoId != 0 &&
  a.alvoId == b.alvoId &&
  !a.dispositivo.isEmpty &&
  a.dispositivo == b.dispositivo &&
  (a.op == .altera || b.op == .altera) &&
  !a.revogaOutra &&
  !b.revogaOutra

/-- LC 95/1998 arts. 9º e 12: o mesmo ato normativo simultaneamente altera e revoga o mesmo dispositivo
    no mesmo nível estrutural da mesma norma-alvo. -/
def autocontradicaoMesmoAto (a b : AcaoDispositivo) : Bool :=
  a.normaId != 0 &&
  a.normaId == b.normaId &&
  a.alvoId != 0 &&
  a.alvoId == b.alvoId &&
  !a.dispositivo.isEmpty &&
  a.dispositivo == b.dispositivo &&
  a.op != b.op

/-- Colisão normativa simultânea: colisão na mesma data entre atos distintos ou autocontradição no mesmo ato. -/
def colisaoNormativaSimultanea (a b : AcaoDispositivo) : Bool :=
  colisaoMesmaData a b || autocontradicaoMesmoAto a b

/-- Caminho estrutural de um dispositivo (artigo obrigatório; parágrafo, inciso e alínea opcionais).
    `paragrafo = 0` indica ausência ou `caput` quando há inciso; `paragrafo = 1` indica `parágrafo único`. -/
structure CaminhoDispositivo where
  artigo : Desig
  paragrafo : Desig
  inciso : Desig
  alinea : Desig
deriving Repr, DecidableEq

private def sufixoValido (d : Desig) : Bool :=
  d % 100 ≤ 26

/-- Forma válida de `CaminhoDispositivo`: artigo obrigatório (≥ 100), parágrafo 0/1/≥100,
    inciso 0/≥100, alínea 0 ou 100..2626 exigindo inciso presente, e sufixos em 0..26. -/
def CaminhoDispositivo.valido (c : CaminhoDispositivo) : Bool :=
  c.artigo ≥ 100 && sufixoValido c.artigo &&
  (c.paragrafo == 0 || c.paragrafo == 1 || (c.paragrafo ≥ 100 && sufixoValido c.paragrafo)) &&
  (c.inciso == 0 || (c.inciso ≥ 100 && sufixoValido c.inciso)) &&
  (c.alinea == 0 || (c.inciso != 0 && c.alinea ≥ 100 && c.alinea / 100 ≤ 26 && sufixoValido c.alinea))

/-- Testemunha estrutural de duas ocorrências distintas e ordenadas de um dispositivo alvo. -/
structure TestemunhaDuplicidadeAlvo where
  caminho : CaminhoDispositivo
  pos1 : Nat
  pos2 : Nat
deriving Repr, DecidableEq

/-- Validação estrutural de remissão a dispositivo duplicado: caminhos iguais e válidos,
    com duas posições distintas e ordenadas (`pos1 < pos2`). -/
def remissaoDispositivoDuplicadoValida
    (caminhoCitado : CaminhoDispositivo) (alvo : TestemunhaDuplicidadeAlvo) : Bool :=
  caminhoCitado.valido && caminhoCitado == alvo.caminho && alvo.pos1 < alvo.pos2

/-- Estrutura formal de uma norma para verificação de anexos obrigatórios
    (CF/88 art. 37, caput; LINDB art. 1º; LC 95/1998 art. 3º). -/
structure NormaComAnexos where
  textoCompleto : Bool
  anexosReferenciados : List String
  anexosPresentes : List String
deriving Repr, DecidableEq

/-- Proposição formal decidível: norma com texto completo referencia o anexo `a`
    ausente dos anexos presentes no ato publicado. -/
def anexoAusente (n : NormaComAnexos) (a : String) : Prop :=
  n.textoCompleto = true ∧ a ∈ n.anexosReferenciados ∧ a ∉ n.anexosPresentes

instance (n : NormaComAnexos) (a : String) : Decidable (anexoAusente n a) := by
  unfold anexoAusente
  infer_instance

/-- Modalidade de indicação de fonte de recursos para abertura de crédito adicional
    (CF/88, art. 167, V e VII; Lei Federal nº 4.320/1964, art. 43, § 1º). -/
inductive FonteCredito where
  | ausente
  | delegadaDecreto
  | dotacaoGenerica
  | art43Especificada (valorCoberturaCentavos : Nat)
deriving Repr, DecidableEq

/-- Autorização legal de crédito adicional (suplementar ou especial).
    Exclui LOAs (CF/88, art. 165, § 8º) e créditos extraordinários de calamidade/guerra
    (CF/88, art. 167, § 3º). -/
structure CreditoAdicionalLegal where
  ehLoa : Bool
  ehExtraordinario : Bool := false
  tetoCentavos : Option Nat
  fonte : FonteCredito
deriving Repr, DecidableEq

/-- Nulidade orçamentária de crédito adicional (CF/88, art. 167, V e VII; Lei 4.320/1964, art. 43, § 1º):
    não sendo LOA nem crédito extraordinário, é ilegal se (i) sem teto monetário (`tetoCentavos = none`),
    (ii) sem fonte legal do art. 43 (ausente, delegada a decreto ou dotação genérica), ou
    (iii) cobertura declarada inferior ao teto autorizado (`cob < teto`). -/
def creditoIlegal (c : CreditoAdicionalLegal) : Prop :=
  c.ehLoa = false ∧ c.ehExtraordinario = false ∧
  (c.tetoCentavos = none ∨
    match c.fonte with
    | .ausente | .delegadaDecreto | .dotacaoGenerica => True
    | .art43Especificada cob =>
      match c.tetoCentavos with
      | some teto => cob < teto
      | none => True)

instance (c : CreditoAdicionalLegal) : Decidable (creditoIlegal c) := by
  unfold creditoIlegal
  cases h : c.fonte with
  | ausente => dsimp; infer_instance
  | delegadaDecreto => dsimp; infer_instance
  | dotacaoGenerica => dsimp; infer_instance
  | art43Especificada cob =>
    cases ht : c.tetoCentavos with
    | none => dsimp; infer_instance
    | some teto => dsimp; infer_instance

/-- Espécie normativa empregada para veicular a norma delegada. -/
inductive EspecieNormativa where
  | decreto
  | leiOrdinaria
  | leiComplementar
  | leiOrganica
deriving Repr, DecidableEq

/-- Matérias submetidas à reserva legal estrita (CF/88 art. 5º, II; art. 150, I e § 6º;
    CTN art. 97, II, V e VI; Súmula 160/STJ). -/
inductive MateriaReservaLegal where
  | fixacaoMultaSemFaixa
  | reducaoTributaria
  | atualizacaoTabelaIptuSemIndice
deriving Repr, DecidableEq

/-- Cláusula legal de delegação normativa avaliada sob a reserva legal estrita. -/
structure ClausulaDelegacao where
  materia : MateriaReservaLegal
  instrumento : EspecieNormativa
  possuiLimiteInflacaoOuFaixaLegal : Bool
deriving Repr, DecidableEq

/-- Viola a reserva legal estrita a delegação de matéria reservada a Decreto sem faixa legal
    (piso/teto) ou teto vinculado a índice oficial de correção monetária. -/
def violaReservaLegal (c : ClausulaDelegacao) : Prop :=
  c.instrumento = .decreto ∧ c.possuiLimiteInflacaoOuFaixaLegal = false

instance (c : ClausulaDelegacao) : Decidable (violaReservaLegal c) := by
  unfold violaReservaLegal
  infer_instance

/-- Comando alterador de artigo singular e o artigo transcrito imediatamente abaixo
    (LC 95/1998, art. 12, III; CF/88, art. 5º, caput e XXXVI). -/
structure ComandoAlterador where
  artComando : Desig
  artTranscrito : Desig
  textoComando : String
  textoTranscrito : String
deriving Repr, DecidableEq

/-- Divergência entre o dispositivo declarado no comando alterador e o dispositivo transcrito. -/
def comandoDivergente (c : ComandoAlterador) : Prop :=
  c.artComando ≠ c.artTranscrito

instance (c : ComandoAlterador) : Decidable (comandoDivergente c) := by
  unfold comandoDivergente
  infer_instance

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
