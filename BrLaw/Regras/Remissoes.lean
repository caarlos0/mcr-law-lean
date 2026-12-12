import BrLaw.Historico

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

/-- Revogação duplicada: a mesma norma sofre segunda revogação integral em data posterior. -/
def revogacaoDuplicada (primeira segunda : Dia) : Bool :=
  primeira != 0 && segunda != 0 && primeira < segunda

/-- Remissão futura: norma promulgada em `dataOrigem` cita norma promulgada depois (`dataAlvo`). -/
def remissaoFutura (dataOrigem dataAlvo : Dia) : Bool :=
  dataOrigem != 0 && dataAlvo != 0 && dataOrigem < dataAlvo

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

end BrLaw.Regras
