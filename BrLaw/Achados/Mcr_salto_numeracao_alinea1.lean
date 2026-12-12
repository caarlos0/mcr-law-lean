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

-- LO 4620/2013 | verificada_no_kernel | Salto na numeração de alíneas em Art. 2, § 1º, inciso VI: a) seguida de c)
private def salto_ali_153cdc792c319308_c0 : String := "a) programas de orientação e apoio sócio familiar;\ny b) programas de apoio sócio-educativo em meio aberto;\n(Segue/Fls.02)\n\nMUNICÍPIO DE MARECHAL CÂNDIDO RONDON\nESTADO DO PARANÁ\n"
private def salto_ali_153cdc792c319308_c1 : String := "(Lei n° 4.620, de 13/12/2013 / Fls.02)\nc) programas de colocação em família extensiva ou substituta:"
def salto_ali_153cdc792c319308_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2013-12-13;4620", sourceId := 1660, snapshot := "txt/1660.txt", sha256 := "e0bfe27d96550829d51b3edf9983ecd5f8f8c839b94d2d3844f773ca7c12deb7", trechoExato := "", inicio := 2027, fim := 2304, linhaInicio := 38, linhaFim := 45, ponteiroJson := "", trechoPartes := [salto_ali_153cdc792c319308_c0, salto_ali_153cdc792c319308_c1] }
private def salto_ali_153cdc792c319308_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 177, lineCount := 6, prevRefArt := false, prevRefSub := false }
private theorem salto_ali_153cdc792c319308_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial salto_ali_153cdc792c319308_c0 = some (salto_ali_153cdc792c319308_s0, [(.cabecalho .alinea 100 false, false), (.texto, false), (.texto, false), (.texto, false), (.texto, false), (.texto, false)]) := by decide +kernel
private def salto_ali_153cdc792c319308_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := [[Char.ofNat 58, Char.ofNat 97, Char.ofNat 116, Char.ofNat 117, Char.ofNat 116, Char.ofNat 105, Char.ofNat 116, Char.ofNat 115, Char.ofNat 98, Char.ofNat 117, Char.ofNat 115, Char.ofNat 32, Char.ofNat 117, Char.ofNat 111, Char.ofNat 32, Char.ofNat 97, Char.ofNat 118, Char.ofNat 105, Char.ofNat 115, Char.ofNat 110, Char.ofNat 101, Char.ofNat 116, Char.ofNat 120, Char.ofNat 101, Char.ofNat 32, Char.ofNat 97, Char.ofNat 105, Char.ofNat 108, Char.ofNat 237, Char.ofNat 109, Char.ofNat 97, Char.ofNat 102, Char.ofNat 32, Char.ofNat 109, Char.ofNat 101, Char.ofNat 32, Char.ofNat 111, Char.ofNat 227, Char.ofNat 231, Char.ofNat 97, Char.ofNat 99, Char.ofNat 111, Char.ofNat 108, Char.ofNat 111, Char.ofNat 99, Char.ofNat 32, Char.ofNat 101, Char.ofNat 100, Char.ofNat 32, Char.ofNat 115, Char.ofNat 97, Char.ofNat 109, Char.ofNat 97, Char.ofNat 114, Char.ofNat 103, Char.ofNat 111, Char.ofNat 114, Char.ofNat 112, Char.ofNat 32, Char.ofNat 41, Char.ofNat 99]], charCount := 277, lineCount := 7, prevRefArt := false, prevRefSub := false }
private theorem salto_ali_153cdc792c319308_p1 : BrLaw.Evidencia.escanearParte salto_ali_153cdc792c319308_s0 salto_ali_153cdc792c319308_c1 = some (salto_ali_153cdc792c319308_s1, [(.texto, false)]) := by decide +kernel
private theorem salto_ali_153cdc792c319308_fim : BrLaw.Evidencia.finalizarScan salto_ali_153cdc792c319308_s1 = some (.cabecalho .alinea 300 false, false) := by decide +kernel
theorem salto_ali_153cdc792c319308 : BrLaw.Evidencia.SaltoExtraidoConfere salto_ali_153cdc792c319308_evidencia .alinea 100 300 := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_ali_153cdc792c319308_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_ali_153cdc792c319308_p1 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty salto_ali_153cdc792c319308_s1)))
  exact BrLaw.Evidencia.saltoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 salto_ali_153cdc792c319308_fim (by decide +kernel)

