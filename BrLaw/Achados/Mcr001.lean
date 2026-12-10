import BrLaw.Model
import BrLaw.Texto
import BrLaw.Historico
import BrLaw.Regras

/-!
# BrLaw.Achados.Mcr001

Arquivo gerado automaticamente por `scripts/gen_lean.py`.
Cada achado possui um teorema verificado pelo kernel (`decide +kernel`).
-/
namespace BrLaw.Achados.Mcr001

-- MCR-00001 | LO 4767/2015 | LO 4353/2011 já revogada por LO 4658/2014 (20140507) e revogada novamente em 20150625
theorem rev_dup_00001 : BrLaw.Regras.revogacaoDuplicada 20140507 20150625 = true := by decide +kernel

-- MCR-00002 | LO 5585/2025 | Publicação (20250526) anterior à sanção (20250528)
theorem pub_ant_00002 : BrLaw.Regras.publicacaoAnteriorSancao 20250528 20250526 = true := by decide +kernel

-- MCR-00003 | LO 5553/2024 | Publicação (20241220) anterior à sanção (20250118)
theorem pub_ant_00003 : BrLaw.Regras.publicacaoAnteriorSancao 20250118 20241220 = true := by decide +kernel

-- MCR-00004 | LO 5534/2024 | Remissão à norma revogada LO 3087/1997
def rem_norma_rev_00004_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00004 : BrLaw.avaliar rem_norma_rev_00004_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00005 | LO 5534/2024 | Remissão à norma revogada LO 2393/1990
def rem_norma_rev_00005_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00005 : BrLaw.avaliar rem_norma_rev_00005_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00006 | LO 5530/2024 | Publicação (20240823) anterior à sanção (20240826)
theorem pub_ant_00006 : BrLaw.Regras.publicacaoAnteriorSancao 20240826 20240823 = true := by decide +kernel

-- MCR-00007 | LO 5492/2024 | Cláusula genérica de revogação vedada após LC 107/2001 (20240222)
theorem rev_gen_00007 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20240222 = true := by decide +kernel

-- MCR-00008 | LO 5478/2023 | Cláusula genérica de revogação vedada após LC 107/2001 (20231214)
theorem rev_gen_00008 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20231214 = true := by decide +kernel

-- MCR-00009 | LO 5477/2023 | Remissão à norma revogada LC 57/2008
def rem_norma_rev_00009_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00009 : BrLaw.avaliar rem_norma_rev_00009_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00010 | LO 5364/2022 | Cláusula genérica de revogação vedada após LC 107/2001 (20220901)
theorem rev_gen_00010 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20220901 = true := by decide +kernel

-- MCR-00011 | LO 5364/2022 | Remissão à norma revogada LO 4609/2013
def rem_norma_rev_00011_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00011 : BrLaw.avaliar rem_norma_rev_00011_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00012 | LO 5364/2022 | Remissão à norma revogada LO 4609/2013
def rem_norma_rev_00012_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00012 : BrLaw.avaliar rem_norma_rev_00012_alvo ⟨1, 900, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00013 | LO 5250/2021 | Publicação (20210623) anterior à sanção (20210624)
theorem pub_ant_00013 : BrLaw.Regras.publicacaoAnteriorSancao 20210624 20210623 = true := by decide +kernel

-- MCR-00014 | LO 5233/2021 | Publicação (20210331) anterior à sanção (20210405)
theorem pub_ant_00014 : BrLaw.Regras.publicacaoAnteriorSancao 20210405 20210331 = true := by decide +kernel

-- MCR-00015 | LO 5231/2021 | Remissão à norma revogada LO 3744/2007
def rem_norma_rev_00015_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00015 : BrLaw.avaliar rem_norma_rev_00015_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00016 | LO 5226/2021 | Cláusula genérica de revogação vedada após LC 107/2001 (20210310)
theorem rev_gen_00016 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20210310 = true := by decide +kernel

