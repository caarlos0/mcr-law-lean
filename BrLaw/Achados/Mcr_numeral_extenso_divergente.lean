import BrLaw.Evidencia.Base
import BrLaw.Evidencia.Valores

/-!
# BrLaw.Achados.Mcr

Arquivo gerado automaticamente por `scripts/gen_lean.py`.
Cada achado gera uma proposição para checagem pelo kernel (`decide +kernel`),
distinguindo decodificação verificada no kernel (testemunhas em `BrLaw.Evidencia`) de
regras sobre dados extraídos sem prova da extração (`RegraSobreDadosExtraidos`).
-/
namespace BrLaw.Achados.Mcr

-- LO 4454/2012 | verificada_no_kernel | Valor numérico (R$ 95.500,00) diverge do valor por extenso (R$ 95.000,00)
def num_extenso_18c404e63988bf25_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "numeral_extenso", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2012-05-25;4454", sourceId := 1112, snapshot := "txt/1112.txt", sha256 := "ebc99cb4750b53c7c71f7e7c228e4e233028da13e9749b37254650a50c96604d", trechoExato := "R$ 95.500,00 (noventa e cinco mil\nreais)", inicio := 1659, fim := 1699, linhaInicio := 46, linhaFim := 47, ponteiroJson := "" }
theorem num_extenso_18c404e63988bf25 : BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere num_extenso_18c404e63988bf25_evidencia none (.centavos .brl) 9550000 9500000 := by decide +kernel

-- LO 2399/1991 | verificada_no_kernel | Valor numérico (Cr$ 111.006,00) diverge do valor por extenso (Cr$ 111.000,00)
def num_extenso_1dc7093446fe4f18_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "numeral_extenso", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1991-02-28;2399", sourceId := 13501, snapshot := "txt/13501.txt", sha256 := "0b71bb0c818e3b8d6065a377a4cd021c759e359c5e8ee96f6320d4a9c708f57d", trechoExato := "Cr$ 111.006,00 (cento e onze mil cruzeiros)", inicio := 789, fim := 832, linhaInicio := 19, linhaFim := 19, ponteiroJson := "" }
def num_extenso_1dc7093446fe4f18_evidencia_data : BrLaw.Evidencia.FonteTrecho := { papel := "data_norma", tipoFonte := .catalogoSapl, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1991-02-28;2399", sourceId := 13501, snapshot := "catalog.json?source_id=13501", sha256 := "e5ee9adbbd642863e04e8f076a497c3673b3160d7835d2d6b5c085840865fc1e", trechoExato := "\"data\":\"1991-02-28\"", inicio := 12, fim := 31, linhaInicio := 1, linhaFim := 1, ponteiroJson := "/data" }
theorem num_extenso_1dc7093446fe4f18 : BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere num_extenso_1dc7093446fe4f18_evidencia (some num_extenso_1dc7093446fe4f18_evidencia_data) (.centavos .cr) 11100600 11100000 := by decide +kernel

-- LO 870/1972 | verificada_no_kernel | Valor numérico (Cr$ 45.560,00) diverge do valor por extenso (Cr$ 4.560,00)
def num_extenso_22f8b204559b4b1e_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "numeral_extenso", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1972-08-17;870", sourceId := 13663, snapshot := "txt/13663.txt", sha256 := "c633304052916e5906b3bb8d6f2267817bb954a89e48331d9010e733735c9300", trechoExato := "Cr$ 45560,00 (QUATRO MIL, QUINHENTOS E SESSENTA CRUZEIROS)", inicio := 746, fim := 804, linhaInicio := 18, linhaFim := 18, ponteiroJson := "" }
def num_extenso_22f8b204559b4b1e_evidencia_data : BrLaw.Evidencia.FonteTrecho := { papel := "data_norma", tipoFonte := .catalogoSapl, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1972-08-17;870", sourceId := 13663, snapshot := "catalog.json?source_id=13663", sha256 := "74db1d2f58bc2c74ee807d35ceabdae3bdc22ffd27794e8743c24dd278b54088", trechoExato := "\"data\":\"1972-08-17\"", inicio := 12, fim := 31, linhaInicio := 1, linhaFim := 1, ponteiroJson := "/data" }
theorem num_extenso_22f8b204559b4b1e : BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere num_extenso_22f8b204559b4b1e_evidencia (some num_extenso_22f8b204559b4b1e_evidencia_data) (.centavos .cr) 4556000 456000 := by decide +kernel

