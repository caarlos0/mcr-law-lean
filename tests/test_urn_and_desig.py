"""Unit tests for the BrLaw Python pipeline."""

from __future__ import annotations

import unittest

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
from scripts.extract_text import is_placeholder_text, looks_like_bad_ocr
from scripts.urn import build_urn


class TestUrnAndDesig(unittest.TestCase):
    def test_urn_municipal_estadual_federal(self) -> None:
        self.assertEqual(
            build_urn(
                "M",
                "LC",
                "2025-12-16",
                "167",
                estado="Paraná",
                municipio="Marechal Cândido Rondon",
            ),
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
        self.assertTrue(
            looks_like_bad_ocr(
                "Art. 1º Em fun¢do do cargo de diretor municipal.\nArt. 2º Revoga."
            )
        )
        self.assertTrue(
            looks_like_bad_ocr(
                "Art. 1º Texto inicial.\nArt. r Texto com OCR ruim.\nArt. 3º Vigência."
            )
        )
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
        self.assertTrue(
            is_placeholder_text("Lei proveniente do(a) PROJETO DE LEI 44/2009")
        )
        self.assertTrue(
            is_placeholder_text(
                "<html><body>ALTERA LEI COMPLEMENTAR N 26/2002<br /></body></html>"
            )
        )
        self.assertFalse(
            is_placeholder_text(
                "Art. 1º Fica autorizada a abertura de crédito suplementar."
            )
        )


if __name__ == "__main__":
    unittest.main()
