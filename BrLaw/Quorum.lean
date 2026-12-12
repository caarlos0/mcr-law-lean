import BrLaw.Evidencia.Remissoes

/-!
# BrLaw.Quorum: regras formais de quórum legislativo

Formaliza os limiares de maioria absoluta e dois terços sobre o número total de membros
da casa legislativa (`membros : Nat`) e avalia registros de votação separadamente da regra:

* **Maioria absoluta**: `membros / 2 + 1` (primeiro inteiro estritamente maior que `membros / 2`).
* **Dois terços**: `(2 * membros + 2) / 3` (menor inteiro `k` tal que `3 * k ≥ 2 * membros`).
* **Composição (`membros : Option Nat`)**: ausência (`none`) resulta em `.desconhecido`;
  composição explicitamente nula (`some 0`) resulta em `.dadosInvalidos`.
* **Votos válidos e abstenções**: `votosValidos = sim + nao`. Abstenções contam no total de
  votos registrados (`totalRegistrado = sim + nao + abstencoes`), que não pode exceder o total
  de membros, mas não contam como votos válidos nem reduzem o denominador do quórum.
* **Registro ausente (`none`)**: sempre resulta em `.desconhecido`, nunca em `.insuficiente`.
* **Estratégia de prova**: teoremas simbólicos gerais sobre `Nat` arbitrário usam `omega` da
  stdlib (exceção intencional à regra de `decide +kernel`, reservada a exemplos e achados concretos).
-/
namespace BrLaw.Quorum

/-- Regra de quórum qualificado aplicável a uma deliberação legislativa. -/
inductive RegraQuorum where
  | maioriaAbsoluta
  | doisTercos
deriving Repr, DecidableEq

/-- Contagem registrada de uma única votação (sem somar turnos distintos). -/
structure RegistroVotacao where
  sim : Nat
  nao : Nat
  abstencoes : Nat := 0
deriving Repr, DecidableEq

/-- Votos válidos considerados na votação (`sim + nao`, excluindo abstenções). -/
def RegistroVotacao.votosValidos (v : RegistroVotacao) : Nat :=
  v.sim + v.nao

/-- Total de manifestações registradas (`sim + nao + abstencoes`). -/
def RegistroVotacao.totalRegistrado (v : RegistroVotacao) : Nat :=
  v.sim + v.nao + v.abstencoes

/-- Resultado da verificação de quórum. -/
inductive ResultadoQuorum where
  | atingiu
  | insuficiente
  | desconhecido
  | dadosInvalidos
deriving Repr, DecidableEq

/-- Limiar mínimo de votos favoráveis exigido pela regra para `membros` integrantes. -/
def limiar (regra : RegraQuorum) (membros : Nat) : Nat :=
  match regra with
  | .maioriaAbsoluta => membros / 2 + 1
  | .doisTercos => (2 * membros + 2) / 3

/-- Avalia uma votação opcional contra regra e composição fornecidas separadamente. -/
def avaliar (regra : RegraQuorum) (membros : Option Nat) (registro : Option RegistroVotacao) :
    ResultadoQuorum :=
  match membros with
  | none => .desconhecido
  | some n =>
    if n = 0 then .dadosInvalidos
    else
      match registro with
      | none => .desconhecido
      | some v =>
        if v.totalRegistrado > n then .dadosInvalidos
        else if limiar regra n ≤ v.sim then .atingiu
        else .insuficiente

/-- Variante com regra também opcional: ausência de regra resulta em `.desconhecido`
    (salvo composição explicitamente nula, que permanece `.dadosInvalidos`). -/
def avaliarOpcional (regra : Option RegraQuorum) (membros : Option Nat)
    (registro : Option RegistroVotacao) : ResultadoQuorum :=
  match regra with
  | none =>
    match membros with
    | some 0 => .dadosInvalidos
    | _ => .desconhecido
  | some r => avaliar r membros registro

/-! ## Teoremas de caracterização dos limiares -/

