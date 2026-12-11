"""Offline tests for Portuguese number-word parsing and written-numeral verification."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from scripts.analyze import analyze_corpus, write_results
from scripts.gen_lean import generate_lean
from scripts.gen_site import CATEGORY_META, generate_site
from scripts.number_words import parse_brl_words, parse_cardinal, parse_percent_words
from scripts.parse_norma import parse_norma_text
from scripts.sources.sapl import NormaMeta


class TestNumberWords(unittest.TestCase):
    def test_cardinal_valid(self) -> None:
        cases = [
            ("zero", 0),
            ("um", 1),
            ("uma", 1),
            ("quatorze", 14),
            ("catorze", 14),
            ("vinte e cinco", 25),
            ("Cinqüenta e Oito", 58),
            ("cem", 100),
            ("cento e um", 101),
            ("duzentos", 200),
            ("novecentos e noventa e nove", 999),
            ("mil", 1_000),
            ("um mil", 1_000),
            ("mil e quinhentos", 1_500),
            ("cem mil", 100_000),
            ("um milhão", 1_000_000),
            ("dois milhões", 2_000_000),
            ("um milhão, duzentos mil, trezentos e quarenta e cinco", 1_200_345),
            ("um milhão e quinhentos mil", 1_500_000),
            ("um bilhão e duzentos milhões", 1_200_000_000),
        ]
        for text, expected in cases:
            with self.subTest(text=text):
                self.assertEqual(parse_cardinal(text), expected)

    def test_cardinal_invalid(self) -> None:
        invalid = [
            "",
            "   ",
            "cem e um",
            "cem e vinte",
            "cento",
            "cento vinte",
            "vinte cinco",
            "vinte e dez",
            "vinte e trinta",
            "vinte e",
            "e vinte",
            "mil e",
            "mil,",
            ", mil",
            "um milhão, e duzentos",
            "um milhão,, duzentos",
            "mil mil",
            "dois mil um milhão",
            "um milhões",
            "dois milhão",
            "milhão",
            "zero mil",
            "cem e zero",
            "c3m",
            "cem!",
            "um e meio",
            "100",
        ]
        for text in invalid:
            with self.subTest(text=text):
                self.assertIsNone(parse_cardinal(text))

    def test_brl_words_valid_and_invalid(self) -> None:
        valid = [
            ("zero reais", 0),
            ("um real", 100),
            ("mil reais", 100_000),
            ("um mil reais", 100_000),
            ("um milhão de reais", 100_000_000),
            ("dois milhões de reais", 200_000_000),
            ("um milhão de reais e cinquenta centavos", 100_000_050),
            ("um milhão, duzentos mil reais e vinte e cinco centavos", 120_000_025),
            ("um centavo", 1),
            ("cinquenta centavos", 50),
            ("cinquenta centavos de real", 50),
            ("mil reais e um centavo", 100_001),
        ]
        for text, expected in valid:
            with self.subTest(valid=text):
                self.assertEqual(parse_brl_words(text), expected)

        invalid = [
            "mil de reais",
            "cem de reais",
            "um milhão e quinhentos mil de reais",
            "um reais",
            "dois real",
            "um centavos",
            "dois centavo",
            "cem reais e cem centavos",
            "mil cruzeiros",
            "cem cruzados",
            "um real e meio",
            "cem reais mensais",
            "dez a vinte reais",
            "menos dez reais",
            "mil",
        ]
        for text in invalid:
            with self.subTest(invalid=text):
                self.assertIsNone(parse_brl_words(text))

    def test_percent_words_valid_and_invalid(self) -> None:
        valid = [
            ("zero por cento", 0),
            ("um por cento", 100),
            ("quinze por cento", 1_500),
            ("cem por cento", 10_000),
            ("um décimo por cento", 10),
            ("cinco décimos por cento", 50),
            ("um centésimo por cento", 1),
            ("vinte centésimos por cento", 20),
            ("oitenta e nove centésimos por cento", 89),
            ("um inteiro e cinco décimos por cento", 150),
            ("dois inteiros e vinte e cinco centésimos por cento", 225),
            ("dois inteiros e cinco centésimos por cento", 205),
            ("zero vírgula cinco por cento", 50),
            ("dois vírgula cinco por cento", 250),
            ("cinco vírgula zero por cento", 500),
            ("zero vírgula vinte e cinco por cento", 25),
            ("um vírgula dez por cento", 110),
            ("zero vírgula oitenta e nove por cento", 89),
            ("zero vírgula zero cinco por cento", 5),
            ("um vírgula zero dois por cento", 102),
        ]
        for text, expected in valid:
            with self.subTest(valid=text):
                self.assertEqual(parse_percent_words(text), expected)

        invalid = [
            "zero vírgula cento e vinte e cinco por cento",
            "dois vírgula dois cinco por cento",
            "zero vírgula zero zero cinco por cento",
            "um e meio por cento",
            "meio por cento",
            "dez décimos por cento",
            "cem centésimos por cento",
            "um inteiro por cento",
            "cinco porcento",
            "cinco por cento ao mês",
            "dez a vinte por cento",
            "vírgula cinco por cento",
            "dois vírgula por cento",
        ]
        for text in invalid:
            with self.subTest(invalid=text):
                self.assertIsNone(parse_percent_words(text))


class TestWrittenNumeralsPipeline(unittest.TestCase):
    def _meta(self, numero: str = "100") -> NormaMeta:
        return NormaMeta(
            urn=f"urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2025-05-01;{numero}",
            source_id=int(numero),
            tipo_id=1,
            tipo_sigla="LO",
            tipo_descricao="Lei Ordinária",
            numero=numero,
            ano=2025,
            data="2025-05-01",
            data_publicacao="2025-05-02",
            ementa="Dispõe sobre valores e alíquotas.",
            url_norma=f"https://sapl.marechalcandidorondon.pr.leg.br/norma/{numero}",
            url_pdf=None,
        )

    def test_matching_corpus_patterns_emit_no_findings(self) -> None:
        meta = self._meta("101")
        text = """