-- LO 2972/1995 | verificada_no_kernel | Valor numérico (R$ 44.000,04) diverge do valor por extenso (R$ 41.000,00)
def num_extenso_3236c1de977a281b_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "numeral_extenso", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1995-05-17;2972", sourceId := 13791, snapshot := "txt/13791.txt", sha256 := "9bb15e2bc47442c7f670155503fa37f96552db27d4e73b2ad7e3fffefe45d512", trechoExato := "R$ 44.000,04\n(quarenta e um mil reais)", inicio := 560, fim := 598, linhaInicio := 16, linhaFim := 17, ponteiroJson := "" }
theorem num_extenso_3236c1de977a281b : BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere num_extenso_3236c1de977a281b_evidencia none (.centavos .brl) 4400004 4100000 := by decide +kernel

-- LO 4454/2012 | verificada_no_kernel | Valor numérico (R$ 4.500,00) diverge do valor por extenso (R$ 4.000,00)
def num_extenso_559299798950e257_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "numeral_extenso", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2012-05-25;4454", sourceId := 1112, snapshot := "txt/1112.txt", sha256 := "ebc99cb4750b53c7c71f7e7c228e4e233028da13e9749b37254650a50c96604d", trechoExato := "R$ 4.500,00 (quatro mil\nreais)", inicio := 1763, fim := 1793, linhaInicio := 47, linhaFim := 48, ponteiroJson := "" }
theorem num_extenso_559299798950e257 : BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere num_extenso_559299798950e257_evidencia none (.centavos .brl) 450000 400000 := by decide +kernel

-- LO 2531/1991 | verificada_no_kernel | Valor numérico (Cr$ 8.690.000,00) diverge do valor por extenso (Cr$ 8.600.000,00)
def num_extenso_60ecba308f65d789_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "numeral_extenso", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1991-11-18;2531", sourceId := 13688, snapshot := "txt/13688.txt", sha256 := "3e984c016d91965689de678451b87121ad85cbee806fc16272f2269f2cebc9e8", trechoExato := "Cr$ 8.690.000,00\n(oito milhões, seiscentos mil cruzeiros)", inicio := 560, fim := 617, linhaInicio := 14, linhaFim := 15, ponteiroJson := "" }
def num_extenso_60ecba308f65d789_evidencia_data : BrLaw.Evidencia.FonteTrecho := { papel := "data_norma", tipoFonte := .catalogoSapl, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1991-11-18;2531", sourceId := 13688, snapshot := "catalog.json?source_id=13688", sha256 := "7c50d7d1ed2bec0a7f16eb780908f44d00437d54bb19a59bccb9992a1269a0c7", trechoExato := "\"data\":\"1991-11-18\"", inicio := 12, fim := 31, linhaInicio := 1, linhaFim := 1, ponteiroJson := "/data" }
theorem num_extenso_60ecba308f65d789 : BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere num_extenso_60ecba308f65d789_evidencia (some num_extenso_60ecba308f65d789_evidencia_data) (.centavos .cr) 869000000 860000000 := by decide +kernel