theorem limiar_maioriaAbsoluta_iff (n sim : Nat) :
    limiar .maioriaAbsoluta n ≤ sim ↔ n < 2 * sim := by
  simp [limiar]
  omega

theorem limiar_doisTercos_iff (n sim : Nat) :
    limiar .doisTercos n ≤ sim ↔ 2 * n ≤ 3 * sim := by
  simp [limiar]
  omega

theorem limiar_pos (regra : RegraQuorum) {n : Nat} (hn : 0 < n) :
    1 ≤ limiar regra n := by
  cases regra <;> simp [limiar] <;> omega

theorem limiar_le_membros (regra : RegraQuorum) {n : Nat} (hn : 0 < n) :
    limiar regra n ≤ n := by
  cases regra <;> simp [limiar] <;> omega

theorem limiar_maioriaAbsoluta_le_doisTercos {n : Nat} (hn : 0 < n) :
    limiar .maioriaAbsoluta n ≤ limiar .doisTercos n := by
  simp [limiar]
  omega

/-! ## Propriedades de votos válidos, avaliação, minimalidade, suficiência e monotonicidade -/

theorem votosValidos_le_totalRegistrado (v : RegistroVotacao) :
    v.votosValidos ≤ v.totalRegistrado := by
  unfold RegistroVotacao.votosValidos RegistroVotacao.totalRegistrado
  omega

theorem avaliar_none_membros (regra : RegraQuorum) (registro : Option RegistroVotacao) :
    avaliar regra none registro = .desconhecido := rfl

theorem avaliar_zero_membros (regra : RegraQuorum) (registro : Option RegistroVotacao) :
    avaliar regra (some 0) registro = .dadosInvalidos := by
  simp [avaliar]

theorem avaliar_none_registro (regra : RegraQuorum) {n : Nat} (hn : 0 < n) :
    avaliar regra (some n) none = .desconhecido := by
  have h0 : n ≠ 0 := by omega
  unfold avaliar
  simp [h0]

theorem avaliar_total_excede_membros (regra : RegraQuorum) {n : Nat} {v : RegistroVotacao}
    (h : v.totalRegistrado > n) :
    avaliar regra (some n) (some v) = .dadosInvalidos := by
  unfold avaliar
  by_cases h0 : n = 0
  · simp [h0]
  · simp [h0, h]

theorem avaliar_atingiu_iff (regra : RegraQuorum) {n : Nat} {v : RegistroVotacao}
    (hn : 0 < n) (hv : v.totalRegistrado ≤ n) :
    avaliar regra (some n) (some v) = .atingiu ↔ limiar regra n ≤ v.sim := by
  have h0 : n ≠ 0 := by omega
  have hle : ¬ v.totalRegistrado > n := by omega
  unfold avaliar
  by_cases hs : limiar regra n ≤ v.sim
  · simp [h0, hle, hs]
  · simp [h0, hle, hs]

theorem avaliar_insuficiente_iff (regra : RegraQuorum) {n : Nat} {v : RegistroVotacao}
    (hn : 0 < n) (hv : v.totalRegistrado ≤ n) :
    avaliar regra (some n) (some v) = .insuficiente ↔ v.sim < limiar regra n := by
  have h0 : n ≠ 0 := by omega
  have hle : ¬ v.totalRegistrado > n := by omega
  unfold avaliar
  by_cases hs : limiar regra n ≤ v.sim
  · have hlt : ¬ v.sim < limiar regra n := by omega
    simp [h0, hle, hs, hlt]
  · have hlt : v.sim < limiar regra n := by omega
    simp [h0, hle, hs, hlt]

