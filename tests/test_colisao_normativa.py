"""Unit tests for the BrLaw Python pipeline."""

from __future__ import annotations

import unittest

from tests._fixtures import (
    _make_meta,
    _run_fixture,
)


class TestColisaoNormativaSimultanea(unittest.TestCase):
    def test_mcr_chapter_collision_out_of_catalog_and_ocr_normalization(self) -> None:
        m_lo = _make_meta(
            10352, "LO", "5251", "2021-06-29", data_publicacao="2021-06-29"
        )
        m_lc = _make_meta(
            10353, "LC", "129", "2021-06-29", data_publicacao="2021-06-29"
        )
        txt_lo = (
            "LEI nº 5.251, DE 29 DE JUNHO DE 2021\n"
            "Art. 1º Fica alterado o Livro Segundo, Título Il, Capítulo Ill, da Lei\n"
            "Complementar nº 026/2002, que passa a vigorar com a seguinte redação:\n"
            "Art. 2º Fica acrescido o inciso V, ao art. 117, da Lei Complementar\n"
            "Municipal nº 026/2002, com a seguinte redação:\n"
            "Art. 3º Esta Lei entra em vigor na data de sua publicação.\n"
        )
        txt_lc = (
            "LEI COMPLEMENTAR nº 129, DE 29 DE JUNHO DE 2021\n"
            "Art. 1º Fica alterado o Livro Segundo, Título II, Capítulo III, da Lei\n"
            "Complementar nº 026/2002, que passa a vigorar com a seguinte redação:\n"
            "Art. 2º Fica acrescido o inciso V, ao art. 117, da Lei Complementar\n"
            "Municipal nº 026/2002, com a seguinte redação:\n"
            "Art. 3º Esta Lei Complementar entra em vigor na data de sua publicação.\n"
        )
        achados, _ = _run_fixture([(m_lo, txt_lo), (m_lc, txt_lc)])
        hits = [a for a in achados if a.categoria == "colisao_normativa_simultanea"]
        self.assertEqual(len(hits), 1)
        hit = hits[0]
        self.assertEqual(hit.norma_origem, "LO 5251/2021")
        self.assertEqual(hit.norma_alvo, "LC 26/2002")
        self.assertEqual(hit.payload["modo"], "mesma_data")
        self.assertEqual(hit.payload["a"]["data_vigencia"], 20210629)
        self.assertEqual(hit.payload["b"]["data_vigencia"], 20210629)
        self.assertEqual(
            hit.payload["a"]["dispositivo"], "livro.2:titulo.II:capitulo.III"
        )
        self.assertIn("art.117:inc.V", hit.detalhe)

    def test_same_sanction_different_publication_dates_is_sequential_not_collision(
        self,
    ) -> None:
        base = _make_meta(10, "LC", "10", "2010-01-01", data_publicacao="2010-01-02")
        m_a = _make_meta(
            10352, "LO", "5251", "2021-06-29", data_publicacao="2021-06-29"
        )
        m_b = _make_meta(10353, "LC", "129", "2021-06-29", data_publicacao="2021-06-30")
        txt_a = (
            "Art. 1º Fica alterado o art. 10 da Lei Complementar nº 10/2010.\n"
            "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
        )
        txt_b = (
            "Art. 1º Fica alterado o art. 10 da Lei Complementar nº 10/2010.\n"
            "Art. 2º Esta Lei Complementar entra em vigor na data de sua publicação.\n"
        )
        achados, _ = _run_fixture(
            [(base, "Art. 10. Base.\n"), (m_a, txt_a), (m_b, txt_b)]
        )
        hits = [a for a in achados if a.categoria == "colisao_normativa_simultanea"]
        self.assertEqual(hits, [])

    def test_unestablished_commencement_is_skipped(self) -> None:
        base = _make_meta(10, "LC", "10", "2010-01-01", data_publicacao="2010-01-02")
        m_a = _make_meta(200, "LC", "200", "2021-06-29", data_publicacao="2021-06-29")
        m_b = _make_meta(201, "LC", "201", "2021-06-29", data_publicacao="2021-06-29")
        # No commencement clause -> cannot establish effective date -> must skip
        txt = "Art. 1º Fica alterado o art. 10 da Lei Complementar nº 10/2010.\n"
        achados, _ = _run_fixture([(base, "Art. 10. Base.\n"), (m_a, txt), (m_b, txt)])
        hits = [a for a in achados if a.categoria == "colisao_normativa_simultanea"]
        self.assertEqual(hits, [])

    def test_semicolon_exception_in_commencement_clause_is_rejected(self) -> None:
        base = _make_meta(10, "LC", "10", "2010-01-01", data_publicacao="2010-01-02")
        m_a = _make_meta(210, "LC", "210", "2021-06-29", data_publicacao="2021-06-29")
        m_b = _make_meta(211, "LC", "211", "2021-06-29", data_publicacao="2021-06-29")
        txt_a = (
            "Art. 1º Fica alterado o art. 10 da Lei Complementar nº 10/2010.\n"
            "Art. 2º Esta Lei entra em vigor na data de sua publicação; "
            "exceto o art. 1º, que entra em vigor em 1º de julho de 2021.\n"
        )
        txt_b = (
            "Art. 1º Fica alterado o art. 10 da Lei Complementar nº 10/2010.\n"
            "Art. 2º Esta Lei Complementar entra em vigor na data de sua publicação.\n"
        )
        achados, _ = _run_fixture(
            [(base, "Art. 10. Base.\n"), (m_a, txt_a), (m_b, txt_b)]
        )
        hits = [a for a in achados if a.categoria == "colisao_normativa_simultanea"]
        self.assertEqual(hits, [])

    def test_disjoint_plural_child_lists_do_not_collapse_to_parent(self) -> None:
        base = _make_meta(10, "LC", "10", "2010-01-01", data_publicacao="2010-01-02")
        m_a = _make_meta(300, "LC", "300", "2021-06-29", data_publicacao="2021-06-29")
        m_b = _make_meta(301, "LC", "301", "2021-06-29", data_publicacao="2021-06-29")
        txt_a = (
            "Art. 1º Ficam alteradas as alíneas a e b do inciso III do art. 10 da Lei Complementar nº 10/2010.\n"
            "Art. 2º Ficam alterados os incisos I e II do § 1º do art. 10 da Lei Complementar nº 10/2010.\n"
            "Art. 3º Esta Lei Complementar entra em vigor na data de sua publicação.\n"
        )
        txt_b = (
            "Art. 1º Ficam alteradas as alíneas c e d do inciso III do art. 10 da Lei Complementar nº 10/2010.\n"
            "Art. 2º Ficam alterados os incisos III e IV do § 1º do art. 10 da Lei Complementar nº 10/2010.\n"
            "Art. 3º Esta Lei Complementar entra em vigor na data de sua publicação.\n"
        )
        achados, _ = _run_fixture(
            [(base, "Art. 10. Base.\n"), (m_a, txt_a), (m_b, txt_b)]
        )
        hits = [a for a in achados if a.categoria == "colisao_normativa_simultanea"]
        self.assertEqual(hits, [])

    def test_guardrails_passive_notes_generic_clauses_and_distinct_levels(self) -> None:
        base = _make_meta(10, "LC", "10", "2010-01-01", data_publicacao="2010-01-02")
        m1 = _make_meta(100, "LO", "100", "2021-06-29", data_publicacao="2021-06-29")
        m2 = _make_meta(101, "LO", "101", "2021-06-29", data_publicacao="2021-06-29")
        txt1 = (
            "Art. 1º Conforme redação alterada pela Lei Complementar nº 10/2010.\n"
            "Art. 2º Fica autorizado a alterar, no que couber, a Lei Complementar nº 10/2010.\n"
            "Art. 3º Fica alterado o caput do art. 10 da Lei Complementar nº 10/2010.\n"
            "Art. 4º Fica revogado o inciso III do art. 10 da Lei Complementar nº 10/2010.\n"
            "Art. 5º Esta Lei entra em vigor na data de sua publicação.\n"
        )
        txt2 = (
            "Art. 1º Conforme redação alterada pela Lei Complementar nº 10/2010.\n"
            "Art. 2º Fica autorizado a alterar, no que couber, a Lei Complementar nº 10/2010.\n"
            "Art. 3º Fica alterado o art. 11 da Lei Complementar nº 10/2010.\n"
            "Art. 4º Esta Lei entra em vigor na data de sua publicação.\n"
        )
        achados, _ = _run_fixture(
            [(base, "Art. 10. Base.\nArt. 11. Base.\n"), (m1, txt1), (m2, txt2)]
        )
        hits = [a for a in achados if a.categoria == "colisao_normativa_simultanea"]
        self.assertEqual(hits, [])


if __name__ == "__main__":
    unittest.main()