-- LC 2/1993 | verificada_no_kernel | Valor numérico (40,00%) diverge do valor por extenso (10,00%)
def num_extenso_657c36e7ba2b0693_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "numeral_extenso", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:1993-12-21;2", sourceId := 13115, snapshot := "txt/13115.txt", sha256 := "3f5d1eb89ade73022f105d083869631b4fc3f0a983147f039a532fbe4cf1b2a6", trechoExato := "40%\n(dez por cento)", inicio := 64948, fim := 64967, linhaInicio := 1784, linhaFim := 1785, ponteiroJson := "" }
theorem num_extenso_657c36e7ba2b0693 : BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere num_extenso_657c36e7ba2b0693_evidencia none .centesimosPercentuais 4000 1000 := by decide +kernel

-- LO 2853/1993 | verificada_no_kernel | Valor numérico (CR$ 900.000,06) diverge do valor por extenso (CR$ 900.000,00)
def num_extenso_6da66542b08f77dd_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "numeral_extenso", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1993-11-29;2853", sourceId := 13294, snapshot := "txt/13294.txt", sha256 := "91891f4e80e8f4f7ab0a440a91790bce98182985705bf5291690453121dfbafd", trechoExato := "CR$ 900.000,06 (novecentos mil cruzeiros reais)", inicio := 577, fim := 624, linhaInicio := 16, linhaFim := 16, ponteiroJson := "" }
def num_extenso_6da66542b08f77dd_evidencia_data : BrLaw.Evidencia.FonteTrecho := { papel := "data_norma", tipoFonte := .catalogoSapl, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1993-11-29;2853", sourceId := 13294, snapshot := "catalog.json?source_id=13294", sha256 := "f6f74b8528f36ee88461a5889679e27244e9dada1ab83a8b2c5553371773fff2", trechoExato := "\"data\":\"1993-11-29\"", inicio := 12, fim := 31, linhaInicio := 1, linhaFim := 1, ponteiroJson := "/data" }
theorem num_extenso_6da66542b08f77dd : BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere num_extenso_6da66542b08f77dd_evidencia (some num_extenso_6da66542b08f77dd_evidencia_data) (.centavos .crReal) 90000006 90000000 := by decide +kernel

-- LO 3730/2006 | verificada_no_kernel | Valor numérico (R$ 2.260.000,00) diverge do valor por extenso (R$ 2.000.260,00)
def num_extenso_7f97fd6cbcb1e7ae_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "numeral_extenso", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2006-12-28;3730", sourceId := 15702, snapshot := "txt/15702.txt", sha256 := "3ccb7413bd1947d26f812f031f60757dd87aa73c7f00f24ea1c57e77334dd98d", trechoExato := "R$ 2.260.000,00 (dois milhões duzentos e\nsessenta reais)", inicio := 1089, fim := 1145, linhaInicio := 21, linhaFim := 22, ponteiroJson := "" }
theorem num_extenso_7f97fd6cbcb1e7ae : BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere num_extenso_7f97fd6cbcb1e7ae_evidencia none (.centavos .brl) 226000000 200026000 := by decide +kernel

-- LO 5423/2023 | verificada_no_kernel | Valor numérico (20,00%) diverge do valor por extenso (10,00%)
def num_extenso_887dd2272fbd9e78_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "numeral_extenso", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2023-06-01;5423", sourceId := 10912, snapshot := "txt/10912.txt", sha256 := "deac70a68bfa4157170e037ab0c2836ebba4062ef7ef29b6514d3bc12e2d67be", trechoExato := "20% (dez por cento)", inicio := 5839, fim := 5858, linhaInicio := 93, linhaFim := 93, ponteiroJson := "" }
theorem num_extenso_887dd2272fbd9e78 : BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere num_extenso_887dd2272fbd9e78_evidencia none .centesimosPercentuais 2000 1000 := by decide +kernel