/-- Suficiência do limiar: atingir exatamente `limiar regra n` votos favoráveis satisfaz o quórum. -/
theorem limiar_suficiente (regra : RegraQuorum) {n : Nat} (hn : 0 < n) :
    avaliar regra (some n) (some ⟨limiar regra n, 0, 0⟩) = .atingiu := by
  have hle : limiar regra n ≤ n := limiar_le_membros regra hn
  have htot : (RegistroVotacao.mk (limiar regra n) 0 0).totalRegistrado ≤ n := by
    simp [RegistroVotacao.totalRegistrado, hle]
  exact (avaliar_atingiu_iff regra hn htot).2 (Nat.le_refl _)

/-- Minimalidade do limiar: um voto abaixo de `limiar regra n` é insuficiente. -/
theorem limiar_minimo (regra : RegraQuorum) {n : Nat} (hn : 0 < n) :
    avaliar regra (some n) (some ⟨limiar regra n - 1, 0, 0⟩) = .insuficiente := by
  have hpos : 1 ≤ limiar regra n := limiar_pos regra hn
  have hle : limiar regra n ≤ n := limiar_le_membros regra hn
  have htot : (RegistroVotacao.mk (limiar regra n - 1) 0 0).totalRegistrado ≤ n := by
    simp [RegistroVotacao.totalRegistrado]
    omega
  have hlt : limiar regra n - 1 < limiar regra n := by omega
  exact (avaliar_insuficiente_iff regra hn htot).2 hlt

/-- Monotonicidade nos votos favoráveis: aumentar `sim` dentro da composição preserva `.atingiu`. -/
theorem avaliar_mono_sim {regra : RegraQuorum} {n : Nat} {v₁ v₂ : RegistroVotacao}
    (h_ok : avaliar regra (some n) (some v₁) = .atingiu)
    (h_valid : v₂.totalRegistrado ≤ n)
    (h_sim : v₁.sim ≤ v₂.sim) :
    avaliar regra (some n) (some v₂) = .atingiu := by
  unfold avaliar at h_ok ⊢
  by_cases hn : n = 0
  · simp [hn] at h_ok
  · simp [hn] at h_ok ⊢
    by_cases ht1 : v₁.totalRegistrado > n
    · simp [ht1] at h_ok
    · simp [ht1] at h_ok
      by_cases hs1 : limiar regra n ≤ v₁.sim
      · have h_not_gt : ¬ v₂.totalRegistrado > n := by omega
        have h_ge2 : limiar regra n ≤ v₂.sim := by omega
        simp [h_not_gt, h_ge2]
      · simp [hs1] at h_ok

/-! ## Resolução verificada no kernel de evidências JSON de votação e configuração -/

/-- Turno legislativo identificado em registro de votação SAPL. -/
inductive TurnoVotacao where
  | primeiro
  | segundo
  | unico
deriving Repr, DecidableEq

private def stringContemSubstr (haystack needle : String) : Bool :=
  let hs := BrLaw.Texto.stringToChars haystack
  let ns := BrLaw.Texto.stringToChars needle
  if ns.isEmpty then true
  else
    let rec startsWith : List Char → List Char → Bool
      | _, [] => true
      | h :: ht, n :: nt => h == n && startsWith ht nt
      | [], _ :: _ => false
    let rec go : List Char → Bool
      | [] => false
      | h :: ht => startsWith (h :: ht) ns || go ht
    go hs

private def stringTerminaCom (s suffix : String) : Bool :=
  let rs := (BrLaw.Texto.stringToChars s).reverse
  let rsf := (BrLaw.Texto.stringToChars suffix).reverse
  let rec startsWith : List Char → List Char → Bool
    | _, [] => true
    | h :: ht, n :: nt => h == n && startsWith ht nt
    | [], _ :: _ => false
  startsWith rs rsf

private def stringTrimEspacos (s : String) : String :=
  let cs := (BrLaw.Texto.stringToChars s).dropWhile Evidencia.ehEspaco
  String.ofList (cs.reverse.dropWhile Evidencia.ehEspaco).reverse

