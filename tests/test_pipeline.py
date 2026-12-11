"""Unit tests for the BrLaw Python pipeline."""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.analyze import analyze_corpus, canonical_catalog_record, write_results
from scripts.categorize import categorize_law
from scripts.desig import (
    decode_alinea,
    decode_artigo,
    decode_inciso,
    decode_paragrafo,
    encode_alinea,
    encode_artigo,
    encode_inciso,
    encode_paragrafo,
    is_canonical_roman,
    roman_to_int,
)
from scripts.extract_text import has_ocr_noise, is_placeholder_text, looks_like_bad_ocr
from scripts.gen_lean import generate_lean
from scripts.gen_site import CATEGORY_META, _fnv1a32, generate_catalog_assets, generate_site
from scripts.parse_norma import parse_norma_text
from scripts.sources.sapl import NormaMeta
from scripts.urn import build_urn


class TestUrnAndDesig(unittest.TestCase):
    def test_urn_municipal_estadual_federal(self) -> None:
        self.assertEqual(
            build_urn("M", "LC", "2025-12-16", "167", estado="Paraná", municipio="Marechal Cândido Rondon"),
            "urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2025-12-16;167",
        )
        self.assertEqual(
            build_urn("E", "LO", "2026-11-25", "23535", estado="Paraná"),
            "urn:lex:br;parana:estadual:lei:2026-11-25;23535",
        )
        self.assertEqual(
            build_urn("F", "LC", "1998-02-26", "95"),
            "urn:lex:br:federal:lei.complementar:1998-02-26;95",
        )

    def test_desig_lc95(self) -> None:
        self.assertEqual(encode_artigo(14, "A"), 1401)
        self.assertEqual(decode_artigo(1401), "Art. 14-A")
        self.assertEqual(encode_paragrafo(unico=True), 1)
        self.assertEqual(decode_paragrafo(1), "parágrafo único")
        self.assertEqual(encode_paragrafo(2, "B"), 202)
        self.assertEqual(decode_paragrafo(202), "§ 2º-B")
        self.assertEqual(encode_inciso("XIV"), 1400)
        self.assertEqual(decode_inciso(1400), "XIV")
        self.assertEqual(encode_inciso("II", "A"), 201)
        self.assertEqual(decode_inciso(201), "II-A")
        self.assertTrue(is_canonical_roman("XIV"))
        self.assertFalse(is_canonical_roman("IIII"))
        self.assertFalse(is_canonical_roman("IIV"))
        self.assertIsNone(roman_to_int("IIII"))
        self.assertIsNone(encode_inciso("IIV"))
        self.assertEqual(encode_alinea("a"), 100)
        self.assertEqual(encode_alinea("z"), 2600)
        self.assertEqual(decode_alinea(100), "a)")
        self.assertEqual(decode_alinea(2600), "z)")
        self.assertIsNone(encode_alinea("ab"))

    def test_bad_ocr_quality_gate(self) -> None:
        self.assertTrue(looks_like_bad_ocr("Art. 1º Em fun¢do do cargo de diretor municipal.\nArt. 2º Revoga."))
        self.assertTrue(looks_like_bad_ocr("Art. 1º Texto inicial.\nArt. r Texto com OCR ruim.\nArt. 3º Vigência."))
        self.assertTrue(
            looks_like_bad_ocr(
                "Art. 1º Um.\nArt. 2º Dois.\nArt. 3º Três.\nArt. 4º Quatro.\nArt. 6º Seis."
            )
        )
        self.assertTrue(
            looks_like_bad_ocr(
                "LEI 5727/2026\n"
                + "= a 2 8|5 E) &\n" * 6
                + "zis 2! bB E e|lg a Ss\n" * 6
            )
        )
        self.assertFalse(
            looks_like_bad_ocr(
                "Art. 1º Um.\nArt. 2º Dois.\nArt. 3º Três.\nArt. 4º Quatro.\nArt. 5º Cinco."
            )
        )

    def test_placeholder_detection(self) -> None:
        self.assertTrue(is_placeholder_text("Lei proveniente do(a) PROJETO DE LEI 44/2009"))
        self.assertTrue(is_placeholder_text("<html><body>ALTERA LEI COMPLEMENTAR N 26/2002<br /></body></html>"))
        self.assertFalse(is_placeholder_text("Art. 1º Fica autorizada a abertura de crédito suplementar."))