-- LO 2118/1989 | verificada_no_kernel | Valor numérico (NCz$ 360.400,00) diverge do valor por extenso (NCz$ 360.000,00)
def num_extenso_8983ed5c9dba0da1_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "numeral_extenso", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1989-10-24;2118", sourceId := 12914, snapshot := "txt/12914.txt", sha256 := "f9cb74bf1c034654a9cb1db7a8270e01400f65db929f10b7744f8552c0fe48d5", trechoExato := "NCz$ 360.400,00 (trezentos e sessenta\nmil cruzados novos)", inicio := 545, fim := 602, linhaInicio := 14, linhaFim := 15, ponteiroJson := "" }
theorem num_extenso_8983ed5c9dba0da1 : BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere num_extenso_8983ed5c9dba0da1_evidencia none (.centavos .ncz) 36040000 36000000 := by decide +kernel

-- LO 5232/2021 | verificada_no_kernel | Valor numérico (R$ 464.666,67) diverge do valor por extenso (R$ 464.664,67)
def num_extenso_934596a0cd382a32_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "numeral_extenso", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2021-03-31;5232", sourceId := 10284, snapshot := "txt/10284.txt", sha256 := "e875136579354c75f8ee4109d3c9339fc439bc4aa57887e9f67dfd47246beacb", trechoExato := "R$ 464.666,67 (quatrocentos\ne sessenta e quatro mil, seiscentos e sessenta e quatro reais e sessenta e sete centavos)", inicio := 3816, fim := 3933, linhaInicio := 58, linhaFim := 59, ponteiroJson := "" }
theorem num_extenso_934596a0cd382a32 : BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere num_extenso_934596a0cd382a32_evidencia none (.centavos .brl) 46466667 46466467 := by decide +kernel

-- LO 4579/2013 | verificada_no_kernel | Valor numérico (R$ 926.000,00) diverge do valor por extenso (R$ 96.000,00)
def num_extenso_9377d90b9caed324_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "numeral_extenso", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2013-08-28;4579", sourceId := 1592, snapshot := "txt/1592.txt", sha256 := "62107f5093a1f6923cb304f77678c8db8e43c8e63a5b87d2950dc3a7a4df0488", trechoExato := "R$ 926.000,00\n(noventa e seis mil reais)", inicio := 717, fim := 757, linhaInicio := 23, linhaFim := 24, ponteiroJson := "" }
theorem num_extenso_9377d90b9caed324 : BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere num_extenso_9377d90b9caed324_evidencia none (.centavos .brl) 92600000 9600000 := by decide +kernel

-- LO 4839/2016 | verificada_no_kernel | Valor numérico (R$ 4.564,48) diverge do valor por extenso (R$ 4.567,48)
def num_extenso_98868f1fa3b463cf_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "numeral_extenso", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2016-03-14;4839", sourceId := 1929, snapshot := "txt/1929.txt", sha256 := "01db46b2226f1709e0d8a99438e8daed460eec775e47fa929605c435478baa87", trechoExato := "R$ 4.564,48 (quatro mil, quinhentos\ne sessenta e sete reais e quarenta e oito centavos)", inicio := 1450, fim := 1537, linhaInicio := 30, linhaFim := 31, ponteiroJson := "" }
theorem num_extenso_98868f1fa3b463cf : BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere num_extenso_98868f1fa3b463cf_evidencia none (.centavos .brl) 456448 456748 := by decide +kernel

-- LO 2785/1993 | verificada_no_kernel | Valor numérico (0,89%) diverge do valor por extenso (0,20%)
def num_extenso_adf95586ae37fc61_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "numeral_extenso", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1993-01-26;2785", sourceId := 13216, snapshot := "txt/13216.txt", sha256 := "6993608fc764ab99b3a1af45e3c03bd460f23ed7ebedcba957a99a20b1d086e9", trechoExato := "0,89% (vinte centésimos por cento)", inicio := 662, fim := 696, linhaInicio := 17, linhaFim := 17, ponteiroJson := "" }
theorem num_extenso_adf95586ae37fc61 : BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere num_extenso_adf95586ae37fc61_evidencia none .centesimosPercentuais 89 20 := by decide +kernel