Ementa: Autoriza repasse de R$ 2.000.000,00 (dois milhões de reais).
Art. 1º A taxa mínima é de R$ 0,50 (cinquenta centavos) e o teto é de R$ 1.200.300,00 (um milhão, duzentos mil, trezentos reais).
Art. 2º O auxílio será de R$ 500,00
(quinhentos reais) por exercício.
Art. 3º De R$ 100,00 (cem reais) a R$ 200,00 (duzentos reais), com alíquotas de 5% (cinco por cento) e 10% (dez por cento).
Art. 4º Aplica-se 0,05% (zero vírgula zero cinco por cento), 0,50% (zero vírgula cinco por cento), 0,5% (cinco décimos por cento) e 2,25% (dois inteiros e vinte e cinco centésimos por cento).
"""
        parsed = parse_norma_text(text)
        self.assertEqual(len(parsed.numerais), 12)
        for pair in parsed.numerais:
            self.assertEqual(pair.numerico, pair.por_extenso, pair.par_original)

        achados, _ = analyze_corpus([meta], {meta.urn: parsed})
        self.assertEqual([a for a in achados if a.categoria == "numeral_extenso_divergente"], [])

    def test_negative_controls_are_skipped(self) -> None:
        meta = self._meta("102")
        text = """
Art. 1º Valores históricos Cr$ 100,00 (duzentos reais) e NCz$ 50,00 (cem reais).
Art. 2º Formato com ponto R$ 30.00 (vinte reais) e 1.5% (dois por cento).
Art. 3º Mais de duas casas R$ 1.000,005 (dois mil reais) e 0,125% (um por cento).
Art. 4º Unidades incompatíveis R$ 100,00 (cem por cento), 5% (cinco reais), R$ 100,00 (duzentos reais mensais).
Art. 5º Frações informais 1,5% (um e meio por cento) e R$ 1,50 (um real e meio).
Art. 6º Faixas e sinais 5 a 10% (cinco por cento), -R$ 100,00 (duzentos reais), +R$ 100,00 (duzentos reais), -5% (dez por cento), R$ -100,00 (duzentos reais).
Art. 7º Parênteses aninhados R$ 100,00 (duzentos (200) reais) e quebra dupla R$ 100,00