private def asciiMaiuscula (s : String) : String :=
  let up (c : Char) : Char :=
    if 'a' ≤ c && c ≤ 'z' then Char.ofNat (c.toNat - 'a'.toNat + 'A'.toNat) else c
  String.ofList ((BrLaw.Texto.stringToChars s).map up)

private def tokensPalavraNum (s : String) : List String :=
  let norm := Evidencia.normalizarAscii s
  let ehAlnum (c : Char) : Bool := ('a' ≤ c && c ≤ 'z') || ('0' ≤ c && c ≤ '9')
  let rec go (cs cur : List Char) (acc : List String) : List String :=
    match cs with
    | [] =>
      let acc := if cur.isEmpty then acc else String.ofList cur.reverse :: acc
      acc.reverse
    | c :: rest =>
      if ehAlnum c then go rest (c :: cur) acc
      else if cur.isEmpty then go rest [] acc
      else go rest [] (String.ofList cur.reverse :: acc)
  go (BrLaw.Texto.stringToChars norm) [] []

private def ehPalavraTurno (w : String) : Bool :=
  w == "turno" || w == "votacao" || w == "discussao"

private def contemPadraoTurno1Full : List String → Bool
  | a :: b :: c :: rest =>
    ((a == "1" || a == "1o" || a == "primeiro" || a == "primeira") && ehPalavraTurno b) ||
    (a == "1" && b == "o" && ehPalavraTurno c) ||
    contemPadraoTurno1Full (b :: c :: rest)
  | [a, b] => (a == "1" || a == "1o" || a == "primeiro" || a == "primeira") && ehPalavraTurno b
  | _ => false

private def contemPadraoTurno2Full : List String → Bool
  | a :: b :: c :: rest =>
    ((a == "2" || a == "2o" || a == "segundo" || a == "segunda") && ehPalavraTurno b) ||
    (a == "2" && b == "o" && ehPalavraTurno c) ||
    contemPadraoTurno2Full (b :: c :: rest)
  | [a, b] => (a == "2" || a == "2o" || a == "segundo" || a == "segunda") && ehPalavraTurno b
  | _ => false

private def contemPadraoTurnoUnico : List String → Bool
  | a :: b :: rest =>
    let hit :=
      (ehPalavraTurno a && (b == "unico" || b == "unica")) ||
      ((a == "unico" || a == "unica") && ehPalavraTurno b)
    hit || contemPadraoTurnoUnico (b :: rest)
  | _ => false

/-- Identifica o turno (`primeiro`, `segundo`, `unico`) de um objeto JSON de votação SAPL. -/
def decodificarTurnoVotacao (obj : List (String × Evidencia.JVal)) : Option TurnoVotacao :=
  let fromExplicit : Option TurnoVotacao :=
    match Evidencia.JVal.campoObj obj "turno" with
    | some (.nat 1) => some .primeiro
    | some (.nat 2) => some .segundo
    | some (.str s) =>
      let trimmed := Evidencia.normalizarAscii (stringTrimEspacos s)
      if trimmed.isEmpty then none
      else if trimmed == "1" || trimmed == "1o" || trimmed == "1_turno" ||
              trimmed == "primeiro" || trimmed == "primeiro_turno" ||
              contemPadraoTurno1Full (tokensPalavraNum s) then some .primeiro
      else if trimmed == "2" || trimmed == "2o" || trimmed == "2_turno" ||
              trimmed == "segundo" || trimmed == "segundo_turno" ||
              contemPadraoTurno2Full (tokensPalavraNum s) then some .segundo
      else if trimmed == "unico" || trimmed == "turno_unico" ||
              contemPadraoTurnoUnico (tokensPalavraNum s) then some .unico
      else none
    | _ => none
  match fromExplicit with
  | some t => some t
  | none =>
    let rec scanKeys : List String → Option TurnoVotacao
      | [] => none
      | k :: rest =>
        match Evidencia.JVal.campoObj obj k with
        | some (.str s) =>
          if (stringTrimEspacos s).isEmpty then scanKeys rest
          else
            let ws := tokensPalavraNum s
            let h1 := contemPadraoTurno1Full ws
            let h2 := contemPadraoTurno2Full ws
            let hu := contemPadraoTurnoUnico ws
            let nHits := (if h1 then 1 else 0) + (if h2 then 1 else 0) + (if hu then 1 else 0)
            if nHits == 1 then
              if h1 then some .primeiro else if h2 then some .segundo else some .unico
            else scanKeys rest
        | _ => scanKeys rest
    scanKeys ["resultado_nome", "resultado", "observacao", "__str__"]

