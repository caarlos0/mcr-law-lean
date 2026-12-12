import BrLaw.Historico

namespace BrLaw.Regras

/-- Data de entrada em vigor da LC 101/2000 (LRF): 05/05/2000. -/
def inicioVigenciaLRF : Dia := 20000505

/-- Data de entrada em vigor da LC 173/2020 (publicação no DOU em 28/05/2020, art. 11), que inseriu os incisos III e IV no art. 21 da LRF. -/
def inicioVigenciaLC173 : Dia := 20200528

/-- Ano de eleição municipal regular (2000, 2004, 2008, ...). -/
def ehAnoEleitoralMunicipal (ano : Nat) : Bool :=
  ano ≥ 2000 && ano % 4 == 0

/-- Último dia do mandato municipal (31/12 do ano eleitoral que encerra o quadriênio contendo `ano`). -/
def fimMandatoMunicipal (ano : Nat) : Dia :=
  let anoFim := ano + ((4 - ano % 4) % 4)
  anoFim * 10000 + 1231

/-- Verifica se a data está na janela dos últimos 180 dias do mandato municipal
    (`05/07` a `31/12` de ano eleitoral municipal, inclusive). -/
def dentroUltimos180DiasMandato (d : Dia) : Bool :=
  let ano := d / 10000
  dataValidaDia d &&
    ehAnoEleitoralMunicipal ano &&
    d ≥ ano * 10000 + 705 &&
    d ≤ ano * 10000 + 1231

/-- Fatos estruturados de ato normativo que fixa ou majora despesa com pessoal (subsídios). -/
structure AtoPessoalLRF where
  dataSancao : Dia
  dataEficacia : Dia
  valorAnteriorCentavos : Nat
  valorNovoCentavos : Nat
deriving Repr, DecidableEq

/-- LRF (LC 101/2000), art. 21, II (redação original, vigência 05/05/2000):
    nulidade de pleno direito de ato que resulte em aumento da despesa com pessoal
    expedido nos 180 dias anteriores ao final do mandato do titular de Poder ou órgão. -/
def violaLrfArt21IncisoII (ato : AtoPessoalLRF) : Bool :=
  dataValidaDia ato.dataSancao &&
    ato.dataSancao ≥ inicioVigenciaLRF &&
    dentroUltimos180DiasMandato ato.dataSancao &&
    ato.valorNovoCentavos > ato.valorAnteriorCentavos

/-- LRF (LC 101/2000), art. 21, III e IV (redação da LC 173/2020, vigência 28/05/2020):
    nulidade de pleno direito de ato de aumento de despesa com pessoal que preveja parcelas ou
    eficácia em períodos posteriores ao final do mandato. -/
def violaLrfArt21IncisosIIIeIV (ato : AtoPessoalLRF) : Bool :=
  dataValidaDia ato.dataSancao &&
    dataValidaDia ato.dataEficacia &&
    ato.dataSancao ≥ inicioVigenciaLC173 &&
    ato.dataEficacia > fimMandatoMunicipal (ato.dataSancao / 10000) &&
    ato.valorNovoCentavos > ato.valorAnteriorCentavos

/-- Violação combinada do art. 21, II, III e IV da LRF (LC 101/2000). -/
def violaLrfArt21 (ato : AtoPessoalLRF) : Bool :=
  violaLrfArt21IncisoII ato || violaLrfArt21IncisosIIIeIV ato

end BrLaw.Regras