(duzentos reais).
Gabinete do Prefeito, em 1º de maio de 2025.
R$ 1.000,01 (mil reais)
ANEXO I
0,89% (vinte centésimos por cento)
"""
        parsed = parse_norma_text(text)
        self.assertEqual(parsed.numerais, [])
        achados, _ = analyze_corpus([meta], {meta.urn: parsed})
        self.assertEqual([a for a in achados if a.categoria == "numeral_extenso_divergente"], [])

    def test_mismatches_generate_achados_lean_and_dashboard(self) -> None:
        meta = self._meta("103")
        text = """
Ementa: Autoriza crédito de R$ 1.000,01 (mil reais).
Art. 1º A alíquota será de 0,89% (vinte centésimos por cento) e a multa de 0,05% (zero vírgula cinco por cento).
"""
        parsed = parse_norma_text(text)
        achados, summary = analyze_corpus([meta], {meta.urn: parsed})
        num_achados = [a for a in achados if a.categoria == "numeral_extenso_divergente"]
        self.assertEqual(len(num_achados), 3)

        first, second, third = num_achados
        self.assertEqual(first.grau, "provavel")
        self.assertEqual(first.artigo, 0)
        self.assertEqual(first.paragrafo, 0)
        self.assertEqual(first.norma_origem, "LO 103/2025")
        self.assertEqual(first.norma_alvo, "LO 103/2025")
        self.assertTrue(first.teorema.startswith("num_extenso_"))
        self.assertEqual(
            first.payload,
            {
                "unidade": "centavos",
                "numerico": 100_001,
                "por_extenso": 100_000,
                "par_original": "R$ 1.000,01 (mil reais)",
            },
        )
        self.assertEqual(
            second.payload,
            {
                "unidade": "centesimos_percentuais",
                "numerico": 89,
                "por_extenso": 20,
                "par_original": "0,89% (vinte centésimos por cento)",
            },
        )
        self.assertEqual(
            third.payload,
            {
                "unidade": "centesimos_percentuais",
                "numerico": 5,
                "por_extenso": 50,
                "par_original": "0,05% (zero vírgula cinco por cento)",
            },
        )

        self.assertIn("numeral_extenso_divergente", CATEGORY_META)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "resultados"
            write_results(achados, summary, out_dir)

            n = generate_lean(out_dir / "achados.json", root, module_name="Mcr")
            self.assertEqual(n, len(achados))
            lean_code = (root / "BrLaw" / "Achados" / "Mcr.lean").read_text(encoding="utf-8")
            self.assertIn(
                f"theorem {first.teorema} : BrLaw.Evidencia.RegraSobreDadosExtraidos "
                f"{first.teorema}_evidencias ((100001 : Nat) ≠ 100000) := by decide +kernel",
                lean_code,
            )
            self.assertIn(
                f"theorem {second.teorema} : BrLaw.Evidencia.RegraSobreDadosExtraidos "
                f"{second.teorema}_evidencias ((89 : Nat) ≠ 20) := by decide +kernel",
                lean_code,
            )
            self.assertIn(
                f"theorem {third.teorema} : BrLaw.Evidencia.RegraSobreDadosExtraidos "
                f"{third.teorema}_evidencias ((5 : Nat) ≠ 50) := by decide +kernel",
                lean_code,
            )

            rows = generate_site(out_dir, root / "docs" / "index.html")
            self.assertEqual(rows, len(achados))
            html = (root / "docs" / "index.html").read_text(encoding="utf-8")
            self.assertIn("numeral_extenso_divergente", html)
            self.assertIn("Numeral por extenso", html)


if __name__ == "__main__":
    unittest.main()