-- MCR-00017 | LO 5208/2020 | Art. 3 declara Parágrafo único e parágrafo numerado (LC 95/1998, art. 10, II)
theorem par_conf_00017 : BrLaw.Regras.conflitoParagrafoUnico [1, 100] = true := by decide +kernel

-- MCR-00018 | LO 5199/2020 | Cláusula genérica de revogação vedada após LC 107/2001 (20200921)
theorem rev_gen_00018 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20200921 = true := by decide +kernel

-- MCR-00019 | LO 5193/2020 | Remissão à norma revogada LC 57/2008
def rem_norma_rev_00019_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00019 : BrLaw.avaliar rem_norma_rev_00019_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00020 | LO 5188/2020 | Cláusula genérica de revogação vedada após LC 107/2001 (20200812)
theorem rev_gen_00020 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20200812 = true := by decide +kernel

-- MCR-00021 | LO 5183/2020 | Cláusula genérica de revogação vedada após LC 107/2001 (20200708)
theorem rev_gen_00021 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20200708 = true := by decide +kernel

-- MCR-00022 | LO 5172/2020 | Remissão à norma revogada LO 3515/2003
def rem_norma_rev_00022_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00022 : BrLaw.avaliar rem_norma_rev_00022_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00023 | LO 5163/2020 | Cláusula genérica de revogação vedada após LC 107/2001 (20200309)
theorem rev_gen_00023 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20200309 = true := by decide +kernel

-- MCR-00024 | LO 5149/2019 | Cláusula genérica de revogação vedada após LC 107/2001 (20191206)
theorem rev_gen_00024 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20191206 = true := by decide +kernel

-- MCR-00025 | LO 5138/2019 | Remissão à norma revogada LO 3671/2006
def rem_norma_rev_00025_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00025 : BrLaw.avaliar rem_norma_rev_00025_alvo ⟨1, 100, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00026 | LO 5127/2019 | Cláusula genérica de revogação vedada após LC 107/2001 (20190624)
theorem rev_gen_00026 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20190624 = true := by decide +kernel

-- MCR-00027 | LO 5122/2019 | Cláusula genérica de revogação vedada após LC 107/2001 (20190515)
theorem rev_gen_00027 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20190515 = true := by decide +kernel

-- MCR-00028 | LO 5119/2019 | Cláusula genérica de revogação vedada após LC 107/2001 (20190515)
theorem rev_gen_00028 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20190515 = true := by decide +kernel

-- MCR-00029 | LO 5110/2019 | Cláusula genérica de revogação vedada após LC 107/2001 (20190321)
theorem rev_gen_00029 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20190321 = true := by decide +kernel

-- MCR-00030 | LO 5100/2018 | Cláusula genérica de revogação vedada após LC 107/2001 (20181219)
theorem rev_gen_00030 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20181219 = true := by decide +kernel

-- MCR-00031 | LO 5060/2018 | Cláusula genérica de revogação vedada após LC 107/2001 (20180627)
theorem rev_gen_00031 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20180627 = true := by decide +kernel

-- MCR-00032 | LO 5042/2018 | Publicação (20180323) anterior à sanção (20180420)
theorem pub_ant_00032 : BrLaw.Regras.publicacaoAnteriorSancao 20180420 20180323 = true := by decide +kernel

-- MCR-00033 | LO 5031/2018 | Cláusula genérica de revogação vedada após LC 107/2001 (20180327)
theorem rev_gen_00033 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20180327 = true := by decide +kernel

-- MCR-00034 | LO 4982/2017 | Remissão à norma revogada LO 4609/2013
def rem_norma_rev_00034_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00034 : BrLaw.avaliar rem_norma_rev_00034_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00035 | LO 4972/2017 | Cláusula genérica de revogação vedada após LC 107/2001 (20170913)
theorem rev_gen_00035 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20170913 = true := by decide +kernel

-- MCR-00036 | LO 4971/2017 | Cláusula genérica de revogação vedada após LC 107/2001 (20170913)
theorem rev_gen_00036 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20170913 = true := by decide +kernel

