"""Unit tests for the BrLaw Python pipeline."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from scripts.analyze import analyze_corpus, write_results
from scripts.desig import decode_artigo, decode_paragrafo, encode_artigo, encode_inciso, encode_paragrafo
from scripts.extract_text import is_placeholder_text, looks_like_bad_ocr
from scripts.gen_lean import generate_lean
from scripts.gen_site import generate_site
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
Art. 1º Fica revogada a Lei Complementar nº 10/2010.
Art. 2º Esta lei entra em vigor na data de sua publicação.
"""
        text_active = """
Art. 1º Aplica-se o disposto no art. 1º da Lei Complementar nº 10/2010.
Art. 2º O relatório será entregue até 31 de abril de 2024 e deverá apresentar até 10 de maio de 2024.
Art. 2º O conselho de de fiscalização acompanhará o art. 99 da Lei Complementar nº 20/2020.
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
            self.assertNotIn("BrLaw", html)
            self.assertIn("remissao_norma_revogada", html)


if __name__ == "__main__":
    unittest.main()