/-- Extrai o flag de aprovação registrada pelo SAPL (`some true` aprovado, `some false` rejeitado). -/
def decodificarAprovadoSapl (obj : List (String × Evidencia.JVal)) : Option Bool :=
  let getNonEmptyStr (k : String) : Option String :=
    match Evidencia.JVal.campoObj obj k with
    | some (.str s) =>
      let t := stringTrimEspacos s
      if t.isEmpty then none else some t
    | _ => none
  let natStr :=
    match getNonEmptyStr "resultado_natureza" with
    | some s => some (asciiMaiuscula s)
    | none => (getNonEmptyStr "natureza").map asciiMaiuscula
  match natStr with
  | some "A" => some true
  | some "R" => some false
  | _ =>
    let label? :=
      match getNonEmptyStr "resultado_nome" with
      | some s => some s
      | none =>
        match getNonEmptyStr "resultado" with
        | some s => some s
        | none =>
          match getNonEmptyStr "tipo_resultado_votacao" with
          | some s => some s
          | none => getNonEmptyStr "__str__"
    match label? with
    | none => none
    | some lbl =>
      let norm := Evidencia.normalizarAscii lbl
      if stringContemSubstr norm "rejeitad" ||
         stringContemSubstr norm "nao aprovad" ||
         stringContemSubstr norm "desaprovad" ||
         stringContemSubstr norm "prejudicad" ||
         stringContemSubstr norm "retirad" then
        some false
      else if stringContemSubstr norm "aprovad" then
        some true
      else none

private def decodificarNatNaoNegOpt (v? : Option Evidencia.JVal) : Option (Option Nat) :=
  match v? with
  | none | some .null => some none
  | some (.nat n) => some (some n)
  | _ => none

private def decodificarNatPosOpt (v? : Option Evidencia.JVal) : Option (Option Nat) :=
  match v? with
  | none | some .null => some none
  | some (.nat n) => if n > 0 then some (some n) else none
  | _ => none

/-- Decodifica contagens de votação (`none` = dados inválidos, `some none` = ausente, `some (some v)` = válido). -/
def decodificarContagensVotacao (obj : List (String × Evidencia.JVal)) : Option (Option RegistroVotacao) :=
  let rawSim := match Evidencia.JVal.campoObj obj "numero_votos_sim" with
    | some v => some v
    | none => Evidencia.JVal.campoObj obj "sim"
  let rawNao := match Evidencia.JVal.campoObj obj "numero_votos_nao" with
    | some v => some v
    | none => Evidencia.JVal.campoObj obj "nao"
  let rawAbs := match Evidencia.JVal.campoObj obj "numero_votos_abstencoes" with
    | some v => some v
    | none => Evidencia.JVal.campoObj obj "abstencoes"
  match decodificarNatNaoNegOpt rawSim, decodificarNatNaoNegOpt rawNao, decodificarNatNaoNegOpt rawAbs with
  | some (some sim), some (some nao), some abst? =>
    some (some ⟨sim, nao, abst?.getD 0⟩)
  | some _, some _, some _ => some none
  | _, _, _ => none

private def rotuloNorma (reg : Evidencia.RegistroCatalogo) : String :=
  reg.tipoSiglaRaw ++ " " ++ reg.numeroRaw ++ "/" ++ toString reg.chave.ano

