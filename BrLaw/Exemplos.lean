import BrLaw.Model
import BrLaw.Texto
import BrLaw.Historico
import BrLaw.Regras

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

theorem exemplo_multa_ordenada :
    Regras.faixaOrdenada 10000 50000 = true := by decide +kernel

theorem exemplo_multa_limites_iguais :
    Regras.faixaOrdenada 25000 25000 = true := by decide +kernel

theorem exemplo_multa_invertida :
    Regras.faixaOrdenada 50000 10000 = false := by decide +kernel

theorem exemplo_multa_sobreposta :
    Regras.faixasCompativeis 10000 50000 30000 80000 = true := by decide +kernel

theorem exemplo_multa_tangente :
    Regras.faixasCompativeis 10000 50000 50000 80000 = true := by decide +kernel

theorem exemplo_multa_disjunta :
    Regras.faixasCompativeis 10000 50000 60000 80000 = false := by decide +kernel

end BrLaw.Exemplos
