import BrLaw.Evidencia.Base
import BrLaw.Evidencia.Estrutura

/-!
# BrLaw.Achados.Mcr

Arquivo gerado automaticamente por `scripts/gen_lean.py`.
Cada achado gera uma proposição para checagem pelo kernel (`decide +kernel`),
distinguindo decodificação verificada no kernel (testemunhas em `BrLaw.Evidencia`) de
regras sobre dados extraídos sem prova da extração (`RegraSobreDadosExtraidos`).
-/
namespace BrLaw.Achados.Mcr

-- LO 5573/2025 | verificada_no_kernel | Inciso duplicado em Art. 32: V
def inc_dup_2c19de96ff8bb866_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2025-05-06;5573", sourceId := 11391, snapshot := "txt/11391.txt", sha256 := "69ce4eb10f74f333d635d6bd6fe77a4811e09dcace7540f68648201c28b2372c", trechoExato := "V - valores recebidos a fundo perdido;\nV - rendimentos de aplicações financeiras;", inicio := 32843, fim := 32924, linhaInicio := 549, linhaFim := 550, ponteiroJson := "" }
theorem inc_dup_2c19de96ff8bb866 : BrLaw.Evidencia.DuplicadoExtraidoConfere inc_dup_2c19de96ff8bb866_evidencia .inciso [500] := by decide +kernel

-- LO 4761/2015 | nao_verificada | Inciso duplicado em Art. 7: IV, VI
def inc_dup_3a794c85ffc5535d_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "inciso_duplicado_1", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2015-06-08;4761", sourceId := 1836, snapshot := "txt/1836.txt", sha256 := "ca94f0cd63358fb3ae7c4369d00f7d73557c31e64666d1b64886b684058aee71", trechoExato := "IV — Integrar-se com os diferentes órgãos públicos para estudos sobre o", inicio := 9430, fim := 9501, linhaInicio := 230, linhaFim := 230, ponteiroJson := "" }, { papel := "inciso_duplicado_2", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2015-06-08;4761", sourceId := 1836, snapshot := "txt/1836.txt", sha256 := "ca94f0cd63358fb3ae7c4369d00f7d73557c31e64666d1b64886b684058aee71", trechoExato := "IV - Controlar a implantação, manutenção e durabilidade da sinalização;", inicio := 10209, fim := 10280, linhaInicio := 250, linhaFim := 250, ponteiroJson := "" }, { papel := "inciso_duplicado_3", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2015-06-08;4761", sourceId := 1836, snapshot := "txt/1836.txt", sha256 := "ca94f0cd63358fb3ae7c4369d00f7d73557c31e64666d1b64886b684058aee71", trechoExato := "IV — Elaborar estudos sobre eventos e obras que possam perturbar ou", inicio := 11320, fim := 11387, linhaInicio := 274, linhaFim := 274, ponteiroJson := "" }]
theorem inc_dup_3a794c85ffc5535d : BrLaw.Evidencia.RegraSobreDadosExtraidos inc_dup_3a794c85ffc5535d_evidencias (BrLaw.todosDuplicados [400, 500, 600, 400, 600, 400] [400, 600] = true) := by decide +kernel

-- LO 5726/2026 | verificada_no_kernel | Inciso duplicado em Art. 8: V
def inc_dup_672884fc8dd89fbf_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2026-12-03;5726", sourceId := 15977, snapshot := "txt/15977.txt", sha256 := "7548f21446fc1a12c8625d33229ce9d465bafaeae46064a122d86860509ed3c4", trechoExato := "V - pontos e terminais de transporte coletivo;\nV - áreas comerciais e de serviços;", inicio := 7829, fim := 7911, linhaInicio := 139, linhaFim := 140, ponteiroJson := "" }
theorem inc_dup_672884fc8dd89fbf : BrLaw.Evidencia.DuplicadoExtraidoConfere inc_dup_672884fc8dd89fbf_evidencia .inciso [500] := by decide +kernel

-- LO 5302/2021 | nao_verificada | Inciso duplicado em Art. 40: I
def inc_dup_f93e1c8dca9134de_evidencias : List BrLaw.Evidencia.FonteTrecho := [{ papel := "inciso_duplicado_1", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2021-12-14;5302", sourceId := 10499, snapshot := "txt/10499.txt", sha256 := "99c94f7f2c63b3af71d341b774e6dc5563e4c99be272c613df135d5feacfb0a9", trechoExato := "I - No setor de Sistema de Informação:", inicio := 54228, fim := 54266, linhaInicio := 1034, linhaFim := 1034, ponteiroJson := "" }, { papel := "inciso_duplicado_2", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2021-12-14;5302", sourceId := 10499, snapshot := "txt/10499.txt", sha256 := "99c94f7f2c63b3af71d341b774e6dc5563e4c99be272c613df135d5feacfb0a9", trechoExato := "I) coordenar a manutenção corretiva e evolutiva dos sistemas de", inicio := 58780, fim := 58843, linhaInicio := 1116, linhaFim := 1116, ponteiroJson := "" }]
theorem inc_dup_f93e1c8dca9134de : BrLaw.Evidencia.RegraSobreDadosExtraidos inc_dup_f93e1c8dca9134de_evidencias (BrLaw.todosDuplicados [100, 200, 300, 400, 100] [100] = true) := by decide +kernel

end BrLaw.Achados.Mcr