private def buscarOverrideNorma
    (cfg : List (String × Evidencia.JVal))
    (campo : String)
    (reg : Evidencia.RegistroCatalogo) : Option (Option Evidencia.JVal) :=
  match Evidencia.JVal.campoObj cfg campo with
  | none | some .null => some none
  | some (.obj mp) =>
    match Evidencia.JVal.campoObj mp reg.urn with
    | some v => some (some v)
    | none =>
      match Evidencia.JVal.campoObj mp (rotuloNorma reg) with
      | some v => some (some v)
      | none => some none
  | _ => none

private def buscarPorTipo
    (cfg : List (String × Evidencia.JVal))
    (campo : String)
    (reg : Evidencia.RegistroCatalogo) : Option (Option Evidencia.JVal) :=
  match Evidencia.JVal.campoObj cfg campo with
  | none | some .null => some none
  | some (.obj mp) =>
    let upper := asciiMaiuscula reg.tipoSiglaRaw
    match Evidencia.JVal.campoObj mp upper with
    | some v => some (some v)
    | none =>
      match Evidencia.JVal.campoObj mp reg.tipoSiglaRaw with
      | some v => some (some v)
      | none => some none
  | _ => none

private def decodificarRegraVal (v : Evidencia.JVal) : Option (Option RegraQuorum) :=
  match v with
  | .null => some none
  | .str "maioriaAbsoluta" => some (some .maioriaAbsoluta)
  | .str "doisTercos" => some (some .doisTercos)
  | _ => none

/-- Resolve a regra de quórum com precedência URN > rótulo > tipo (maiúsculo > literal).
    Retorna `none` para valor inválido (`dadosInvalidos`). -/
def resolverRegraConfig
    (cfg : List (String × Evidencia.JVal))
    (reg : Evidencia.RegistroCatalogo) : Option (Option RegraQuorum) :=
  match buscarOverrideNorma cfg "regras_por_norma" reg with
  | none => none
  | some (some v) => decodificarRegraVal v
  | some none =>
    match buscarPorTipo cfg "regras_por_tipo" reg with
    | none => none
    | some (some v) => decodificarRegraVal v
    | some none => some none

/-- Resolve composição (`membros`) com precedência `membros_por_norma` (URN > rótulo) > `membros` global.
    Retorna `none` para valor inválido (`0`, negativo, booleano, string). -/
def resolverMembrosConfig
    (cfg : List (String × Evidencia.JVal))
    (reg : Evidencia.RegistroCatalogo) : Option (Option Nat) :=
  match buscarOverrideNorma cfg "membros_por_norma" reg with
  | none => none
  | some (some v) => decodificarNatPosOpt (some v)
  | some none => decodificarNatPosOpt (Evidencia.JVal.campoObj cfg "membros")

/-- Resolve `materia_id` com precedência `materia_por_norma` (URN > rótulo) > `reg.materiaId`. -/
def resolverMateriaConfig
    (cfg : List (String × Evidencia.JVal))
    (reg : Evidencia.RegistroCatalogo) : Option (Option Nat) :=
  match buscarOverrideNorma cfg "materia_por_norma" reg with
  | none => none
  | some (some v) => decodificarNatPosOpt (some v)
  | some none => some reg.materiaId

private def decodificarTurnosVal (v : Evidencia.JVal) : Option (Option Nat) :=
  match v with
  | .null => some none
  | .nat 1 => some (some 1)
  | .nat 2 => some (some 2)
  | _ => none

/-- Resolve turnos exigidos com precedência `turnos_por_norma` > `turnos_por_tipo` > padrão ELO/doisTercos (2). -/
def resolverTurnosExigidosConfig
    (cfg : List (String × Evidencia.JVal))
    (reg : Evidencia.RegistroCatalogo)
    (regra : Option RegraQuorum) : Option (Option Nat) :=
  match buscarOverrideNorma cfg "turnos_por_norma" reg with
  | none => none
  | some (some v) => decodificarTurnosVal v
  | some none =>
    match buscarPorTipo cfg "turnos_por_tipo" reg with
    | none => none
    | some (some v) => decodificarTurnosVal v
    | some none =>
      if asciiMaiuscula reg.tipoSiglaRaw == "ELO" || regra == some .doisTercos then
        some (some 2)
      else
        some none

