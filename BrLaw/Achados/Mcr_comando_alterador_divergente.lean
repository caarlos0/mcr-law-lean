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

-- LC 162/2025 | verificada_no_kernel | Comando alterador declara o Art. 257, mas transcreve o Art. 297
def cmd_div_50320ac8f89f6296_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "comando_alterador_divergente", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2025-09-24;162", sourceId := 11504, snapshot := "txt/11504.txt", sha256 := "8c5c57a9830c13be48f7554bf14e7de51304b5e5e919d4dfc5692f66a878e07b", trechoExato := "Art. 17. Acrescenta o parágrafo único ao art. 257 da Lei Complementar nº\n026, de 23 de dezembro de 2002, que passa a vigorar com a seguinte redação:\n“Art. 297. [ecl", inicio := 9689, fim := 9853, linhaInicio := 257, linhaFim := 259, ponteiroJson := "" }
def cmd_div_50320ac8f89f6296_comando : BrLaw.Regras.ComandoAlterador := { artComando := 25700, artTranscrito := 29700, textoComando := "Art. 17. Acrescenta o parágrafo único ao art. 257 da Lei Complementar nº\n026, de 23 de dezembro de 2002, que passa a vigorar com a seguinte redação:", textoTranscrito := "“Art. 297. [ecl" }
theorem cmd_div_50320ac8f89f6296 : BrLaw.Evidencia.ComandoAlteradorDivergenteConfere cmd_div_50320ac8f89f6296_evidencia cmd_div_50320ac8f89f6296_comando := by decide +kernel

-- LO 5568/2025 | verificada_no_kernel | Comando alterador declara o Art. 18, mas transcreve o Art. 7
def cmd_div_575c4f6bcdb8f377_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "comando_alterador_divergente", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2025-04-14;5568", sourceId := 11370, snapshot := "txt/11370.txt", sha256 := "cf99985e2afa96005719149cca62a7074ff2601fd76440f16aae7d82a2153c42", trechoExato := "Art. 3º O artigo 18 da lei nº 4.467, de 21 de junho de 2012, passa a vigorar\ncom a seguinte redação:\n\n“Art. 7º Através da presente lei, fica definido que o valor da diária a ser", inicio := 840, fim := 1017, linhaInicio := 26, linhaFim := 29, ponteiroJson := "" }
def cmd_div_575c4f6bcdb8f377_comando : BrLaw.Regras.ComandoAlterador := { artComando := 1800, artTranscrito := 700, textoComando := "Art. 3º O artigo 18 da lei nº 4.467, de 21 de junho de 2012, passa a vigorar\ncom a seguinte redação:", textoTranscrito := "“Art. 7º Através da presente lei, fica definido que o valor da diária a ser" }
theorem cmd_div_575c4f6bcdb8f377 : BrLaw.Evidencia.ComandoAlteradorDivergenteConfere cmd_div_575c4f6bcdb8f377_evidencia cmd_div_575c4f6bcdb8f377_comando := by decide +kernel

-- LC 168/2025 | verificada_no_kernel | Comando alterador declara o Art. 122, mas transcreve o Art. 88
def cmd_div_af925376cec77bb6_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "comando_alterador_divergente", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2025-12-10;168", sourceId := 11602, snapshot := "txt/11602.txt", sha256 := "ffe7bd894f117a6d981e4f1fc88733313d520a9a7dca70a31a59d5ef5e3cad52", trechoExato := "Art. 1º O Art. 122, da Lei Complementar nº 154/2024 de 04 de abril de 2024\npassa a vigorar com a seguinte alteração:\n\nfa)\n\nSeção IV\n\n8. Da gratificação por extensão de carga horária de trabalho.\n\n[..J]\n\nArt. 88. AO ocupante de um único cargo efetivo de professor poderá ser", inicio := 447, fim := 720, linhaInicio := 14, linhaFim := 25, ponteiroJson := "" }
def cmd_div_af925376cec77bb6_comando : BrLaw.Regras.ComandoAlterador := { artComando := 12200, artTranscrito := 8800, textoComando := "Art. 1º O Art. 122, da Lei Complementar nº 154/2024 de 04 de abril de 2024\npassa a vigorar com a seguinte alteração:", textoTranscrito := "Art. 88. AO ocupante de um único cargo efetivo de professor poderá ser" }
theorem cmd_div_af925376cec77bb6 : BrLaw.Evidencia.ComandoAlteradorDivergenteConfere cmd_div_af925376cec77bb6_evidencia cmd_div_af925376cec77bb6_comando := by decide +kernel

-- LO 2132/1989 | verificada_no_kernel | Comando alterador declara o Art. 29, mas transcreve o Art. 2
def cmd_div_bd1bda105ec5e7d6_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "comando_alterador_divergente", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1989-11-08;2132", sourceId := 13040, snapshot := "txt/13040.txt", sha256 := "1ecc4e51763cdeb88c71334fb3d174b9bd5c6b9e3873fdb11ecc247dae4601ea", trechoExato := "                Art. 1º   O Artigo 29 da Lei Municipal nº 1657, de 10 de dezembro de 1986 , passa a ter a\n              seguinte redação:\n\n\n                    \"Art. 2º Os diretores das escolas, serão eleitos pelo voto direto dos professores, dos", inicio := 747, fim := 993, linhaInicio := 27, linhaFim := 31, ponteiroJson := "" }
def cmd_div_bd1bda105ec5e7d6_comando : BrLaw.Regras.ComandoAlterador := { artComando := 2900, artTranscrito := 200, textoComando := "                Art. 1º   O Artigo 29 da Lei Municipal nº 1657, de 10 de dezembro de 1986 , passa a ter a\n              seguinte redação:", textoTranscrito := "\"Art. 2º Os diretores das escolas, serão eleitos pelo voto direto dos professores, dos" }
theorem cmd_div_bd1bda105ec5e7d6 : BrLaw.Evidencia.ComandoAlteradorDivergenteConfere cmd_div_bd1bda105ec5e7d6_evidencia cmd_div_bd1bda105ec5e7d6_comando := by decide +kernel

end BrLaw.Achados.Mcr