-- LO 5595/2025 | verificada_no_kernel | Salto na numeração de alíneas em Art. 3, inciso X: f) seguida de h)
def salto_ali_2e04e17d119c88ed_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2025-06-13;5595", sourceId := 11422, snapshot := "txt/11422.txt", sha256 := "3e827ce4ebad4cfdaf38bbf476e403796e5703a83be3f598d2354aa6671dfdeb", trechoExato := "f) fracionamento;\n9) conservação;\nh) armazenagem;", inicio := 2320, fim := 2369, linhaInicio := 63, linhaFim := 65, ponteiroJson := "" }
theorem salto_ali_2e04e17d119c88ed : BrLaw.Evidencia.SaltoExtraidoConfere salto_ali_2e04e17d119c88ed_evidencia .alinea 600 800 := by decide +kernel

-- LO 4621/2013 | verificada_no_kernel | Salto na numeração de alíneas em Art. 9, inciso XIII: h) seguida de j)
private def salto_ali_76242c2e0799ef82_c0 : String := "h) Incentivar a instalação de espaços de exibição audiovisual nos centros\nculturais, educativos e comunitários - Especialmente aqueles localizados em áreas de\n"
private def salto_ali_76242c2e0799ef82_c1 : String := "vulnerabilidade social ou de baixos índices de acesso à cultura.\n1) Mapear espaços ociosos do patrimônio público e imóveis do município -\n"
private def salto_ali_76242c2e0799ef82_c2 : String := "Criando programas para apoiar e estimular o seu uso para a realização de\nmanifestações artísticas e culturais, espaços de ateliês, plataformas criativas e núcleos de\n"
private def salto_ali_76242c2e0799ef82_c3 : String := "produção independente.\nj) Fomentar unidades móveis com infraestrutura adequada - À criação e à"
def salto_ali_76242c2e0799ef82_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2013-12-16;4621", sourceId := 1661, snapshot := "txt/1661.txt", sha256 := "c4d7b4021d2d8f634a0752e3339f01c5deafdf00cfc2e287511c47d62425df60", trechoExato := "", inicio := 29802, fim := 30359, linhaInicio := 473, linhaFim := 480, ponteiroJson := "", trechoPartes := [salto_ali_76242c2e0799ef82_c0, salto_ali_76242c2e0799ef82_c1, salto_ali_76242c2e0799ef82_c2, salto_ali_76242c2e0799ef82_c3] }
private def salto_ali_76242c2e0799ef82_s0 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 159, lineCount := 2, prevRefArt := false, prevRefSub := false }
private theorem salto_ali_76242c2e0799ef82_p0 : BrLaw.Evidencia.escanearParte BrLaw.Evidencia.cursorScanInicial salto_ali_76242c2e0799ef82_c0 = some (salto_ali_76242c2e0799ef82_s0, [(.cabecalho .alinea 800 false, false), (.texto, false)]) := by decide +kernel
private def salto_ali_76242c2e0799ef82_s1 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 297, lineCount := 4, prevRefArt := false, prevRefSub := false }
private theorem salto_ali_76242c2e0799ef82_p1 : BrLaw.Evidencia.escanearParte salto_ali_76242c2e0799ef82_s0 salto_ali_76242c2e0799ef82_c1 = some (salto_ali_76242c2e0799ef82_s1, [(.texto, false), (.texto, false)]) := by decide +kernel
private def salto_ali_76242c2e0799ef82_s2 : BrLaw.Evidencia.CursorScan := { curFragsRev := [], charCount := 463, lineCount := 6, prevRefArt := false, prevRefSub := false }
private theorem salto_ali_76242c2e0799ef82_p2 : BrLaw.Evidencia.escanearParte salto_ali_76242c2e0799ef82_s1 salto_ali_76242c2e0799ef82_c2 = some (salto_ali_76242c2e0799ef82_s2, [(.texto, false), (.texto, false)]) := by decide +kernel
private def salto_ali_76242c2e0799ef82_s3 : BrLaw.Evidencia.CursorScan := { curFragsRev := [[Char.ofNat 224, Char.ofNat 32, Char.ofNat 101, Char.ofNat 32, Char.ofNat 111, Char.ofNat 227, Char.ofNat 231, Char.ofNat 97, Char.ofNat 105, Char.ofNat 114, Char.ofNat 99, Char.ofNat 32, Char.ofNat 192, Char.ofNat 32, Char.ofNat 45, Char.ofNat 32, Char.ofNat 97, Char.ofNat 100, Char.ofNat 97, Char.ofNat 117, Char.ofNat 113, Char.ofNat 101, Char.ofNat 100, Char.ofNat 97, Char.ofNat 32, Char.ofNat 97, Char.ofNat 114, Char.ofNat 117, Char.ofNat 116, Char.ofNat 117, Char.ofNat 114, Char.ofNat 116, Char.ofNat 115, Char.ofNat 101, Char.ofNat 97, Char.ofNat 114, Char.ofNat 102, Char.ofNat 110, Char.ofNat 105, Char.ofNat 32, Char.ofNat 109, Char.ofNat 111, Char.ofNat 99, Char.ofNat 32, Char.ofNat 115, Char.ofNat 105, Char.ofNat 101, Char.ofNat 118, Char.ofNat 243, Char.ofNat 109, Char.ofNat 32, Char.ofNat 115, Char.ofNat 101, Char.ofNat 100, Char.ofNat 97, Char.ofNat 100, Char.ofNat 105, Char.ofNat 110, Char.ofNat 117, Char.ofNat 32, Char.ofNat 114, Char.ofNat 97, Char.ofNat 116, Char.ofNat 110, Char.ofNat 101, Char.ofNat 109, Char.ofNat 111, Char.ofNat 70, Char.ofNat 32, Char.ofNat 41, Char.ofNat 106]], charCount := 557, lineCount := 7, prevRefArt := false, prevRefSub := false }
private theorem salto_ali_76242c2e0799ef82_p3 : BrLaw.Evidencia.escanearParte salto_ali_76242c2e0799ef82_s2 salto_ali_76242c2e0799ef82_c3 = some (salto_ali_76242c2e0799ef82_s3, [(.texto, false)]) := by decide +kernel
private theorem salto_ali_76242c2e0799ef82_fim : BrLaw.Evidencia.finalizarScan salto_ali_76242c2e0799ef82_s3 = some (.cabecalho .alinea 1000 false, false) := by decide +kernel
theorem salto_ali_76242c2e0799ef82 : BrLaw.Evidencia.SaltoExtraidoConfere salto_ali_76242c2e0799ef82_evidencia .alinea 800 1000 := by
  have hScan := (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_ali_76242c2e0799ef82_p0 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_ali_76242c2e0799ef82_p1 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_ali_76242c2e0799ef82_p2 (by decide) (BrLaw.Evidencia.escanearPartes_cons_nonempty salto_ali_76242c2e0799ef82_p3 (by decide) (BrLaw.Evidencia.escanearPartes_nil_nonempty salto_ali_76242c2e0799ef82_s3)))))
  exact BrLaw.Evidencia.saltoExtraidoConfere_of_partes
    (BrLaw.Evidencia.FonteTrecho.partesTexto_of_nonempty rfl rfl hScan.2)
    hScan.1 salto_ali_76242c2e0799ef82_fim (by decide +kernel)