/-- Verifica se o turno identificado é elegível sob a política de turnos exigidos. -/
def turnoElegivel (turnosExigidos : Option Nat) (turno : Option TurnoVotacao) : Bool :=
  match turnosExigidos with
  | some 1 => turno != some .segundo
  | some 2 => turno == some .primeiro || turno == some .segundo
  | _ => true

/-- Resultado decodificado e avaliado no kernel a partir das evidências de quórum. -/
structure AvaliacaoEvidenciaQuorum where
  regra : Option RegraQuorum
  membros : Option Nat
  limiar : Option Nat
  registro : Option RegistroVotacao
  materiaId : Nat
  votacaoId : Nat
  aprovadoSapl : Option Bool
  turno : Option TurnoVotacao
  turnoElegivel : Bool
  resultado : ResultadoQuorum
deriving Repr, DecidableEq

/-- Decodifica catálogo, registro de votação SAPL e configuração de quórum, resolvendo todas
    as precedências e avaliando a votação selecionada diretamente no kernel. -/
def avaliarEvidenciaQuorum
    (catNorma : Evidencia.EvidenciaCatalogo)
    (evVotacao : Evidencia.FonteTrecho)
    (evConfig : Evidencia.FonteTrecho) : Option AvaliacaoEvidenciaQuorum :=
  if evVotacao.tipoFonte != .votacaoSapl || evVotacao.sha256.isEmpty then none
  else if evConfig.tipoFonte != .configQuorum || evConfig.sha256.isEmpty then none
  else
    match Evidencia.decodificarRegistroCatalogo catNorma,
          Evidencia.decodificarJson evVotacao.trechoExato,
          Evidencia.decodificarJson evConfig.trechoExato with
    | some normReg, some (.obj voteObj), some (.obj cfgObj) =>
      if evVotacao.urn != normReg.urn || evConfig.urn != normReg.urn || evConfig.sourceId != normReg.sourceId then
        none
      else
        match decodificarNatPosOpt (Evidencia.JVal.campoObj voteObj "id") with
        | some (some vid) =>
          if vid != evVotacao.sourceId || !stringTerminaCom evVotacao.snapshot ("?id=" ++ toString vid) then
            none
          else
            let rawVoteMat := match Evidencia.JVal.campoObj voteObj "materia" with
              | some v => some v
              | none => Evidencia.JVal.campoObj voteObj "materia_id"
            match resolverMateriaConfig cfgObj normReg, decodificarNatPosOpt rawVoteMat with
            | some (some matCfg), some (some matVote) =>
              if matCfg != matVote then none
              else
                let regraRes := resolverRegraConfig cfgObj normReg
                let memRes := resolverMembrosConfig cfgObj normReg
                let countsRes := decodificarContagensVotacao voteObj
                let aprov := decodificarAprovadoSapl voteObj
                let turno := decodificarTurnoVotacao voteObj
                match memRes, regraRes with
                | none, _ =>
                  some {
                    regra := none, membros := none, limiar := none, registro := none,
                    materiaId := matCfg, votacaoId := vid, aprovadoSapl := aprov,
                    turno := turno, turnoElegivel := false, resultado := .dadosInvalidos
                  }
                | some memOpt, none =>
                  some {
                    regra := none, membros := memOpt, limiar := none, registro := none,
                    materiaId := matCfg, votacaoId := vid, aprovadoSapl := aprov,
                    turno := turno, turnoElegivel := false, resultado := .dadosInvalidos
                  }
                | some memOpt, some regraOpt =>
                  match resolverTurnosExigidosConfig cfgObj normReg regraOpt with
                  | none =>
                    some {
                      regra := regraOpt, membros := memOpt, limiar := none, registro := none,
                      materiaId := matCfg, votacaoId := vid, aprovadoSapl := aprov,
                      turno := turno, turnoElegivel := false, resultado := .dadosInvalidos
                    }
                  | some reqRounds =>
                    let elig := turnoElegivel reqRounds turno
                    let limOpt := match regraOpt, memOpt with
                      | some r, some m => some (limiar r m)
                      | _, _ => none
                    match countsRes with
                    | none =>
                      some {
                        regra := regraOpt, membros := memOpt, limiar := limOpt, registro := none,
                        materiaId := matCfg, votacaoId := vid, aprovadoSapl := aprov,
                        turno := turno, turnoElegivel := elig, resultado := .dadosInvalidos
                      }
                    | some regOpt =>
                      let res := avaliarOpcional regraOpt memOpt regOpt
                      some {
                        regra := regraOpt, membros := memOpt, limiar := limOpt, registro := regOpt,
                        materiaId := matCfg, votacaoId := vid, aprovadoSapl := aprov,
                        turno := turno, turnoElegivel := elig, resultado := res
                      }
            | _, _ => none
        | _ => none
    | _, _, _ => none