class TestParseAnalyzeAndGenLean(unittest.TestCase):
    def test_end_to_end_fault_detection_and_lean_gen(self) -> None:
        lc_old = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2010-05-10;10",
            source_id=10,
            tipo_id=2,
            tipo_sigla="LC",
            tipo_descricao="Lei Complementar",
            numero="10",
            ano=2010,
            data="2010-05-10",
            data_publicacao="2010-05-11",
            ementa="Norma antiga",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/10",
            url_pdf=None,
        )
        lc_repealer = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2020-03-01;20",
            source_id=20,
            tipo_id=2,
            tipo_sigla="LC",
            tipo_descricao="Lei Complementar",
            numero="20",
            ano=2020,
            data="2020-03-01",
            data_publicacao="2020-03-02",
            ementa="Revoga norma antiga",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/20",
            url_pdf=None,
        )
        lc_active = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2024-06-15;30",
            source_id=30,
            tipo_id=2,
            tipo_sigla="LC",
            tipo_descricao="Lei Complementar",
            numero="30",
            ano=2024,
            data="2024-06-15",
            data_publicacao="2024-06-20",
            ementa="Norma vigente com erros",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/30",
            url_pdf=None,
        )

        text_old = """
Art. 1º Disposição inicial.
Parágrafo único. Detalhe.
Art. 2º (Revogado)
"""
        text_repealer = """
Art. 1º Fica revogada, na íntegra, a Lei Complementar nº 10/2010.
Art. 2º Disposição complementar.
Art. 3º Esta lei entra em vigor na data de sua publicação.
"""
        text_active = """
Art. 1º Aplica-se o disposto no art. 1º da Lei Complementar nº 10/2010.
Art. 2º O relatório será entregue até 31 de abril de 2024 e deverá apresentar até 10 de maio de 2024.
Art. 2º O conselho que que fiscalizará acompanhará o art. 99 da Lei Complementar nº 20/2020.
Parágrafo único. Em fun¢do do cargo vigente até 15 de dezembro de 1998.
"""

        # Target with an interior OCR gap (Art. 1, Art. 3 -> Art. 2 garbled to "Art. r")
        lc_ocr_gap = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2019-08-16;40",
            source_id=40,
            tipo_id=2,
            tipo_sigla="LC",
            tipo_descricao="Lei Complementar",
            numero="40",
            ano=2019,
            data="2019-08-16",
            data_publicacao="2019-08-20",
            ementa="Norma com OCR ruim",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/40",
            url_pdf=None,
        )
        text_ocr_gap = """
Art. 1º Disposição inicial.
Art. r Disposição com OCR corrompido.
Art. 3º Esta lei entra em vigor na data de sua publicação.
"""
        text_active += "\nArt. 3º Altera o art. 2º da Lei Complementar nº 40/2019.\n"

        parsed = {
            lc_old.urn: parse_norma_text(text_old),
            lc_repealer.urn: parse_norma_text(text_repealer),
            lc_active.urn: parse_norma_text(text_active),
            lc_ocr_gap.urn: parse_norma_text(text_ocr_gap),
        }

        achados, summary = analyze_corpus([lc_old, lc_repealer, lc_active, lc_ocr_gap], parsed)
        cats = {a.categoria for a in achados}

        self.assertIn("remissao_norma_revogada", cats)
        self.assertIn("remissao_artigo_inexistente", cats)
        missing_targets = [a.norma_alvo for a in achados if a.categoria == "remissao_artigo_inexistente"]
        self.assertEqual(missing_targets, ["LC 20/2020"])
        self.assertIn("numeracao_duplicada", cats)
        self.assertIn("data_impossivel", cats)
        self.assertIn("prazo_vencido_na_publicacao", cats)
        self.assertIn("palavra_repetida", cats)
        self.assertEqual(summary["total_achados"], len(achados))

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "resultados"
            write_results(achados, summary, out_dir)
            n = generate_lean(out_dir / "achados.json", root, module_name="Mcr")
            self.assertEqual(n, len(achados))
            lean_code = (root / "BrLaw" / "Achados" / "Mcr.lean").read_text(encoding="utf-8")
            self.assertIn("decide +kernel", lean_code)
            self.assertIn("BrLaw.Evidencia.DataExtraidaConfere", lean_code)
            self.assertIn("BrLaw.Evidencia.RegraSobreDadosExtraidos", lean_code)
            self.assertIn(".normaRevogada", lean_code)
            self.assertIn(".artigoInexistente", lean_code)

            site_rows = generate_site(out_dir, root / "docs" / "index.html")
            self.assertEqual(site_rows, len(achados))
            html = (root / "docs" / "index.html").read_text(encoding="utf-8")
            self.assertIn("law-data", html)
            self.assertIn("BrLaw/Achados/Mcr.lean#L", html)
            self.assertIn("remissao_norma_revogada", html)
            self.assertIn("verificada_no_kernel", html)
            self.assertIn("evidence-quote", html)

            node = shutil.which("node")
            if node:
                m = re.search(r"<script>\n(.*?)\n  </script>", html, re.S)
                self.assertIsNotNone(m)
                js_file = root / "dashboard.js"
                js_file.write_text(m.group(1), encoding="utf-8")
                res = subprocess.run([node, "--check", str(js_file)], capture_output=True, text=True)
                self.assertEqual(res.returncode, 0, res.stderr)

    def test_lean_files_have_no_sorry(self) -> None:
        repo_root = Path(__file__).resolve().parent.parent
        for lean_file in sorted((repo_root / "BrLaw").rglob("*.lean")):
            content = lean_file.read_text(encoding="utf-8")
            self.assertIsNone(
                re.search(r"\bsorry\b", content),
                f"Found `sorry` in {lean_file.relative_to(repo_root)}",
            )

    def test_new_rules_hierarchy_structure_graph_budget_timeline(self) -> None:
        lc_base = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2010-05-10;10",
            source_id=10,
            tipo_id=2,
            tipo_sigla="LC",
            tipo_descricao="Lei Complementar",
            numero="10",
            ano=2010,
            data="2010-05-10",
            data_publicacao="2010-05-11",
            ementa="Base LC",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/10",
            url_pdf=None,
        )
        lc_rep1 = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2015-03-01;20",
            source_id=20,
            tipo_id=2,
            tipo_sigla="LC",
            tipo_descricao="Lei Complementar",
            numero="20",
            ano=2015,
            data="2015-03-01",
            data_publicacao="2015-03-02",
            ementa="First repealer",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/20",
            url_pdf=None,
        )
        lo_bad = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2018-06-15;5000",
            source_id=5000,
            tipo_id=1,
            tipo_sigla="LO",
            tipo_descricao="Lei Ordinária",
            numero="5000",
            ano=2018,
            data="2018-06-15",
            data_publicacao="2018-06-10",
            ementa="LO with multiple defects",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/5000",
            url_pdf=None,
        )
        lo_future = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2022-01-20;5400",
            source_id=5400,
            tipo_id=1,
            tipo_sigla="LO",
            tipo_descricao="Lei Ordinária",
            numero="5400",
            ano=2022,
            data="2022-01-20",
            data_publicacao="2022-01-21",
            ementa="Future law",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/5400",
            url_pdf=None,
        )

        text_base = "Art. 1º Base.\n"
        text_rep1 = "Art. 1º Fica revogada a Lei Complementar nº 10/2010.\n"
        text_bad = """
Art. 1º Fica aberto crédito adicional suplementar no valor de R$ 100.000,00:
3.3.90.30.0000 - Material de Consumo R$ 40.000,00
3.3.90.39.0000 - Serviços R$ 50.000,00
TOTAL R$ 100.000,00
Parágrafo único. Detalhe único.
§ 1º Primeiro parágrafo conflitante.
Art. 2º Aplica-se a Lei nº 5400/2022.
Art. 3º Fica revogada a Lei Complementar nº 10/2010.
Art. 4º Revogam-se as disposições em contrário.
"""
        text_future = "Art. 1º Norma futura.\n"

        parsed = {
            lc_base.urn: parse_norma_text(text_base),
            lc_rep1.urn: parse_norma_text(text_rep1),
            lo_bad.urn: parse_norma_text(text_bad),
            lo_future.urn: parse_norma_text(text_future),
        }

        achados, summary = analyze_corpus([lc_base, lc_rep1, lo_bad, lo_future], parsed)
        cats = {a.categoria for a in achados}
        for expected in (
            "hierarquia_normativa",
            "paragrafo_unico_com_numerado",
            "revogacao_duplicada",
            "remissao_futura",
            "credito_adicional_soma_incorreta",
            "publicacao_anterior_sancao",
            "clausula_revogacao_generica",
        ):
            self.assertIn(expected, cats, f"Missing category {expected}")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "resultados"
            write_results(achados, summary, out_dir)
            n = generate_lean(out_dir / "achados.json", root, module_name="Mcr")
            self.assertEqual(n, len(achados))
            lean_code = (root / "BrLaw" / "Achados" / "Mcr.lean").read_text(encoding="utf-8")
            self.assertIn("BrLaw.Regras.podeAlterar", lean_code)
            self.assertIn("BrLaw.Regras.conflitoParagrafoUnico", lean_code)
            self.assertIn("BrLaw.Regras.revogacaoDuplicada", lean_code)
            self.assertIn("BrLaw.Regras.remissaoFutura", lean_code)
            self.assertIn("BrLaw.Regras.somaConfere", lean_code)
            self.assertIn("BrLaw.Regras.publicacaoAnteriorSancao", lean_code)
            self.assertIn("BrLaw.Regras.clausulaRevogacaoGenericaProibida", lean_code)

    def test_audit_false_positive_guards(self) -> None:
        # Attached Estatuto after Gabinete do Prefeito, hyphenated wrap, OCR table, "Art. 18 - O",
        # budget table header "Art. 2º, Par. 1º", mid-sentence "Parágrafo único dos Artigos", OCR splits.
        text = """
Art. 1º Fica declarada de utilidade pública.
§ 1º O cultivo nas áreas previstas no
Parágrafo único dos Artigos 2º e 3º desta Lei.
Art. 2º Esta Lei entra em vigor na data de sua publicação.
Art. 2º, Par. 1º, Alínea I da Lei 4.320/64
Esta-
do do Paraná. Esta do do Paraná. Rê de de Iluminação. 13 de de embro de 2019. 23 de de - sembro.
| Receita | Do do | = no no o
' Gabinete do Prefeito, em 10 de maio de 2020.
Art. 18 - O Conselho reunir-se-á anualmente.
§ 1º Primeiro.
Parágrafo único. Único.
31 cectereraere cera cera ererenen NCZ$ 7.689,00
"""
        parsed = parse_norma_text(text)
        self.assertEqual(parsed.artigos_ordem, [100, 200])
        self.assertEqual(parsed.repeticoes, [])
        self.assertEqual(parsed.artigos[0].paragrafos, [100])
        self.assertEqual(parsed.artigos[-1].paragrafos, [])

        # Unquoted/multi-line amendment block ("seguinte redação:") must not trigger duplicate article or paragraph conflict
        amend = """
Art. 1º O art. 1º da Lei nº 3.887/2008 passa a vigorar com a seguinte redação:
Art. 1º Novo texto.
Parágrafo único. Único do alvo.
§ 1º Primeiro do alvo.
Art. 2º Esta Lei entra em vigor na data de sua publicação.
"""
        p_amend = parse_norma_text(amend)
        self.assertEqual(p_amend.artigos_ordem, [100, 200])
        # Dotted-leader / separator-line OCR gibberish must be ignored
        leader = "Art. 1º cererrcercorcorercrreraro roca roca ra DZ 523,00.\nSOMA erre erre R$ 225.000,00\n"
        self.assertEqual(parse_norma_text(leader).repeticoes, [])

    def test_catalog_and_search_shards(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data_dir = root / "data"
            txt_dir = data_dir / "txt"
            txt_dir.mkdir(parents=True)
            docs_dir = root / "docs"

            catalog = [
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-02-10;100",
                    "source_id": 101,
                    "tipo_sigla": "LO",
                    "numero": "100",
                    "ano": 2020,
                    "data": "2020-02-10",
                    "ementa": "Institui programa de arborização urbana.",
                    "url_norma": "https://example.org/101",
                    "url_pdf": "https://example.org/101.pdf",
                },
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2024-08-15;50",
                    "source_id": 102,
                    "tipo_sigla": "LC",
                    "numero": "50",
                    "ano": 2024,
                    "data": "2024-08-15",
                    "ementa": "Altera o código tributário.",
                    "url_norma": "https://example.org/102",
                    "url_pdf": None,
                },
            ]
            (data_dir / "catalog.json").write_text(json.dumps(catalog), encoding="utf-8")
            (txt_dir / "101.txt").write_text(
                "Art. 1º Fica instituído o programa de reciclagem municipal.",
                encoding="utf-8",
            )
            (txt_dir / "102.txt").write_text(
                "Lei proveniente do(a) PROJETO DE LEI 44/2009",
                encoding="utf-8",
            )

            count = generate_catalog_assets(
                data_dir,
                achados=[
                    {
                        "urn_origem": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-02-10;100",
                        "norma_origem": "LO 100/2020",
                        "url_origem": "https://example.org/101",
                    }
                ],
                resumo={"revogadas": {"101": "LO 200/2023"}},
                docs_dir=docs_dir,
            )
            self.assertEqual(count, 2)

            laws = json.loads((docs_dir / "laws.json").read_text(encoding="utf-8"))
            self.assertEqual([l["id"] for l in laws], [102, 101])
            self.assertEqual(laws[0]["x"], 0)  # placeholder skipped
            self.assertEqual(laws[1]["x"], 1)
            self.assertEqual(laws[1]["r"], "LO 200/2023")
            self.assertEqual(laws[1]["f"], 1)

            txt_2020 = json.loads((docs_dir / "txt" / "2020.json").read_text(encoding="utf-8"))
            self.assertIn("reciclagem", txt_2020["101"])
            self.assertFalse((docs_dir / "txt" / "2024.json").exists())

            shard_idx = _fnv1a32("reciclagem") & 63
            shard = json.loads(
                (docs_dir / "search" / f"{shard_idx:02x}.json").read_text(encoding="utf-8")
            )
            self.assertEqual(shard.get("reciclagem"), [101])
            self.assertEqual(laws[0]["c"], "tributos")
            self.assertEqual(laws[1]["c"], "ambiente_rural")
            self.assertEqual(
                categorize_law("Altera dispositivos da Lei 100/2020.", "Art. 1º Fica aberto crédito adicional suplementar no orçamento."),
                "orcamento",
            )

    def _mk_meta(self, sid: int, data: str = "2024-06-15", ano: int = 2024) -> NormaMeta:
        return NormaMeta(
            urn=f"urn:lex:br;parana;marechal.candido.rondon:municipal:lei:{data};{sid}",
            source_id=sid,
            tipo_id=1,
            tipo_sigla="LO",
            tipo_descricao="Lei Ordinária",
            numero=str(sid),
            ano=ano,
            data=data,
            data_publicacao=data,
            ementa=f"Norma sintética {sid}",
            url_norma=f"https://example.org/norma/{sid}",
            url_pdf=None,
        )

    def test_lc95_article_formatting(self) -> None:
        cases = [
            (
                "valid_transition_and_suffixes",
                "Art. 1º Um.\nArt. 8° Oito.\nArt. 9º Nove.\nArt. 9º-A Nove A.\nArt. 10. Dez.\nArt. 10-A. Dez A.\n",
                "2024-06-15",
                [],
            ),
            (
                "invalid_art9_and_art10_and_prefix",
                "Artigo 1º Um.\nArt. 9. Nove sem ordinal.\nArt. 9-A. Nove A sem ordinal.\nArt. 10º Dez com ordinal.\nArt. 10º-A Dez A com ordinal.\n",
                "2024-06-15",
                [
                    (1, False, True),
                    (9, True, False),
                    (9, True, False),
                    (10, True, True),
                    (10, True, True),
                ],
            ),
            (
                "suspect_ocr_o_skipped",
                "Art. 1o Um OCR.\nArt. 9o Nove OCR.\nArt. 10o Dez OCR.\nArt. 11 O. Cento e dez OCR.\n",
                "2024-06-15",
                [],
            ),
            (
                "pre_lc95_skipped",
                "Artigo 1º Um.\nArt. 9. Nove.\nArt. 10º Dez.\n",
                "1995-05-10",
                [],
            ),
        ]
        for name, text, data, expected in cases:
            with self.subTest(name=name):
                meta = self._mk_meta(700, data=data, ano=int(data[:4]))
                achados, _ = analyze_corpus([meta], {meta.urn: parse_norma_text(text)})
                fmts = [
                    (a.payload["numero"], a.payload["usa_prefixo_art"], a.payload["usa_ordinal"])
                    for a in achados
                    if a.categoria == "formatacao_artigo_lc95"
                ]
                self.assertEqual(fmts, expected)

    def test_lc95_article_gaps_vetoed_suffixes_and_duplicates(self) -> None:
        cases = [
            (
                "gap_detected",
                "Art. 1º Um.\nArt. 2º Dois.\nArt. 4º Quatro.\n",
                [(200, 400)],
            ),
            (
                "vetoed_slot_no_gap",
                "Art. 1º Um.\nArt. 2º (Vetado).\nArt. 3º Três.\n",
                [],
            ),
            (
                "suffix_insertion_no_gap",
                "Art. 1º Um.\nArt. 2º Dois.\nArt. 2º-A Dois A.\nArt. 3º Três.\n",
                [],
            ),
            (
                "ocr_placeholder_and_ellipsis_suppress_gap",
                "Art. 1º Um.\n...\nArt. 4º Quatro.\n",
                [],
            ),
            (
                "ocr_noise_suppressed_while_clean_gap_kept",
                "Art. 1º Um.\nArt. r Dois corrompido.\nArt. 3º Três.\n",
                [],
            ),
            (
                "consolidated_history_suppresses_gap",
                "Art. 1º Um. (Redação dada pela Lei nº 100/2020)\nArt. 3º Três.\n",
                [],
            ),
        ]
        for name, text, expected_gaps in cases:
            with self.subTest(name=name):
                meta = self._mk_meta(710)
                achados, _ = analyze_corpus([meta], {meta.urn: parse_norma_text(text)})
                gaps = [
                    (a.payload["anterior"], a.payload["posterior"])
                    for a in achados
                    if a.categoria == "salto_numeracao_artigo"
                ]
                self.assertEqual(gaps, expected_gaps)

        # Split OCR noise from absence: clean gap must NOT be treated as OCR noise
        clean_gap = "Art. 1º Um.\nArt. 2º Dois.\nArt. 3º Três.\nArt. 5º Cinco.\n"
        self.assertFalse(has_ocr_noise(clean_gap))
        self.assertTrue(looks_like_bad_ocr(clean_gap))

    def test_lc95_lone_numbered_paragraph(self) -> None:
        cases = [
            (
                "lone_par1_flagged",
                "Art. 1º Caput.\n§ 1º Único parágrafo numerado.\nArt. 2º Vigência.\n",
                [100],
            ),
            (
                "paragrafo_unico_ok",
                "Art. 1º Caput.\nParágrafo único. Correto.\nArt. 2º Vigência.\n",
                [],
            ),
            (
                "surviving_par2_with_par1_revoked_ok",
                "Art. 1º Caput.\n§ 1º (Revogado).\n§ 2º Sobrevivente.\nArt. 2º Vigência.\n",
                [],
            ),
            (
                "two_active_paragraphs_ok",
                "Art. 1º Caput.\n§ 1º Primeiro.\n§ 2º Segundo.\n",
                [],
            ),
        ]
        for name, text, expected_arts in cases:
            with self.subTest(name=name):
                meta = self._mk_meta(720)
                achados, _ = analyze_corpus([meta], {meta.urn: parse_norma_text(text)})
                lone = [a.artigo for a in achados if a.categoria == "paragrafo_unico_numerado"]
                self.assertEqual(lone, expected_arts)

    def test_lc95_child_scopes_paragraphs_incisos_alineas_and_orphans(self) -> None:
        # Distinct parents reuse labels without colliding; orphan alíneas do not attach to prior inciso;
        # duplicate article occurrences stay separate; noncanonical Roman incisos rejected.
        text = """
Art. 1º Primeiro artigo:
I - inciso um;
a) alínea a;
b) alínea b;
b) alínea b duplicada;
d) alínea d com salto;
II - inciso dois;
II - inciso dois duplicado;
IV - inciso quatro com salto.
§ 1º Primeiro parágrafo:
a) alínea órfã antes de inciso não deve anexar ao inciso IV do caput;
I - inciso um do parágrafo;
II-A - inciso dois A (sufixo não gera salto);
III - inciso três do parágrafo.
§ 1º Primeiro parágrafo duplicado.
§ 3º Terceiro parágrafo com salto.
Art. 2º Primeiro Art. 2º:
I - inciso um;
II - inciso dois.
Art. 2º Segundo Art. 2º (não mesclar filhos com o primeiro):
I - inciso um do segundo Art. 2º;
II - inciso dois do segundo Art. 2º.
Art. 3º Inciso romano não canônico:
I - primeiro;
IIII - inválido;
III - terceiro.
"""
        meta = self._mk_meta(730)
        parsed = parse_norma_text(text)

        # Verify orphan alínea did NOT attach to Art. 1º caput inciso IV
        art1_occ = parsed.artigo_ocorrencias[0]
        self.assertEqual(art1_occ.incisos[-1].desig, 400)
        self.assertEqual(art1_occ.incisos[-1].alineas, [])

        # Verify Art. 3º rejected IIII and flagged unparsed inciso
        art3_occ = parsed.artigo_ocorrencias[-1]
        self.assertEqual([i.desig for i in art3_occ.incisos], [100, 300])
        self.assertTrue(art3_occ.has_unparsed_inciso)

        achados, summary = analyze_corpus([meta], {meta.urn: parsed})
        by_cat: dict[str, list] = {}
        for a in achados:
            by_cat.setdefault(a.categoria, []).append(a)

        self.assertIn("numeracao_duplicada", by_cat)
        self.assertEqual(len(by_cat.get("paragrafo_duplicado", [])), 1)
        self.assertEqual(len(by_cat.get("salto_numeracao_paragrafo", [])), 1)
        # Only Art. 1º caput has duplicate/gap incisos; Art. 1º § 1º (I, II-A, III), Art. 2º occurrences,
        # and Art. 3º (unparsed IIII) must not produce false findings.
        self.assertEqual(len(by_cat.get("inciso_duplicado", [])), 1)
        self.assertEqual(len(by_cat.get("salto_numeracao_inciso", [])), 1)
        self.assertEqual(len(by_cat.get("alinea_duplicada", [])), 1)
        self.assertEqual(len(by_cat.get("salto_numeracao_alinea", [])), 1)

        # End-to-end JSON -> Lean -> dashboard verification for all new categories,
        # including a wrapped article heading ("Artigo\n7º") that must stay on one Lean comment line.
        full_text = (
            text
            + "\nArt. 4. Artigo 4 sem ordinal.\n"
            + "§ 1º Único parágrafo numerado.\n"
            + "Art. 6º Salto de artigo.\n"
            + "Artigo\n7º Cabeçalho quebrado em duas linhas.\n"
        )
        meta_full = self._mk_meta(731)
        achados_full, summary_full = analyze_corpus([meta_full], {meta_full.urn: parse_norma_text(full_text)})
        expected_new_cats = {
            "formatacao_artigo_lc95",
            "salto_numeracao_artigo",
            "paragrafo_unico_numerado",
            "paragrafo_duplicado",
            "salto_numeracao_paragrafo",
            "inciso_duplicado",
            "salto_numeracao_inciso",
            "alinea_duplicada",
            "salto_numeracao_alinea",
        }
        found_cats = {a.categoria for a in achados_full}
        self.assertTrue(expected_new_cats.issubset(found_cats), f"Missing: {expected_new_cats - found_cats}")
        for cat in expected_new_cats:
            self.assertIn(cat, CATEGORY_META)
        for a in achados_full:
            self.assertNotIn("\n", a.detalhe)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "resultados"
            write_results(achados_full, summary_full, out_dir)
            n = generate_lean(out_dir / "achados.json", root, module_name="Mcr")
            self.assertEqual(n, len(achados_full))
            lean_code = (root / "BrLaw" / "Achados" / "Mcr.lean").read_text(encoding="utf-8")
            self.assertIn("BrLaw.Regras.formatacaoArtigoLC95Valida", lean_code)
            self.assertIn("BrLaw.Regras.paragrafoNumeradoIsolado", lean_code)
            self.assertIn("BrLaw.duplicados", lean_code)
            self.assertIn("BrLaw.saltos", lean_code)
            self.assertIn("Artigo 7º", lean_code)
            self.assertEqual(lean_code.count(":= by decide +kernel"), len(achados_full))
            for line in lean_code.splitlines():
                stripped = line.strip()
                if not stripped:
                    continue
                self.assertFalse(
                    stripped.startswith("7º"),
                    f"Wrapped heading escaped Lean comment: {line!r}",
                )

            site_rows = generate_site(out_dir, root / "docs" / "index.html")
            self.assertEqual(site_rows, len(achados_full))
            html = (root / "docs" / "index.html").read_text(encoding="utf-8")
            for cat in expected_new_cats:
                self.assertIn(cat, html)

    def test_lc95_spaced_paragraph_suffix(self) -> None:
        text = (
            "Art. 1º Disposição principal.\n"
            "§ 1º Primeiro.\n"
            "§ 1º - A Acrescido.\n"
            "§ 2º Segundo.\n"
        )
        parsed = parse_norma_text(text)
        self.assertEqual(parsed.artigos[0].paragrafos, [100, 101, 200])
        self.assertEqual([p.desig for p in parsed.artigo_ocorrencias[0].paragrafos], [100, 101, 200])

        meta = self._mk_meta(732)
        achados, _ = analyze_corpus([meta], {meta.urn: parsed})
        cats = [a.categoria for a in achados]
        self.assertNotIn("paragrafo_duplicado", cats)
        self.assertNotIn("salto_numeracao_paragrafo", cats)

    def test_generate_site_origin_law_id_and_deeplinks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data_dir = root / "data" / "mcr"
            (data_dir / "txt").mkdir(parents=True)
            res_dir = root / "resultados"
            res_dir.mkdir(parents=True)
            docs_dir = root / "docs"

            dup_urn = "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2021-03-05;200"
            same_url_dup_urn = "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2022-04-06;300"

            catalog = [
                # Duplicate labels ("LO 100/2020") with different URNs
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-01-10;100",
                    "source_id": 1001,
                    "tipo_sigla": "LO",
                    "numero": "100",
                    "ano": 2020,
                    "data": "2020-01-10",
                    "ementa": "Primeira LO 100/2020.",
                    "url_norma": "https://example.org/norma/1001",
                    "url_pdf": None,
                },
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-06-20;100",
                    "source_id": 1002,
                    "tipo_sigla": "LO",
                    "numero": "100",
                    "ano": 2020,
                    "data": "2020-06-20",
                    "ementa": "Segunda LO 100/2020.",
                    "url_norma": "https://example.org/norma/1002",
                    "url_pdf": None,
                },
                # Duplicate URNs with distinct SAPL URLs
                {
                    "urn": dup_urn,
                    "source_id": 2001,
                    "tipo_sigla": "LO",
                    "numero": "200",
                    "ano": 2021,
                    "data": "2021-03-05",
                    "ementa": "LO 200/2021 candidato A.",
                    "url_norma": "https://example.org/norma/2001",
                    "url_pdf": None,
                },
                {
                    "urn": dup_urn,
                    "source_id": 2002,
                    "tipo_sigla": "LO",
                    "numero": "200",
                    "ano": 2021,
                    "data": "2021-03-05",
                    "ementa": "LO 200/2021 candidato B.",
                    "url_norma": "https://example.org/norma/2002",
                    "url_pdf": None,
                },
                # Duplicate URNs with identical SAPL URL (unresolvably ambiguous)
                {
                    "urn": same_url_dup_urn,
                    "source_id": 3001,
                    "tipo_sigla": "LO",
                    "numero": "300",
                    "ano": 2022,
                    "data": "2022-04-06",
                    "ementa": "LO 300/2022 A.",
                    "url_norma": "https://example.org/norma/3000",
                    "url_pdf": None,
                },
                {
                    "urn": same_url_dup_urn,
                    "source_id": 3002,
                    "tipo_sigla": "LO",
                    "numero": "300",
                    "ano": 2022,
                    "data": "2022-04-06",
                    "ementa": "LO 300/2022 B.",
                    "url_norma": "https://example.org/norma/3000",
                    "url_pdf": None,
                },
            ]
            (data_dir / "catalog.json").write_text(json.dumps(catalog), encoding="utf-8")

            achados = [
                # Two findings for source_id 1001
                {
                    "id": "MCR-00001",
                    "categoria": "palavra_repetida",
                    "grau": "certo",
                    "urn_origem": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-01-10;100",
                    "norma_origem": "LO 100/2020",
                    "url_origem": "https://example.org/norma/1001",
                    "norma_alvo": "LO 100/2020",
                    "url_alvo": "https://example.org/norma/1001",
                    "detalhe": "Primeiro achado em 1001",
                    "trecho": "trecho 1",
                    "teorema": "thm_1",
                },
                {
                    "id": "MCR-00002",
                    "categoria": "numeracao_duplicada",
                    "grau": "certo",
                    "urn_origem": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-01-10;100",
                    "norma_origem": "LO 100/2020",
                    "url_origem": "https://example.org/norma/1001",
                    "norma_alvo": "LO 100/2020",
                    "url_alvo": "https://example.org/norma/1001",
                    "detalhe": "Segundo achado em 1001",
                    "trecho": "trecho 2",
                    "teorema": "thm_2",
                },
                # Duplicate URN disambiguated by exact url_origem/url_norma -> 2002
                {
                    "id": "MCR-00003",
                    "categoria": "palavra_repetida",
                    "grau": "certo",
                    "urn_origem": dup_urn,
                    "norma_origem": "LO 200/2021",
                    "url_origem": "https://example.org/norma/2002",
                    "norma_alvo": "LO 200/2021",
                    "url_alvo": "https://example.org/norma/2002",
                    "detalhe": "Desambiguado por URL",
                    "trecho": "trecho 3",
                    "teorema": "thm_3",
                },
                # Duplicate URN with empty url_origem -> ambiguous (None)
                {
                    "id": "MCR-00004",
                    "categoria": "palavra_repetida",
                    "grau": "certo",
                    "urn_origem": dup_urn,
                    "norma_origem": "LO 200/2021",
                    "url_origem": "",
                    "norma_alvo": "LO 200/2021",
                    "url_alvo": "",
                    "detalhe": "Ambíguo sem URL",
                    "trecho": "trecho 4",
                    "teorema": "thm_4",
                },
                # Duplicate URN where URL still matches 2 candidates -> ambiguous (None)
                {
                    "id": "MCR-00005",
                    "categoria": "palavra_repetida",
                    "grau": "certo",
                    "urn_origem": same_url_dup_urn,
                    "norma_origem": "LO 300/2022",
                    "url_origem": "https://example.org/norma/3000",
                    "norma_alvo": "LO 300/2022",
                    "url_alvo": "https://example.org/norma/3000",
                    "detalhe": "Ambíguo mesmo com URL",
                    "trecho": "trecho 5",
                    "teorema": "thm_5",
                },
                # Unmatched URN even though label and URL match 1002 -> must stay None
                {
                    "id": "MCR-00006",
                    "categoria": "palavra_repetida",
                    "grau": "certo",
                    "urn_origem": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2099-01-01;999",
                    "norma_origem": "LO 100/2020",
                    "url_origem": "https://example.org/norma/1002",
                    "norma_alvo": "LO 100/2020",
                    "url_alvo": "https://example.org/norma/1002",
                    "detalhe": "URN ausente no catálogo",
                    "trecho": "trecho 6",
                    "teorema": "thm_6",
                },
            ]
            resumo = {
                "normas_no_catalogo": len(catalog),
                "normas_com_texto": 0,
                "normas_revogadas_detectadas": 0,
                "total_achados": len(achados),
                "revogadas": {},
            }
            (res_dir / "achados.json").write_text(json.dumps(achados), encoding="utf-8")
            (res_dir / "resumo.json").write_text(json.dumps(resumo), encoding="utf-8")

            out_html = docs_dir / "index.html"
            count = generate_site(res_dir, out_html, data_dir=data_dir)
            self.assertEqual(count, len(achados))

            html = out_html.read_text(encoding="utf-8")
            data_match = re.search(
                r'<script id="law-data" type="application/json">(.*?)</script>',
                html,
                re.S,
            )
            self.assertIsNotNone(data_match)
            payload = json.loads(data_match.group(1))
            rows_by_id = {r["id"]: r for r in payload["rows"]}
            self.assertEqual(rows_by_id["MCR-00001"]["origin_law_id"], 1001)
            self.assertEqual(rows_by_id["MCR-00002"]["origin_law_id"], 1001)
            self.assertEqual(rows_by_id["MCR-00003"]["origin_law_id"], 2002)
            self.assertIsNone(rows_by_id["MCR-00004"]["origin_law_id"])
            self.assertIsNone(rows_by_id["MCR-00005"]["origin_law_id"])
            self.assertIsNone(rows_by_id["MCR-00006"]["origin_law_id"])

            laws = json.loads((docs_dir / "laws.json").read_text(encoding="utf-8"))
            f_by_id = {l["id"]: l["f"] for l in laws}
            self.assertEqual(
                f_by_id,
                {1001: 2, 1002: 0, 2001: 0, 2002: 1, 3001: 0, 3002: 0},
            )

            self.assertIn('id="modal-achados"', html)
            self.assertIn('id="audit-findings-panel"', html)
            self.assertIn("auditLawHref", html)
            self.assertIn("parseAuditLawId", html)
            self.assertIn("applyHashRoute", html)

            node = shutil.which("node")
            if node:
                m = re.search(r"<script>\n(.*?)\n  </script>", html, re.S)
                self.assertIsNotNone(m)
                js_file = root / "dashboard.js"
                js_file.write_text(m.group(1), encoding="utf-8")
                res = subprocess.run([node, "--check", str(js_file)], capture_output=True, text=True)
                self.assertEqual(res.returncode, 0, res.stderr)

    def test_evidence_spans_hashes_and_catalog_pointers(self) -> None:
        lc_base = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2010-05-10;10",
            source_id=10,
            tipo_id=2,
            tipo_sigla="LC",
            tipo_descricao="Lei Complementar",
            numero="10",
            ano=2010,
            data="2010-05-10",
            data_publicacao="2010-05-11",
            ementa="Norma base com acentuação",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/10",
            url_pdf=None,
        )
        lc_rep1 = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2015-03-01;20",
            source_id=20,
            tipo_id=2,
            tipo_sigla="LC",
            tipo_descricao="Lei Complementar",
            numero="20",
            ano=2015,
            data="2015-03-01",
            data_publicacao="2015-03-02",
            ementa="Primeira revogação",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/20",
            url_pdf=None,
        )
        lo_bad = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2018-06-15;5000",
            source_id=5000,
            tipo_id=1,
            tipo_sigla="LO",
            tipo_descricao="Lei Ordinária",
            numero="5000",
            ano=2018,
            data="2018-06-15",
            data_publicacao="2018-06-10",
            ementa="Lei ordinária com múltiplos defeitos",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/5000",
            url_pdf=None,
        )
        lo_future = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2022-01-20;5400",
            source_id=5400,
            tipo_id=1,
            tipo_sigla="LO",
            tipo_descricao="Lei Ordinária",
            numero="5400",
            ano=2022,
            data="2022-01-20",
            data_publicacao="2022-01-21",
            ementa="Lei futura",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/5400",
            url_pdf=None,
        )

        texts = {
            lc_base.urn: "Art. 1º Base.\nArt. 2º (Revogado)\n",
            lc_rep1.urn: "Art. 1º Fica revogada a Lei Complementar nº 10/2010.\n",
            lo_bad.urn: (
                "PREÂMBULO: Município de Marechal Cândido Rondon — Paraná.\n"
                "Art. 1º Fica aberto crédito adicional suplementar no valor de R$ 100.000,00 (duzentos mil reais):\n"
                "3.3.90.30.0000 - Material de Consumo R$ 40.000,00\n"
                "3.3.90.39.0000 - Serviços R$ 50.000,00\n"
                "TOTAL R$ 100.000,00\n"
                "Parágrafo único. Detalhe único.\n"
                "§ 1º Primeiro parágrafo conflitante.\n"
                "Art. 2º Aplica-se a Lei nº 5400/2022 e o art. 2º da Lei Complementar nº 10/2010.\n"
                "Art. 2º O relatório será entregue até 31 de abril de 2024 e até 31º de abril de 2024, "
                "além de até 10 de maio de 2018 que que registra o art. 99 da Lei Complementar nº 20/2015.\n"
                "Art. 3º Fica revogada a Lei Complementar nº 10/2010.\n"
                "Art. 4º Revogam-se as disposições em contrário.\n"
            ),
            lo_future.urn: "Art. 1º Norma futura.\n",
        }
        metas = [lc_base, lc_rep1, lo_bad, lo_future]
        meta_by_urn = {m.urn: m for m in metas}
        parsed = {urn: parse_norma_text(txt) for urn, txt in texts.items()}
        achados, summary = analyze_corpus(metas, parsed)

        self.assertGreater(len(achados), 0)
        self.assertIn("por_extracao", summary)

        for a in achados:
            self.assertTrue(a.evidencias, f"{a.id} ({a.categoria}) is missing evidencias")
            for ev in a.evidencias:
                self.assertEqual(len(ev.sha256), 64)
                self.assertGreaterEqual(ev.inicio, 0)
                self.assertGreater(ev.fim, ev.inicio)
                self.assertGreaterEqual(ev.linha_inicio, 1)
                self.assertGreaterEqual(ev.linha_fim, ev.linha_inicio)
                if ev.tipo_fonte == "texto_extraido":
                    raw = texts[ev.urn]
                    self.assertEqual(raw[ev.inicio : ev.fim], ev.trecho_exato)
                    self.assertEqual(ev.sha256, hashlib.sha256(raw.encode("utf-8")).hexdigest())
                    self.assertEqual(ev.ponteiro_json, "")
                elif ev.tipo_fonte == "catalogo_sapl":
                    canon = canonical_catalog_record(meta_by_urn[ev.urn])
                    self.assertEqual(canon[ev.inicio : ev.fim], ev.trecho_exato)
                    self.assertEqual(ev.sha256, hashlib.sha256(canon.encode("utf-8")).hexdigest())
                    self.assertIsNotNone(ev.ponteiro_json)
                    self.assertTrue(ev.ponteiro_json.startswith("/"))
                    self.assertEqual(ev.snapshot, f"catalog.json#/{ev.source_id}")
                else:
                    self.fail(f"Unexpected tipo_fonte: {ev.tipo_fonte}")

        impossible_dates = [a for a in achados if a.categoria == "data_impossivel"]
        self.assertEqual(len(impossible_dates), 2)
        by_quote = {a.evidencias[0].trecho_exato: a for a in impossible_dates}
        self.assertIn("31 de abril de 2024", by_quote)
        self.assertEqual(by_quote["31 de abril de 2024"].extracao, "verificada_no_kernel")
        self.assertIn("31º de abril de 2024", by_quote)
        self.assertEqual(by_quote["31º de abril de 2024"].extracao, "nao_verificada")

        pub_before_sancao = [a for a in achados if a.categoria == "publicacao_anterior_sancao"]
        self.assertEqual(len(pub_before_sancao), 1)
        self.assertEqual(
            [ev.ponteiro_json for ev in pub_before_sancao[0].evidencias],
            ["/data", "/data_publicacao"],
        )

        # Changing 1 byte outside the quote must change the SHA-256 snapshot digest.
        altered_texts = dict(texts)
        altered_texts[lo_bad.urn] = texts[lo_bad.urn] + " "
        altered_parsed = {urn: parse_norma_text(txt) for urn, txt in altered_texts.items()}
        altered_achados, _ = analyze_corpus(metas, altered_parsed)
        orig_date_ev = by_quote["31 de abril de 2024"].evidencias[0]
        alt_date_ev = [
            a.evidencias[0]
            for a in altered_achados
            if a.categoria == "data_impossivel" and a.evidencias[0].trecho_exato == "31 de abril de 2024"
        ][0]
        self.assertEqual(orig_date_ev.trecho_exato, alt_date_ev.trecho_exato)
        self.assertNotEqual(orig_date_ev.sha256, alt_date_ev.sha256)

    def test_tampered_or_missing_verified_evidence_fails_generation_and_kernel(self) -> None:
        meta = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2024-06-15;7001",
            source_id=7001,
            tipo_id=1,
            tipo_sigla="LO",
            tipo_descricao="Lei Ordinária",
            numero="7001",
            ano=2024,
            data="2024-06-15",
            data_publicacao="2024-06-20",
            ementa="Teste data impossível",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/7001",
            url_pdf=None,
        )
        text = "Art. 1º O prazo encerra em 31 de abril de 2024.\n"
        achados, summary = analyze_corpus([meta], {meta.urn: parse_norma_text(text)})
        date_findings = [a for a in achados if a.categoria == "data_impossivel"]
        self.assertEqual(len(date_findings), 1)
        self.assertEqual(date_findings[0].extracao, "verificada_no_kernel")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "resultados"
            write_results(date_findings, summary, out_dir)
            achados_path = out_dir / "achados.json"
            raw_items = json.loads(achados_path.read_text(encoding="utf-8"))

            # Tamper payload numbers while keeping the exact quote "31 de abril de 2024" -> must fail fast.
            tampered = json.loads(json.dumps(raw_items))
            tampered[0]["payload"]["dia"] = 30
            tampered[0]["payload"]["mes"] = 2
            tampered_path = out_dir / "tampered.json"
            tampered_path.write_text(json.dumps(tampered), encoding="utf-8")
            with self.assertRaises(ValueError):
                generate_lean(tampered_path, root, module_name="Tampered")

            # Remove evidencias on a verificada_no_kernel finding -> must fail fast.
            missing_ev = json.loads(json.dumps(raw_items))
            missing_ev[0]["evidencias"] = []
            missing_path = out_dir / "missing.json"
            missing_path.write_text(json.dumps(missing_ev), encoding="utf-8")
            with self.assertRaises(ValueError):
                generate_lean(missing_path, root, module_name="Missing")

            # Valid generation compiles with Lean 4 kernel, whereas tampering the Lean theorem fails kernel check.
            n = generate_lean(achados_path, root, module_name="Valid")
            self.assertEqual(n, 1)
            valid_lean = root / "BrLaw" / "Achados" / "Valid.lean"
            valid_code = valid_lean.read_text(encoding="utf-8")
            self.assertIn("BrLaw.Evidencia.DataExtraidaConfere", valid_code)

            lake = shutil.which("lake")
            if lake:
                repo_root = Path(__file__).resolve().parent.parent
                ok = subprocess.run(
                    [lake, "env", "lean", str(valid_lean)],
                    cwd=repo_root,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(ok.returncode, 0, ok.stderr + ok.stdout)

                tampered_lean = root / "BrLaw" / "Achados" / "TamperedLean.lean"
                tampered_code = valid_code.replace(" 31 4 2024 :=", " 30 2 2024 :=")
                self.assertNotEqual(tampered_code, valid_code)
                tampered_lean.write_text(tampered_code, encoding="utf-8")
                bad = subprocess.run(
                    [lake, "env", "lean", str(tampered_lean)],
                    cwd=repo_root,
                    capture_output=True,
                    text=True,
                )
                self.assertNotEqual(bad.returncode, 0, "Tampered DataExtraidaConfere theorem unexpectedly compiled")


if __name__ == "__main__":
    unittest.main()