-- LO 4904/2016 | verificada_no_kernel | Valor numérico (20,00%) diverge do valor por extenso (10,00%)
def num_extenso_b2c4875d2ef0d973_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "numeral_extenso", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2016-12-16;4904", sourceId := 8902, snapshot := "txt/8902.txt", sha256 := "8f53dfc0d3b633db303594b49134714feb675409a8e7db22b63926278fa99c56", trechoExato := "20% (dez por cento)", inicio := 7295, fim := 7314, linhaInicio := 114, linhaFim := 114, ponteiroJson := "" }
theorem num_extenso_b2c4875d2ef0d973 : BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere num_extenso_b2c4875d2ef0d973_evidencia none .centesimosPercentuais 2000 1000 := by decide +kernel

-- LO 5310/2022 | verificada_no_kernel | Valor numérico (16,00%) diverge do valor por extenso (10,16%)
def num_extenso_b7ceb27c41e8d9e3_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "numeral_extenso", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2022-02-22;5310", sourceId := 10530, snapshot := "txt/10530.txt", sha256 := "0a9eb7650ccce44fed2bbc8e240e36a689ee64d9fb72b0137765645676e399c6", trechoExato := "16% (dez inteiros e\ndezesseis centésimos por cento)", inicio := 900, fim := 951, linhaInicio := 24, linhaFim := 25, ponteiroJson := "" }
theorem num_extenso_b7ceb27c41e8d9e3 : BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere num_extenso_b7ceb27c41e8d9e3_evidencia none .centesimosPercentuais 1600 1016 := by decide +kernel

-- LO 2883/1994 | verificada_no_kernel | Valor numérico (40,00%) diverge do valor por extenso (10,00%)
def num_extenso_c148cafd732320d4_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "numeral_extenso", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1994-04-29;2883", sourceId := 13489, snapshot := "txt/13489.txt", sha256 := "708121d2fe34072eef09024e77aaef0e1a67b9216d2ec74b57286330c367b96d", trechoExato := "40% (dez por cento)", inicio := 1088, fim := 1107, linhaInicio := 24, linhaFim := 24, ponteiroJson := "" }
theorem num_extenso_c148cafd732320d4 : BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere num_extenso_c148cafd732320d4_evidencia none .centesimosPercentuais 4000 1000 := by decide +kernel

-- LO 2795/1993 | verificada_no_kernel | Valor numérico (34,00%) diverge do valor por extenso (35,00%)
def num_extenso_cb68cb7bb6f2c95d_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "numeral_extenso", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1993-03-30;2795", sourceId := 13224, snapshot := "txt/13224.txt", sha256 := "19b9bf95b74c30c0abeb2724e06b595d458a5dc21a488ee94f2bfde43982b081", trechoExato := "34% (trinta e cinco por cento)", inicio := 1920, fim := 1950, linhaInicio := 40, linhaFim := 40, ponteiroJson := "" }
theorem num_extenso_cb68cb7bb6f2c95d : BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere num_extenso_cb68cb7bb6f2c95d_evidencia none .centesimosPercentuais 3400 3500 := by decide +kernel

-- LO 4850/2016 | verificada_no_kernel | Valor numérico (R$ 1.432,52) diverge do valor por extenso (R$ 1.432,00)
def num_extenso_d788f94bc1930d42_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "numeral_extenso", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2016-04-14;4850", sourceId := 1941, snapshot := "txt/1941.txt", sha256 := "abe87e2f469ee9d7f37a6a2399083b0d7e23697b2bc68ebe2868ed014a8071f2", trechoExato := "R$ 1.432,52 (um mil, quatrocentos e trinta e dois reais)", inicio := 1454, fim := 1510, linhaInicio := 35, linhaFim := 35, ponteiroJson := "" }
theorem num_extenso_d788f94bc1930d42 : BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere num_extenso_d788f94bc1930d42_evidencia none (.centavos .brl) 143252 143200 := by decide +kernel

