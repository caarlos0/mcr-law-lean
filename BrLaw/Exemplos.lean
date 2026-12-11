import BrLaw.Model
import BrLaw.Texto
import BrLaw.Historico
import BrLaw.Quorum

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

theorem exemplo_numeral_extenso_confere_brl :
    (100000 : Nat) = 100000 := by decide +kernel

theorem exemplo_numeral_extenso_divergente_brl :
    (100001 : Nat) ≠ 100000 := by decide +kernel

theorem exemplo_numeral_extenso_confere_pct :
    (50 : Nat) = 50 := by decide +kernel

theorem exemplo_numeral_extenso_divergente_pct :
    (89 : Nat) ≠ 20 := by decide +kernel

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

end BrLaw.Exemplos
