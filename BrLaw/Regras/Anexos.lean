import BrLaw.Historico

namespace BrLaw.Regras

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

end BrLaw.Regras