-- LC 1/1993 | verificada_no_kernel | Valor numérico (20,00%) diverge do valor por extenso (25,00%)
def num_extenso_da62347cfe43a91b_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "numeral_extenso", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:1993-10-06;1", sourceId := 13117, snapshot := "txt/13117.txt", sha256 := "2f28d70bd764f75429ab35437c04cc6eb613b0930380bd3ac7cfad206270a9eb", trechoExato := "20% (vinte e cinco por cento)", inicio := 39006, fim := 39035, linhaInicio := 830, linhaFim := 830, ponteiroJson := "" }
theorem num_extenso_da62347cfe43a91b : BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere num_extenso_da62347cfe43a91b_evidencia none .centesimosPercentuais 2000 2500 := by decide +kernel

-- LO 4688/2014 | verificada_no_kernel | Valor numérico (R$ 77.663,57) diverge do valor por extenso (R$ 77.663,59)
def num_extenso_decafc81813131a4_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "numeral_extenso", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2014-08-14;4688", sourceId := 1746, snapshot := "txt/1746.txt", sha256 := "efb24706a5af10656beb75a1d088c0c15892327ef539d42cd82c2a93dfd634a9", trechoExato := "R$ 77.663,57\n(setenta e sete mil, seiscentos e sessenta e três reais e cinquenta e nove centavos)", inicio := 662, fim := 759, linhaInicio := 14, linhaFim := 15, ponteiroJson := "" }
theorem num_extenso_decafc81813131a4 : BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere num_extenso_decafc81813131a4_evidencia none (.centavos .brl) 7766357 7766359 := by decide +kernel

-- LO 3684/2006 | verificada_no_kernel | Valor numérico (R$ 2.605.000,00) diverge do valor por extenso (R$ 2.605,00)
def num_extenso_e2a3f5a7bcc9a11f_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "numeral_extenso", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2006-06-20;3684", sourceId := 15689, snapshot := "txt/15689.txt", sha256 := "02b6c86d2658efd405273c9be4b2daddc69cd181cdc2ee01070f2a902bc2155a", trechoExato := "R$ 2.605.000,00 (dois mil, seiscentos e cinco reais)", inicio := 593, fim := 645, linhaInicio := 14, linhaFim := 14, ponteiroJson := "" }
theorem num_extenso_e2a3f5a7bcc9a11f : BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere num_extenso_e2a3f5a7bcc9a11f_evidencia none (.centavos .brl) 260500000 260500 := by decide +kernel

-- LO 852/1972 | verificada_no_kernel | Valor numérico (Cr$ 31.600,00) diverge do valor por extenso (Cr$ 3.600,00)
def num_extenso_f4f993831264ff3c_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "numeral_extenso", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1972-08-17;852", sourceId := 13579, snapshot := "txt/13579.txt", sha256 := "b5cbde039829a70383958570509f368df8b3572d59637ac7f54073f6f23ab240", trechoExato := "CR$ 31600,00 (TRÊS MIL E SEISCENTOS CRUZEIROS)", inicio := 719, fim := 765, linhaInicio := 17, linhaFim := 17, ponteiroJson := "" }
def num_extenso_f4f993831264ff3c_evidencia_data : BrLaw.Evidencia.FonteTrecho := { papel := "data_norma", tipoFonte := .catalogoSapl, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1972-08-17;852", sourceId := 13579, snapshot := "catalog.json?source_id=13579", sha256 := "81408b59f3467544b049652c2b0a9973325420473c127e3383c7667e9f8bde78", trechoExato := "\"data\":\"1972-08-17\"", inicio := 12, fim := 31, linhaInicio := 1, linhaFim := 1, ponteiroJson := "/data" }
theorem num_extenso_f4f993831264ff3c : BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere num_extenso_f4f993831264ff3c_evidencia (some num_extenso_f4f993831264ff3c_evidencia_data) (.centavos .cr) 3160000 360000 := by decide +kernel

end BrLaw.Achados.Mcr
