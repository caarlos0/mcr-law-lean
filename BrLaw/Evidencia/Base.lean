import BrLaw.Historico

namespace BrLaw.Evidencia

/-- Origem da evidência citada em um achado. -/
inductive TipoFonte where
  | textoExtraido
  | catalogoSapl
  | votacaoSapl
  | configQuorum
deriving Repr, DecidableEq

/-- Nível de verificação da ligação entre o trecho-fonte e os dados usados na regra. -/
inductive ModoExtracao where
  | verificadaNoKernel
  | naoVerificada
deriving Repr, DecidableEq

/-- Trecho exato da fonte com localização e hash SHA-256 do snapshot analisado.
    Para recortes extensos, `trechoPartes` pode transportar o mesmo trecho exato em
    partes UTF-8 limitadas contíguas (exigindo `trechoExato = ""` para evitar ambiguidade). -/
structure FonteTrecho where
  papel : String
  tipoFonte : TipoFonte
  urn : String
  sourceId : Nat
  snapshot : String
  sha256 : String
  trechoExato : String
  inicio : Nat
  fim : Nat
  linhaInicio : Nat
  linhaFim : Nat
  ponteiroJson : String := ""
  trechoPartes : List String := []
deriving Repr, DecidableEq

/-- Retorna as partes UTF-8 canônicas de um `FonteTrecho`, falhando fechado se `trechoExato`
    e `trechoPartes` estiverem ambos preenchidos ou se houver parte vazia em `trechoPartes`. -/
def FonteTrecho.partesTexto (ev : FonteTrecho) : Option (List String) :=
  if ev.trechoPartes.isEmpty then
    some [ev.trechoExato]
  else if ev.trechoExato.isEmpty && ev.trechoPartes.all (fun p => !p.isEmpty) then
    some ev.trechoPartes
  else
    none

def ehEspaco (c : Char) : Bool :=
  c == ' ' || c == '\t' || c == '\n' || c == '\r' || c == Char.ofNat 0xA0

def dividirTokens (s : String) : List String :=
  let rec go (cs : List Char) (cur : List Char) (acc : List String) : List String :=
    match cs with
    | [] =>
      let acc := if cur.isEmpty then acc else String.ofList cur.reverse :: acc
      acc.reverse
    | c :: rest =>
      if ehEspaco c then
        if cur.isEmpty then go rest [] acc
        else go rest [] (String.ofList cur.reverse :: acc)
      else
        go rest (c :: cur) acc
  go (BrLaw.Texto.stringToChars s) [] []

def charAsciiMinuscula (c : Char) : Char :=
  match c with
  | 'A' | 'Á' | 'À' | 'Â' | 'Ã' | 'Ä' | 'á' | 'à' | 'â' | 'ã' | 'ä' => 'a'
  | 'B' => 'b'
  | 'C' | 'Ç' | 'ç' => 'c'
  | 'D' => 'd'
  | 'E' | 'É' | 'È' | 'Ê' | 'Ë' | 'é' | 'è' | 'ê' | 'ë' => 'e'
  | 'F' => 'f' | 'G' => 'g' | 'H' => 'h'
  | 'I' | 'Í' | 'Ì' | 'Î' | 'Ï' | 'í' | 'ì' | 'î' | 'ï' => 'i'
  | 'J' => 'j' | 'K' => 'k' | 'L' => 'l' | 'M' => 'm' | 'N' => 'n'
  | 'O' | 'Ó' | 'Ò' | 'Ô' | 'Õ' | 'Ö' | 'ó' | 'ò' | 'ô' | 'õ' | 'ö' => 'o'
  | 'P' => 'p' | 'Q' => 'q' | 'R' => 'r' | 'S' => 's' | 'T' => 't'
  | 'U' | 'Ú' | 'Ù' | 'Û' | 'Ü' | 'ú' | 'ù' | 'û' | 'ü' => 'u'
  | 'V' => 'v' | 'W' => 'w' | 'X' => 'x' | 'Y' => 'y' | 'Z' => 'z'
  | _ => c

def normalizarAscii (s : String) : String :=
  String.ofList ((BrLaw.Texto.stringToChars s).map charAsciiMinuscula)

def digitoNat (c : Char) : Option Nat :=
  if '0' ≤ c && c ≤ '9' then some (c.toNat - '0'.toNat) else none

def decodificarNatDigitos (s : String) (minLen maxLen : Nat) : Option Nat :=
  let cs := BrLaw.Texto.stringToChars s
  let n := cs.length
  if n < minLen || n > maxLen then none
  else
    let rec go : List Char → Nat → Option Nat
      | [], acc => some acc
      | c :: rest, acc =>
        match digitoNat c with
        | none => none
        | some d => go rest (acc * 10 + d)
    go cs 0

def decodificarMesPt (s : String) : Option Nat :=
  match normalizarAscii s with
  | "janeiro" => some 1
  | "fevereiro" => some 2
  | "marco" => some 3
  | "abril" => some 4
  | "maio" => some 5
  | "junho" => some 6
  | "julho" => some 7
  | "agosto" => some 8
  | "setembro" => some 9
  | "outubro" => some 10
  | "novembro" => some 11
  | "dezembro" => some 12
  | _ => none

/-- Compatibilidade de nome: delega para `BrLaw.Texto.decodificarDataExtenso`. -/
def decodificarDataExtenso (s : String) : Option (Nat × Nat × Nat) :=
  BrLaw.Texto.decodificarDataExtenso s

/-- Mesma norma entre uma evidência de texto extraído e uma de catálogo (URN e `sourceId`). -/
def mesmaFonteTextoCatalogo (evTexto evCatalogo : FonteTrecho) : Bool :=
  evTexto.urn == evCatalogo.urn && evTexto.sourceId == evCatalogo.sourceId

/-- Mesmo registro de catálogo entre dois campos canônicos (tipo, URN, `sourceId`, snapshot e SHA-256). -/
def mesmoCatalogo (ev1 ev2 : FonteTrecho) : Bool :=
  ev1.tipoFonte == .catalogoSapl &&
  ev2.tipoFonte == .catalogoSapl &&
  ev1.urn == ev2.urn &&
  ev1.sourceId == ev2.sourceId &&
  ev1.snapshot == ev2.snapshot &&
  ev1.sha256 == ev2.sha256

/-- Mesmo documento de texto extraído entre dois recortes (tipo, URN, `sourceId`, snapshot e SHA-256). -/
def mesmoTexto (ev1 ev2 : FonteTrecho) : Bool :=
  ev1.tipoFonte == .textoExtraido &&
  ev2.tipoFonte == .textoExtraido &&
  ev1.urn == ev2.urn &&
  ev1.sourceId == ev2.sourceId &&
  ev1.snapshot == ev2.snapshot &&
  ev1.sha256 == ev2.sha256

/-- Decodifica estritamente o campo canônico `"data":"YYYY-MM-DD"` do catálogo SAPL
    em `Dia` (`YYYYMMDD`), exigindo dígitos ASCII de largura fixa e data gregoriana válida. -/
def decodificarDataSancao (s : String) : Option Dia :=
  BrLaw.Texto.decodificarCampoDataCatalogo "data" s

/-- Regra verificada pelo kernel sobre dados extraídos sem prova formal da extração textual. -/
def RegraSobreDadosExtraidos (_evidencias : List FonteTrecho) (regra : Prop) : Prop :=
  regra

instance (evidencias : List FonteTrecho) (regra : Prop) [Decidable regra] :
    Decidable (RegraSobreDadosExtraidos evidencias regra) :=
  inferInstanceAs (Decidable regra)

end BrLaw.Evidencia
