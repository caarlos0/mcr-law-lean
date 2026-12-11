"""Unit tests for the BrLaw Python pipeline."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.analyze import analyze_corpus, write_results
from scripts.categorize import categorize_law
from scripts.desig import decode_artigo, decode_paragrafo, encode_artigo, encode_inciso, encode_paragrafo
from scripts.extract_text import is_placeholder_text, looks_like_bad_ocr
from scripts.gen_lean import generate_lean
from scripts.gen_site import _fnv1a32, generate_catalog_assets, generate_site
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
            self.assertIn(".normaRevogada", lean_code)
            self.assertIn(".artigoInexistente", lean_code)

            site_rows = generate_site(out_dir, root / "docs" / "index.html")
            self.assertEqual(site_rows, len(achados))
            html = (root / "docs" / "index.html").read_text(encoding="utf-8")
            self.assertIn("law-data", html)
            self.assertIn("BrLaw/Achados/Mcr.lean#L", html)
            self.assertIn("remissao_norma_revogada", html)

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


class TestFineRangeConflicts(unittest.TestCase):
    @staticmethod
    def _meta(source_id: int, tipo_sigla: str, numero: str, ano: int, data: str) -> NormaMeta:
        tipo_id = 2 if tipo_sigla == "LC" else 1
        tipo_desc = "Lei Complementar" if tipo_sigla == "LC" else "Lei Ordinária"
        return NormaMeta(
            urn=build_urn("M", tipo_sigla, data, numero, estado="Paraná", municipio="Marechal Cândido Rondon"),
            source_id=source_id,
            tipo_id=tipo_id,
            tipo_sigla=tipo_sigla,
            tipo_descricao=tipo_desc,
            numero=numero,
            ano=ano,
            data=data,
            data_publicacao=data,
            ementa=f"Norma {tipo_sigla} {numero}/{ano}",
            url_norma=f"https://sapl.marechalcandidorondon.pr.leg.br/norma/{source_id}",
            url_pdf=None,
        )

    def test_parse_supported_forms_offsets_and_rejections(self) -> None:
        text = (
            "Art. 10. Pela infração ao art. 5º desta Lei, aplicável ao proprietário, "
            "multa de R$ 100,50 a R$ 1.500,00.\n"
            "§ 1º Pela infração ao art. 5º desta Lei, aplicável à pessoa jurídica:\n"
            "I - multa entre 10 e 50 UFMs;\n"
            "II - em caso de reincidência, multa com mínimo de 5,25 e máximo de 20,5 VR.\n"
            "Art. 11. Rejeições e não junção de subitens:\n"
            "I - disposições:\n"
            "a) multa de R$ 100,00\n"
            "b) a R$ 500,00.\n"
            "II - multa de R$ 100,00 a 50 UFM.\n"
            "III - multa de 10 a 50.\n"
            "IV - multa de 10% a 50%.\n"
            "V - multa de 10 a 50 por cento.\n"
            "VI - multa de R$ 500,00.\n"
            "VII - parcelamento de multa de R$ 100,00 a R$ 500,00 em 2 a 6 parcelas.\n"
            "VIII - multa de R$ 100.50 a R$ 500,00.\n"
            "IX - multa de 10,123 a 20 UFM.\n"
            "Art. 12. O art. 9º da Lei nº 10/2010 passa a vigorar com a seguinte redação:\n"
            "\"Art. 9º Multa de R$ 900,00 a R$ 100,00.\"\n"
        )
        parsed = parse_norma_text(text)
        self.assertEqual(len(parsed.faixas_multa), 3)

        r0, r1, r2 = parsed.faixas_multa
        # Caput BRL range
        self.assertEqual((r0.artigo, r0.paragrafo, r0.inciso), (1000, 0, 0))
        self.assertEqual((r0.min_value, r0.max_value, r0.unit), (10050, 150000, "BRL"))
        self.assertEqual(text[r0.range_start : r0.range_end], r0.raw_range)
        self.assertEqual(r0.start_line, 1)
        self.assertEqual(r0.end_line, 1)
        self.assertIn(r0.raw_range, text[r0.clause_start : r0.clause_end])
        self.assertEqual(r0.offense_ref, {"scope": "self", "artigo": 500, "paragrafo": 0, "inciso": 0})
        self.assertEqual(r0.liable_party, "proprietario")
        self.assertEqual(r0.qualifiers, [])

        # Paragraph 1, Inciso I (UFM)
        self.assertEqual((r1.artigo, r1.paragrafo, r1.inciso), (1000, 100, 100))
        self.assertEqual((r1.min_value, r1.max_value, r1.unit), (1000, 5000, "UFM"))
        self.assertEqual(text[r1.range_start : r1.range_end], r1.raw_range)
        self.assertEqual(r1.start_line, 3)
        self.assertEqual(r1.end_line, 3)

        # Paragraph 1, Inciso II (VR + min/max + qualifier)
        self.assertEqual((r2.artigo, r2.paragrafo, r2.inciso), (1000, 100, 200))
        self.assertEqual((r2.min_value, r2.max_value, r2.unit), (525, 2050, "VR"))
        self.assertEqual(text[r2.range_start : r2.range_end], r2.raw_range)
        self.assertEqual(r2.start_line, 4)
        self.assertEqual(r2.end_line, 4)
        self.assertEqual(r2.qualifiers, ["reincidencia"])

    def test_inverted_incompatible_compatible_controls_and_lean_gen(self) -> None:
        lc_base = self._meta(100, "LC", "100", 2020, "2020-05-10")
        lc_conflict = self._meta(101, "LC", "101", 2021, "2021-06-15")
        lc_touch_and_controls = self._meta(102, "LC", "102", 2022, "2022-07-20")
        lc_old_repealed = self._meta(103, "LC", "103", 2015, "2015-03-01")
        lc_superseded = self._meta(104, "LC", "104", 2018, "2018-04-01")
        lc_amender = self._meta(105, "LC", "105", 2023, "2023-01-10")

        # LC 100: defines base offense Art. 5 + inverted fine range in Art. 6 (not sorted, excluded from pair checks)
        text_base = (
            "Art. 5º Proibição de descarte irregular.\n"
            "Parágrafo único. Pela infração ao art. 5º desta Lei, aplicável ao proprietário, "
            "multa de 10 a 20 UFM.\n"
            "Art. 6º Pela infração ao art. 5º desta Lei, aplicável ao proprietário, "
            "multa de 80 a 30 UFM.\n"
        )
        # LC 101: disjoint fine range for same offense (Art. 5 of LC 100/2020), same unit (UFM), same liable party
        text_conflict = (
            "Art. 1º Pela infração ao art. 5º da Lei Complementar nº 100/2020, aplicável ao proprietário, "
            "multa de 30 até 60 UFM.\n"
        )
        # LC 102: touching range (20..25 UFM -> compatible with 10..20 UFM; disjoint with 30..60 UFM)
        # + negative controls: different liable party, different unit, different qualifier, ambiguous offense
        text_controls = (
            "Art. 1º Pela infração ao art. 5º da Lei Complementar nº 100/2020, aplicável ao proprietário, "
            "multa de 20 a 25 UFM.\n"
            "Art. 2º Pela infração ao art. 5º da Lei Complementar nº 100/2020, aplicável à pessoa jurídica, "
            "multa de 200 a 300 UFM.\n"
            "Art. 3º Pela infração ao art. 5º da Lei Complementar nº 100/2020, aplicável ao proprietário, "
            "multa de R$ 500,00 a R$ 1.000,00.\n"
            "Art. 4º Em caso de reincidência na infração ao art. 5º da Lei Complementar nº 100/2020, "
            "aplicável ao proprietário, multa de 100 a 200 UFM.\n"
            "Art. 5º Pela infração às normas ambientais, aplicável ao proprietário, "
            "multa de 500 a 900 UFM.\n"
            "Art. 6º Pela infração aos arts. 5º e 6º da Lei Complementar nº 100/2020, aplicável ao proprietário, "
            "multa de 500 a 900 UFM.\n"
        )
        # LC 103: repealed norm (historical version control — must not conflict)
        text_old_repealed = (
            "Art. 1º Pela infração ao art. 5º da Lei Complementar nº 100/2020, aplicável ao proprietário, "
            "multa de 400 a 500 UFM.\n"
        )
        # LC 104: Art. 1 superseded by LC 105 (historical version control — must not conflict)
        text_superseded = (
            "Art. 1º Pela infração ao art. 5º da Lei Complementar nº 100/2020, aplicável ao proprietário, "
            "multa de 700 a 800 UFM.\n"
        )
        # LC 105: repeals LC 103 and supersedes Art. 1 of LC 104
        text_amender = (
            "Art. 1º Fica revogada, na íntegra, a Lei Complementar nº 103/2015.\n"
            "Art. 2º O art. 1º da Lei Complementar nº 104/2018 passa a vigorar com a seguinte redação:\n"
            "\"Art. 1º Sem penalidade pecuniária.\"\n"
        )

        catalog = [lc_base, lc_conflict, lc_touch_and_controls, lc_old_repealed, lc_superseded, lc_amender]
        parsed = {
            lc_base.urn: parse_norma_text(text_base),
            lc_conflict.urn: parse_norma_text(text_conflict),
            lc_touch_and_controls.urn: parse_norma_text(text_controls),
            lc_old_repealed.urn: parse_norma_text(text_old_repealed),
            lc_superseded.urn: parse_norma_text(text_superseded),
            lc_amender.urn: parse_norma_text(text_amender),
        }

        achados, summary = analyze_corpus(catalog, parsed)
        inv = [a for a in achados if a.categoria == "multa_faixa_invertida"]
        inc = [a for a in achados if a.categoria == "multa_faixas_incompativeis"]

        # Exactly 1 inverted range (80..30 UFM)
        self.assertEqual(len(inv), 1)
        self.assertEqual(inv[0].grau, "certo")
        self.assertEqual(inv[0].payload["min_value"], 8000)
        self.assertEqual(inv[0].payload["max_value"], 3000)

        # Matched group has 3 operative ordered ranges: [10..20], [30..60], [20..25]
        # Pairs: (10..20, 30..60) disjoint, (10..20, 20..25) touching=compatible, (30..60, 20..25) disjoint
        # -> 2 incompatible findings, 1 compatible pair; controls & historical versions excluded!
        self.assertEqual(len(inc), 2)
        for a in inc:
            self.assertEqual(a.grau, "provavel")

        fine_audit = summary["faixas_multa"]
        self.assertEqual(fine_audit["inverted_ranges"], 1)
        self.assertEqual(fine_audit["checked_pairs"], 3)
        self.assertEqual(fine_audit["compatible_pairs"], 1)
        self.assertEqual(fine_audit["incompatible_pairs"], 2)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "resultados"
            write_results(achados, summary, out_dir)
            self.assertTrue((out_dir / "faixas_multa.json").exists())

            n = generate_lean(out_dir / "achados.json", root, module_name="Mcr")
            # Passing witnesses must NOT inflate finding theorem count
            self.assertEqual(n, len(achados))

            lean_code = (root / "BrLaw" / "Achados" / "Mcr.lean").read_text(encoding="utf-8")
            self.assertIn("BrLaw.Regras.faixaOrdenada 8000 3000 = false := by decide +kernel", lean_code)
            self.assertIn("BrLaw.Regras.faixasCompativeis", lean_code)

            witness_file = root / "BrLaw" / "Achados" / "McrFaixas.lean"
            self.assertTrue(witness_file.exists())
            witness_code = witness_file.read_text(encoding="utf-8")
            self.assertIn("BrLaw.Regras.faixaOrdenada 1000 2000 = true := by decide +kernel", witness_code)
            self.assertIn("BrLaw.Regras.faixasCompativeis 1000 2000 2000 2500 = true := by decide +kernel", witness_code)

            achados_root = (root / "BrLaw" / "Achados.lean").read_text(encoding="utf-8")
            self.assertIn("import BrLaw.Achados.McrFaixas", achados_root)

            site_rows = generate_site(out_dir, root / "docs" / "index.html")
            # Dashboard findings stay problem-only
            self.assertEqual(site_rows, len(achados))
            html = (root / "docs" / "index.html").read_text(encoding="utf-8")
            self.assertIn("multa_faixa_invertida", html)
            self.assertIn("multa_faixas_incompativeis", html)


if __name__ == "__main__":
    unittest.main()
