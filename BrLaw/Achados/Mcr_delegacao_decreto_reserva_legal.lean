import BrLaw.Evidencia.Base
import BrLaw.Evidencia.Delegacao

/-!
# BrLaw.Achados.Mcr

Arquivo gerado automaticamente por `scripts/gen_lean.py`.
Cada achado gera uma proposição para checagem pelo kernel (`decide +kernel`),
distinguindo decodificação verificada no kernel (testemunhas em `BrLaw.Evidencia`) de
regras sobre dados extraídos sem prova da extração (`RegraSobreDadosExtraidos`).
-/
namespace BrLaw.Achados.Mcr

-- LO 5174/2020 | verificada_no_kernel | Delega a Decreto a atualização da Tabela de Valores do IPTU sem vínculo a índice oficial de correção monetária (CTN art. 97, II; Súmula 160/STJ)
def deleg_dec_0c916b86df16eef6_clausula : BrLaw.Evidencia.FonteTrecho := { papel := "clausula_delegacao_decreto", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-04-23;5174", sourceId := 10028, snapshot := "txt/10028.txt", sha256 := "cb67223ec0be93975ed18f10719eb5a3e2ef012d49681c257c09d9b55f8a97c4", trechoExato := "Art. 20 A atualização do Anexo 11 e Anexo 111 - Tabela de Valores por m2 se\nfará através de Decreto do Executivo Municipal.", inicio := 1446, fim := 1569, linhaInicio := 34, linhaFim := 35, ponteiroJson := "" }
theorem deleg_dec_0c916b86df16eef6 : BrLaw.Evidencia.DelegacaoDecretoReservaLegalConfere deleg_dec_0c916b86df16eef6_clausula { materia := .atualizacaoTabelaIptuSemIndice, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := false } := by decide +kernel

-- LO 4372/2011 | verificada_no_kernel | Delega a Decreto a fixação do valor de multa sem faixa legal (piso/teto) na norma (CF/88 art. 5º, II; CTN art. 97, V)
def deleg_dec_12544a252f9e5c31_clausula : BrLaw.Evidencia.FonteTrecho := { papel := "clausula_delegacao_decreto", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2011-12-06;4372", sourceId := 1404, snapshot := "txt/1404.txt", sha256 := "50cdd2dd97642be0baf2eca557d627a0e4654e3a8446f8a1550914c45e7885c8", trechoExato := "Art. 29 ? As multas terão seus valores fixados através de decreto\nregulamentar, conforme a gravidade da infração, e serão fiscalizadas pela Secretaria\nMunicipal de Cultura, devendo o montante ser recolhido à Fazenda Municipal, no prazo\nde até 05 (cinco) dias da notificação, ou no mesmo prazo ser interposto recurso ao Prefeito\nMunicipal.", inicio := 13094, fim := 13432, linhaInicio := 332, linhaFim := 336, ponteiroJson := "" }
theorem deleg_dec_12544a252f9e5c31 : BrLaw.Evidencia.DelegacaoDecretoReservaLegalConfere deleg_dec_12544a252f9e5c31_clausula { materia := .fixacaoMultaSemFaixa, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := false } := by decide +kernel

-- LO 5451/2023 | verificada_no_kernel | Delega a Decreto a fixação do valor de multa sem faixa legal (piso/teto) na norma (CF/88 art. 5º, II; CTN art. 97, V)
def deleg_dec_19d7c19dfe349a1c_clausula : BrLaw.Evidencia.FonteTrecho := { papel := "clausula_delegacao_decreto", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2023-10-05;5451", sourceId := 10992, snapshot := "txt/10992.txt", sha256 := "4ec2991283e1b2d27c14672e426a422053a174186d354ce0a6afefb58e506cf3", trechoExato := "Art. 3º A fixação do valor e do procedimento para fiscalização e aplicação\nda multa serão definidos pelo Poder Executivo Municipal através de Decreto.", inicio := 1435, fim := 1585, linhaInicio := 38, linhaFim := 39, ponteiroJson := "" }
theorem deleg_dec_19d7c19dfe349a1c : BrLaw.Evidencia.DelegacaoDecretoReservaLegalConfere deleg_dec_19d7c19dfe349a1c_clausula { materia := .fixacaoMultaSemFaixa, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := false } := by decide +kernel

-- LO 5100/2018 | verificada_no_kernel | Delega a Decreto a atualização da Tabela de Valores do IPTU sem vínculo a índice oficial de correção monetária (CTN art. 97, II; Súmula 160/STJ)
def deleg_dec_224d29d40bba61a3_clausula : BrLaw.Evidencia.FonteTrecho := { papel := "clausula_delegacao_decreto", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2018-12-19;5100", sourceId := 9657, snapshot := "txt/9657.txt", sha256 := "ce59ba68457bb8b1413ed59b2180d5f0381bfb4dc585b44aecfb78c96248ceb0", trechoExato := "Art. 2º A atualização do Anexo Il e Anexo Ill - Tabela de Valores por m? se\nfará através de Decreto do Executivo Municipal.", inicio := 1046, fim := 1169, linhaInicio := 27, linhaFim := 28, ponteiroJson := "" }
theorem deleg_dec_224d29d40bba61a3 : BrLaw.Evidencia.DelegacaoDecretoReservaLegalConfere deleg_dec_224d29d40bba61a3_clausula { materia := .atualizacaoTabelaIptuSemIndice, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := false } := by decide +kernel

-- LO 3053/1996 | verificada_no_kernel | Delega a Decreto a fixação do valor de multa sem faixa legal (piso/teto) na norma (CF/88 art. 5º, II; CTN art. 97, V)
def deleg_dec_58687d2669501185_clausula : BrLaw.Evidencia.FonteTrecho := { papel := "clausula_delegacao_decreto", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1996-07-08;3053", sourceId := 15378, snapshot := "txt/15378.txt", sha256 := "8868518a8b4c878ce6ac0f31c0c183f1189d5aebbebfc78ec748c6afe8f25e4d", trechoExato := "§ 1º O valor da multa inicial será fixado através de Decreto Municipal.", inicio := 79269, fim := 79340, linhaInicio := 1661, linhaFim := 1661, ponteiroJson := "" }
theorem deleg_dec_58687d2669501185 : BrLaw.Evidencia.DelegacaoDecretoReservaLegalConfere deleg_dec_58687d2669501185_clausula { materia := .fixacaoMultaSemFaixa, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := false } := by decide +kernel

-- LO 5221/2020 | verificada_no_kernel | Delega a Decreto a atualização da Tabela de Valores do IPTU sem vínculo a índice oficial de correção monetária (CTN art. 97, II; Súmula 160/STJ)
def deleg_dec_6999decc3d1f262a_clausula : BrLaw.Evidencia.FonteTrecho := { papel := "clausula_delegacao_decreto", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-12-17;5221", sourceId := 10217, snapshot := "txt/10217.txt", sha256 := "892c3ca79e7c158be68a2a3d0d91cc08398e6d6cf75a724dee6e126c470640ae", trechoExato := "Art. 2º A Atualização do Anexo Il e Anexo Ill - Tabela de Valores por m? se\nfará através de decreto do Executivo Municipal.", inicio := 1039, fim := 1162, linhaInicio := 27, linhaFim := 28, ponteiroJson := "" }
theorem deleg_dec_6999decc3d1f262a : BrLaw.Evidencia.DelegacaoDecretoReservaLegalConfere deleg_dec_6999decc3d1f262a_clausula { materia := .atualizacaoTabelaIptuSemIndice, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := false } := by decide +kernel

-- LO 5292/2021 | verificada_no_kernel | Delega a Decreto a atualização da Tabela de Valores do IPTU sem vínculo a índice oficial de correção monetária (CTN art. 97, II; Súmula 160/STJ)
def deleg_dec_6eb19d7284393efb_clausula : BrLaw.Evidencia.FonteTrecho := { papel := "clausula_delegacao_decreto", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2021-12-13;5292", sourceId := 10488, snapshot := "txt/10488.txt", sha256 := "3beb5f2572bd8eb6c1a24285dc50e81466bea644a5d64889e1104b75acef00b8", trechoExato := "Art. 2º A Atualização do Anexo Il e Anexo Ill - Tabela de Valores por m? se\nfará através de decreto do Executivo Municipal.", inicio := 1037, fim := 1160, linhaInicio := 26, linhaFim := 27, ponteiroJson := "" }
theorem deleg_dec_6eb19d7284393efb : BrLaw.Evidencia.DelegacaoDecretoReservaLegalConfere deleg_dec_6eb19d7284393efb_clausula { materia := .atualizacaoTabelaIptuSemIndice, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := false } := by decide +kernel

-- LO 5006/2017 | verificada_no_kernel | Delega a Decreto a atualização da Tabela de Valores do IPTU sem vínculo a índice oficial de correção monetária (CTN art. 97, II; Súmula 160/STJ)
def deleg_dec_dc2f4ad99b3d612d_clausula : BrLaw.Evidencia.FonteTrecho := { papel := "clausula_delegacao_decreto", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2017-12-21;5006", sourceId := 9270, snapshot := "txt/9270.txt", sha256 := "cce24c2461e4dba9fff099e6beda2e77d4f8c7fd83aa7effcfb7da5148423743", trechoExato := "Art. 2° A Atualização do Anexo 11 e Anexo 111 - Tabela de Valores por m2 se\nfará através de decreto do Executivo Municipal.", inicio := 1573, fim := 1696, linhaInicio := 35, linhaFim := 36, ponteiroJson := "" }
theorem deleg_dec_dc2f4ad99b3d612d : BrLaw.Evidencia.DelegacaoDecretoReservaLegalConfere deleg_dec_dc2f4ad99b3d612d_clausula { materia := .atualizacaoTabelaIptuSemIndice, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := false } := by decide +kernel

-- LC 122/2019 | verificada_no_kernel | Autoriza o Executivo a conceder ou estabelecer redução tributária por Decreto (CF/88 art. 150, I e § 6º; CTN art. 97, VI)
def deleg_dec_e431a734d1a8a1ae_clausula : BrLaw.Evidencia.FonteTrecho := { papel := "clausula_delegacao_decreto", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2019-12-18;122", sourceId := 9954, snapshot := "txt/9954.txt", sha256 := "1d458266be2cdfd33cc21ad4d668f0424ee3d3b82563be58466460b6811de81c", trechoExato := "§ 4° O Poder Executivo fica autorizado a estabelecer, por Decreto,\nredução sobre o ISSQN Fixo para os recolhimentos que ocorrerem dentro dos\nprazos fixados, pagos à vista e em parcela única, limitada a 20% (vinte por\ncento) do tributo, exceto na hipótese do primeiro ano de atividade.", inicio := 3770, fim := 4054, linhaInicio := 73, linhaFim := 76, ponteiroJson := "" }
theorem deleg_dec_e431a734d1a8a1ae : BrLaw.Evidencia.DelegacaoDecretoReservaLegalConfere deleg_dec_e431a734d1a8a1ae_clausula { materia := .reducaoTributaria, instrumento := .decreto, possuiLimiteInflacaoOuFaixaLegal := false } := by decide +kernel

end BrLaw.Achados.Mcr
