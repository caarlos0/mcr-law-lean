import BrLaw.Historico

namespace BrLaw.Regras

/-- Data de entrada em vigor da LC 95/1998 (28/05/1998; vacatio legis de 90 dias após publicação em 27/02/1998). -/
def inicioVigenciaLC95 : Dia := 19980528

/-- LC 95/1998, art. 10, I: artigos usam abreviatura `Art.`, ordinal até o 9º e cardinal a partir do 10. -/
def formatacaoArtigoLC95Valida (numero : Nat) (usaPrefixoArt : Bool) (usaOrdinal : Bool) : Bool :=
  if !usaPrefixoArt then false
  else if numero == 0 then false
  else if numero ≤ 9 then usaOrdinal
  else !usaOrdinal

/-- Data de entrada em vigor da LC 107/2001 (27/04/2001), que vedou cláusula genérica (LC 95/1998, art. 9º). -/
def inicioVedacaoRevogacaoGenerica : Dia := 20010427

/-- Norma promulgada a partir de 27/04/2001 não pode usar "revogam-se as disposições em contrário". -/
def clausulaRevogacaoGenericaProibida (dataNorma : Dia) : Bool :=
  dataNorma ≥ inicioVedacaoRevogacaoGenerica

end BrLaw.Regras