-- MCR-00037 | LO 4935/2017 | Cláusula genérica de revogação vedada após LC 107/2001 (20170606)
theorem rev_gen_00037 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20170606 = true := by decide +kernel

-- MCR-00038 | LO 4926/2017 | Remissão à norma revogada LO 4739/2015
def rem_norma_rev_00038_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00038 : BrLaw.avaliar rem_norma_rev_00038_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00039 | LO 4925/2017 | Cláusula genérica de revogação vedada após LC 107/2001 (20170504)
theorem rev_gen_00039 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20170504 = true := by decide +kernel

-- MCR-00040 | LO 4921/2017 | Cláusula genérica de revogação vedada após LC 107/2001 (20170425)
theorem rev_gen_00040 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20170425 = true := by decide +kernel

-- MCR-00041 | LO 4917/2017 | Cláusula genérica de revogação vedada após LC 107/2001 (20170322)
theorem rev_gen_00041 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20170322 = true := by decide +kernel

-- MCR-00042 | LO 4911/2016 | Remissão à norma revogada LO 4739/2015
def rem_norma_rev_00042_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00042 : BrLaw.avaliar rem_norma_rev_00042_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00043 | LO 4907/2016 | Cláusula genérica de revogação vedada após LC 107/2001 (20161226)
theorem rev_gen_00043 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20161226 = true := by decide +kernel

-- MCR-00044 | LO 4897/2016 | Cláusula genérica de revogação vedada após LC 107/2001 (20161123)
theorem rev_gen_00044 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20161123 = true := by decide +kernel

-- MCR-00045 | LO 4879/2016 | Palavra repetida: "mento mento"
theorem rep_00045 : BrLaw.Texto.palavrasRepetidas ["mento", "mento"] = [0] := by decide +kernel

-- MCR-00046 | LO 4863/2016 | Cláusula genérica de revogação vedada após LC 107/2001 (20160708)
theorem rev_gen_00046 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20160708 = true := by decide +kernel

-- MCR-00047 | LO 4849/2016 | Cláusula genérica de revogação vedada após LC 107/2001 (20160330)
theorem rev_gen_00047 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20160330 = true := by decide +kernel

-- MCR-00048 | LO 4846/2016 | Remissão à norma revogada LO 4739/2015
def rem_norma_rev_00048_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00048 : BrLaw.avaliar rem_norma_rev_00048_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00049 | LO 4841/2016 | Cláusula genérica de revogação vedada após LC 107/2001 (20160323)
theorem rev_gen_00049 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20160323 = true := by decide +kernel

-- MCR-00050 | LO 4840/2016 | Cláusula genérica de revogação vedada após LC 107/2001 (20160315)
theorem rev_gen_00050 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20160315 = true := by decide +kernel

-- MCR-00051 | LO 4833/2016 | Artigo duplicado: Art. 1
theorem dup_00051 : (BrLaw.duplicados [100, 100, 200]).contains 100 = true := by decide +kernel

-- MCR-00052 | LO 4828/2016 | Cláusula genérica de revogação vedada após LC 107/2001 (20160106)
theorem rev_gen_00052 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20160106 = true := by decide +kernel

-- MCR-00053 | LO 4827/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20151223)
theorem rev_gen_00053 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20151223 = true := by decide +kernel

-- MCR-00054 | LO 4822/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20151216)
theorem rev_gen_00054 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20151216 = true := by decide +kernel

-- MCR-00055 | LO 4819/2015 | Remissão à norma revogada LO 3515/2003
def rem_norma_rev_00055_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00055 : BrLaw.avaliar rem_norma_rev_00055_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00056 | LO 4810/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20151111)
theorem rev_gen_00056 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20151111 = true := by decide +kernel

-- MCR-00057 | LO 4803/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20151016)
theorem rev_gen_00057 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20151016 = true := by decide +kernel

-- MCR-00058 | LO 4803/2015 | Artigo duplicado: Art. 6
theorem dup_00058 : (BrLaw.duplicados [100, 200, 300, 400, 500, 600, 600, 700, 800]).contains 600 = true := by decide +kernel