-- LO 5595/2025 | verificada_no_kernel | Salto na numeração de alíneas em Art. 3, inciso X: k) seguida de m)
def salto_ali_8b7cb481078c0755_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2025-06-13;5595", sourceId := 11422, snapshot := "txt/11422.txt", sha256 := "3e827ce4ebad4cfdaf38bbf476e403796e5703a83be3f598d2354aa6671dfdeb", trechoExato := "k) rotulagem;\n|) expedição; e\nm) transporte de todos os produtos comestíveis, e suas matérias-primas, com", inicio := 2405, fim := 2510, linhaInicio := 68, linhaFim := 70, ponteiroJson := "" }
theorem salto_ali_8b7cb481078c0755 : BrLaw.Evidencia.SaltoExtraidoConfere salto_ali_8b7cb481078c0755_evidencia .alinea 1100 1300 := by decide +kernel

-- LC 136/2021 | verificada_no_kernel | Salto na numeração de alíneas em Art. 51, inciso V: c) seguida de e)
def salto_ali_aedb4bd2651aaed5_evidencia : BrLaw.Evidencia.FonteTrecho := { papel := "recorte_estrutural", tipoFonte := .textoExtraido, urn := "urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2021-12-09;136", sourceId := 10482, snapshot := "txt/10482.txt", sha256 := "c0a198fbeb44501e511e71f59d5fa18db3c50fbf8cdd4db9d82a357805fb4aae", trechoExato := "c) Curvas de nível de metro a metro;\na Orientação magnética e verdadeira do norte;\ne) Referência de nível;", inicio := 49448, fim := 49554, linhaInicio := 850, linhaFim := 852, ponteiroJson := "" }
theorem salto_ali_aedb4bd2651aaed5 : BrLaw.Evidencia.SaltoExtraidoConfere salto_ali_aedb4bd2651aaed5_evidencia .alinea 300 500 := by decide +kernel

end BrLaw.Achados.Mcr
