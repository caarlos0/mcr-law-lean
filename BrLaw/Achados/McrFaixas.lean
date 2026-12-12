import BrLaw.Regras.Valores

/-!
# BrLaw.Achados.McrFaixas

Provas de testemunho positivo para faixas de multa ordenadas e pares compatíveis.
Não alteram a contagem de achados problemáticos.
-/
namespace BrLaw.Achados.McrFaixas

-- LO 5595/2025 | art=1200 par=0 inc=0 | VR
theorem faixa_ok_00001 : BrLaw.Regras.faixaOrdenada 100 20000 = true := by decide +kernel

-- LO 4819/2015 | art=4600 par=0 inc=200 | VR
theorem faixa_ok_00002 : BrLaw.Regras.faixaOrdenada 100 20000 = true := by decide +kernel

-- LO 3560/2004 | art=500 par=0 inc=0 | VR
theorem faixa_ok_00003 : BrLaw.Regras.faixaOrdenada 100 5000 = true := by decide +kernel

-- LO 1176/1976 | art=4200 par=0 inc=0 | UFM
theorem faixa_ok_00004 : BrLaw.Regras.faixaOrdenada 500 2000 = true := by decide +kernel

end BrLaw.Achados.McrFaixas