/-- Predicado verificado no kernel para `quorum_insuficiente` na votação aprovada e elegível selecionada. -/
def checkQuorumInsuficiente
    (catNorma : Evidencia.EvidenciaCatalogo)
    (evVotacao : Evidencia.FonteTrecho)
    (evConfig : Evidencia.FonteTrecho)
    (regraEsperada : RegraQuorum)
    (membrosEsperados limiarEsperado simEsperado naoEsperado abstEsperadas materiaEsperada votacaoEsperada : Nat) : Bool :=
  if avaliar regraEsperada (some membrosEsperados) (some ⟨simEsperado, naoEsperado, abstEsperadas⟩) != .insuficiente then false
  else if limiar regraEsperada membrosEsperados != some limiarEsperado then false
  else
  match avaliarEvidenciaQuorum catNorma evVotacao evConfig with
  | some av =>
    av.regra == some regraEsperada &&
    av.membros == some membrosEsperados &&
    av.limiar == some limiarEsperado &&
    limiarEsperado == limiar regraEsperada membrosEsperados &&
    av.registro == some ⟨simEsperado, naoEsperado, abstEsperadas⟩ &&
    av.materiaId == materiaEsperada &&
    av.votacaoId == votacaoEsperada &&
    av.aprovadoSapl == some true &&
    av.turnoElegivel &&
    av.resultado == .insuficiente
  | none => false

def QuorumInsuficienteConfere
    (catNorma : Evidencia.EvidenciaCatalogo)
    (evVotacao : Evidencia.FonteTrecho)
    (evConfig : Evidencia.FonteTrecho)
    (regraEsperada : RegraQuorum)
    (membrosEsperados limiarEsperado simEsperado naoEsperado abstEsperadas materiaEsperada votacaoEsperada : Nat) : Prop :=
  checkQuorumInsuficiente catNorma evVotacao evConfig regraEsperada
    membrosEsperados limiarEsperado simEsperado naoEsperado abstEsperadas
    materiaEsperada votacaoEsperada = true

instance (catNorma : Evidencia.EvidenciaCatalogo)
    (evVotacao : Evidencia.FonteTrecho) (evConfig : Evidencia.FonteTrecho)
    (regraEsperada : RegraQuorum)
    (membrosEsperados limiarEsperado simEsperado naoEsperado abstEsperadas materiaEsperada votacaoEsperada : Nat) :
    Decidable (QuorumInsuficienteConfere catNorma evVotacao evConfig regraEsperada
      membrosEsperados limiarEsperado simEsperado naoEsperado abstEsperadas
      materiaEsperada votacaoEsperada) :=
  inferInstanceAs (Decidable (_ = true))

end BrLaw.Quorum