-- MCR-00059 | LO 4797/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20150930)
theorem rev_gen_00059 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20150930 = true := by decide +kernel

-- MCR-00060 | LO 4778/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20150730)
theorem rev_gen_00060 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20150730 = true := by decide +kernel

-- MCR-00061 | LO 4774/2015 | Remissão à norma revogada LO 4739/2015
def rem_norma_rev_00061_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00061 : BrLaw.avaliar rem_norma_rev_00061_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00062 | LO 4768/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20150625)
theorem rev_gen_00062 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20150625 = true := by decide +kernel

-- MCR-00063 | LO 4763/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20150624)
theorem rev_gen_00063 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20150624 = true := by decide +kernel

-- MCR-00064 | LO 4761/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20150608)
theorem rev_gen_00064 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20150608 = true := by decide +kernel

-- MCR-00065 | LO 4761/2015 | Remissão à norma revogada LO 3158/1998
def rem_norma_rev_00065_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00065 : BrLaw.avaliar rem_norma_rev_00065_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00066 | LO 4757/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20150507)
theorem rev_gen_00066 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20150507 = true := by decide +kernel

-- MCR-00067 | LO 4751/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20150424)
theorem rev_gen_00067 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20150424 = true := by decide +kernel

-- MCR-00068 | LO 4746/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20150325)
theorem rev_gen_00068 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20150325 = true := by decide +kernel

-- MCR-00069 | LO 4744/2015 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00069_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00069 : BrLaw.avaliar rem_norma_rev_00069_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00070 | LO 4737/2015 | Cláusula genérica de revogação vedada após LC 107/2001 (20150312)
theorem rev_gen_00070 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20150312 = true := by decide +kernel

-- MCR-00071 | LO 4731/2015 | Remissão à norma revogada LO 2070/1989
def rem_norma_rev_00071_alvo : BrLaw.Norma :=
  { revogada := true, artigos := .leaf, somenteOriginal := .leaf, anexos := .leaf, verificavel := true, anexosOpacos := false }
theorem rem_norma_rev_00071 : BrLaw.avaliar rem_norma_rev_00071_alvo ⟨1, 0, 0, 0⟩ = .normaRevogada := by decide +kernel

-- MCR-00072 | LO 4727/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20141218)
theorem rev_gen_00072 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20141218 = true := by decide +kernel

-- MCR-00073 | LO 4677/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20140702)
theorem rev_gen_00073 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20140702 = true := by decide +kernel

-- MCR-00074 | LO 4675/2014 | Publicação (20140621) anterior à sanção (20140627)
theorem pub_ant_00074 : BrLaw.Regras.publicacaoAnteriorSancao 20140627 20140621 = true := by decide +kernel

-- MCR-00075 | LO 4674/2014 | Publicação (20140621) anterior à sanção (20140627)
theorem pub_ant_00075 : BrLaw.Regras.publicacaoAnteriorSancao 20140627 20140621 = true := by decide +kernel

-- MCR-00076 | LO 4673/2014 | Publicação (20140621) anterior à sanção (20140627)
theorem pub_ant_00076 : BrLaw.Regras.publicacaoAnteriorSancao 20140627 20140621 = true := by decide +kernel

-- MCR-00077 | LO 4671/2014 | Publicação (20140617) anterior à sanção (20140618)
theorem pub_ant_00077 : BrLaw.Regras.publicacaoAnteriorSancao 20140618 20140617 = true := by decide +kernel

-- MCR-00078 | LO 4667/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20140603)
theorem rev_gen_00078 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20140603 = true := by decide +kernel

-- MCR-00079 | LO 4663/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20140508)
theorem rev_gen_00079 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20140508 = true := by decide +kernel

-- MCR-00080 | LO 4653/2014 | Cláusula genérica de revogação vedada após LC 107/2001 (20140505)
theorem rev_gen_00080 : BrLaw.Regras.clausulaRevogacaoGenericaProibida 20140505 = true := by decide +kernel

end BrLaw.Achados.Mcr001
