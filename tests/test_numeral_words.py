"""Offline tests for Portuguese number-word parsing and written-numeral verification."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from scripts.analyze import analyze_corpus, write_results
from scripts.gen_lean import generate_lean
from scripts.gen_site import CATEGORY_META, generate_site
from scripts.number_words import (
    parse_brl_words,
    parse_cardinal,
    parse_currency_words,
    parse_percent_words,
)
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
            "hum",
            "hum mil",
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
            "hum real",
            "hum mil reais",
            "um real e meio",
            "cem reais mensais",
            "dez a vinte reais",
            "menos dez reais",
            "mil",
        ]
        for text in invalid:
            with self.subTest(invalid=text):
                self.assertIsNone(parse_brl_words(text))

    def test_historic_currency_words_valid_and_invalid(self) -> None:
        valid = [
            ("Cr$", "um cruzeiro", 100),
            ("Cr$", "hum cruzeiro", 100),
            ("Cr$", "hum mil cruzeiros", 100_000),
            ("Cr$", "vinte e hum cruzeiros", 2_100),
            ("Cr$", "hum milhão de cruzeiros", 100_000_000),
            ("Cr$", "quinhentos mil cruzeiros e cinquenta centavos", 50_000_050),
            ("Cr$", "hum centavo", 1),
            ("Cr$", "cinquenta centavos de cruzeiro", 50),
            ("Cz$", "um cruzado", 100),
            ("Cz$", "dois milhões de cruzados", 200_000_000),
            ("Cz$", "cem cruzados e vinte centavos", 10_020),
            ("Cz$", "trinta centavos de cruzado", 30),
            ("NCz$", "um cruzado novo", 100),
            ("NCz$", "hum cruzado novo", 100),
            ("NCz$", "cem cruzados novos", 10_000),
            ("NCz$", "um milhão de cruzados novos e cinco centavos", 100_000_005),
            ("NCz$", "cinquenta centavos de cruzado novo", 50),
            ("NCr$", "um cruzeiro novo", 100),
            ("NCr$", "quinhentos cruzeiros novos", 50_000),
            ("NCr$", "dez centavos de cruzeiro novo", 10),
            ("CR$", "um cruzeiro real", 100),
            ("CR$", "hum cruzeiro real", 100),
            ("CR$", "novecentos mil cruzeiros reais", 90_000_000),
            (
                "CR$",
                "dois milhões de cruzeiros reais e vinte e cinco centavos",
                200_000_025,
            ),
            ("CR$", "cinquenta centavos de cruzeiro real", 50),
        ]
        for currency, text, expected in valid:
            with self.subTest(currency=currency, valid=text):
                self.assertEqual(parse_currency_words(text, currency), expected)

        # Centavos-abolished regime: integer accepted, centavos rejected
        self.assertEqual(
            parse_currency_words("mil cruzeiros", "Cr$", allow_centavos=False), 100_000
        )
        for text in (
            "cinquenta centavos",
            "cinquenta centavos de cruzeiro",
            "mil cruzeiros e cinquenta centavos",
            "mil cruzeiros e zero centavos",
        ):
            with self.subTest(no_centavos=text):
                self.assertIsNone(
                    parse_currency_words(text, "Cr$", allow_centavos=False)
                )

        invalid = [
            # Cross-currency with identical magnitude
            ("Cr$", "cem reais"),
            ("Cr$", "cem cruzeiros reais"),
            ("Cr$", "cem cruzeiros novos"),
            ("CR$", "cem cruzeiros"),
            ("CR$", "cem reais"),
            ("NCr$", "cem cruzeiros"),
            ("NCz$", "cem cruzados"),
            ("Cz$", "cem cruzados novos"),
            # Partial qualifiers & agreement errors
            ("NCr$", "um cruzeiro"),
            ("NCr$", "um cruzeiro novos"),
            ("NCr$", "um cruzeiros novos"),
            ("NCr$", "dois cruzeiro novo"),
            ("NCz$", "um cruzado"),
            ("NCz$", "dois cruzado novo"),
            ("CR$", "um cruzeiro reais"),
            ("CR$", "dois cruzeiros real"),
            ("Cr$", "um cruzeiros"),
            ("Cr$", "dois cruzeiro"),
            # Wrong centavos-only qualifier or mixed currency
            ("NCr$", "cinquenta centavos de cruzeiro"),
            ("NCr$", "cinquenta centavos de cruzeiros novos"),
            ("CR$", "cinquenta centavos de real"),
            ("Cr$", "um cruzeiro e cinquenta centavos de real"),
            # Monetary halves, extra text, malformed tokens, unknown currency
            ("Cr$", "um cruzeiro e meio"),
            ("CR$", "um cruzeiro real e meio"),
            ("Cr$", "cem cruzeiros mensais"),
            ("Cr$", "cem cruz eiros"),
            ("USD", "cem dolares"),
        ]
        for currency, text in invalid:
            with self.subTest(currency=currency, invalid=text):
                self.assertIsNone(parse_currency_words(text, currency))

    def test_percent_words_valid_and_invalid(self) -> None:
        valid = [
            ("zero por cento", 0),
            ("um por cento", 100),
            ("quinze por cento", 1_500),
            ("cem por cento", 10_000),
            ("meio por cento", 50),
            ("um e meio por cento", 150),
            ("dois e meio por cento", 250),
            ("dez e meio por cento", 1_050),
            ("vinte e um e meio por cento", 2_150),
            ("cem e meio por cento", 10_050),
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
            "meia por cento",
            "um e meia por cento",
            "uma e meio por cento",
            "duas e meio por cento",
            "duzentas e meio por cento",
            "zero e meio por cento",
            "um e um meio por cento",
            "um inteiro e meio por cento",
            "um por cento e meio",
            "um e meio",
            "um e meio por cento ao mês",
            "um terço por cento",
            "hum por cento",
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
    def _meta(self, numero: str = "100", data: str = "2025-05-01") -> NormaMeta:
        ano = int(data[:4])
        return NormaMeta(
            urn=f"urn:lex:br;parana;marechal.candido.rondon:municipal:lei:{data};{numero}",
            source_id=int(numero),
            tipo_id=1,
            tipo_sigla="LO",
            tipo_descricao="Lei Ordinária",
            numero=numero,
            ano=ano,
            data=data,
            data_publicacao=data,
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
Art. 5º Entre 5% (cinco por cento)
e 10% (dez por cento), além de R$ 100,00 e R$ 200,00 (duzentos reais).
"""
        parsed = parse_norma_text(text, norma_data=meta.data)
        self.assertEqual(len(parsed.numerais), 15)
        for pair in parsed.numerais:
            self.assertEqual(pair.numerico, pair.por_extenso, pair.par_original)

        achados, _ = analyze_corpus([meta], {meta.urn: parsed})
        self.assertEqual(
            [a for a in achados if a.categoria == "numeral_extenso_divergente"], []
        )

    def test_historic_currencies_matching_mismatches_and_date_gates(self) -> None:
        equal_cases = [
            (
                "1991-06-10",
                "Art. 1º Crédito de Cr$ 1.500.000,00 (hum milhão e quinhentos mil cruzeiros).",
                "Cr$",
                150_000_000,
            ),
            (
                "1987-05-12",
                "Art. 1º Crédito de Cz$ 250.000,00 (duzentos e cinquenta mil cruzados) e CZ$ 100,50 (cem cruzados e cinquenta centavos).",
                "Cz$",
                25_000_000,
            ),
            (
                "1989-08-20",
                "Art. 1º Repasse de NCz$ 50.000,00 (cinquenta mil cruzados novos) e NCZ$ 1,00 (um cruzado novo).",
                "NCz$",
                5_000_000,
            ),
            (
                "1968-04-15",
                "Art. 1º Verba de NCr$ 10.000,00 (dez mil cruzeiros novos), NCR$ 2.000,00 (dois mil cruzeiros novos) e Ncr$ 1,00 (um cruzeiro novo).",
                "NCr$",
                1_000_000,
            ),
            (
                "1993-10-01",
                "Art. 1º Crédito de CR$ 900.000,00 (novecentos mil cruzeiros reais).",
                "CR$",
                90_000_000,
            ),
            (
                "1966-06-15",
                "Art. 1º Crédito de CR$ 500.000 (quinhentos mil cruzeiros) e CR$ 100.000,00 (cem mil cruzeiros).",
                "Cr$",
                50_000_000,
            ),
            # Exact transition boundary checks
            (
                "1993-07-31",
                "Art. 1º CR$ 1.000,50 (mil cruzeiros e cinquenta centavos).",
                "Cr$",
                100_050,
            ),
            (
                "1993-08-01",
                "Art. 1º CR$ 1.000,50 (mil cruzeiros reais e cinquenta centavos).",
                "CR$",
                100_050,
            ),
            (
                "1994-06-30",
                "Art. 1º CR$ 1.000,50 (mil cruzeiros reais e cinquenta centavos).",
                "CR$",
                100_050,
            ),
            (
                "1964-12-01",
                "Art. 1º Cr$ 100,50 (cem cruzeiros e cinquenta centavos).",
                "Cr$",
                10_050,
            ),
            (
                "1984-08-15",
                "Art. 1º Cr$ 100,50 (cem cruzeiros e cinquenta centavos).",
                "Cr$",
                10_050,
            ),
            (None, "Art. 1º Cr$ 100,00 (cem cruzeiros).", "Cr$", 10_000),
        ]
        for norma_data, text, expected_moeda, first_val in equal_cases:
            with self.subTest(norma_data=norma_data, moeda=expected_moeda):
                parsed = parse_norma_text(text, norma_data=norma_data)
                self.assertGreaterEqual(len(parsed.numerais), 1)
                self.assertEqual(parsed.numerais[0].moeda, expected_moeda)
                self.assertEqual(parsed.numerais[0].numerico, first_val)
                for pair in parsed.numerais:
                    self.assertEqual(pair.numerico, pair.por_extenso, pair.par_original)

        rejected_cases = [
            # CR$ requires trusted ISO date in valid window
            (None, "Art. 1º CR$ 100,00 (duzentos cruzeiros reais)."),
            ("1994-07-01", "Art. 1º CR$ 100,00 (duzentos cruzeiros reais)."),
            ("1968-01-01", "Art. 1º CR$ 100,00 (duzentos cruzeiros)."),
            ("1987-01-01", "Art. 1º CR$ 100,00 (duzentos cruzeiros)."),
            ("invalid-date", "Art. 1º CR$ 100,00 (duzentos cruzeiros reais)."),
            # Cr$ / CR$ case separation
            ("1993-10-01", "Art. 1º Cr$ 100,00 (cem cruzeiros reais)."),
            ("1993-10-01", "Art. 1º CR$ 100,00 (cem cruzeiros)."),
            ("1993-07-31", "Art. 1º CR$ 100,00 (cem cruzeiros reais)."),
            # Centavo-abolished & unknown Cr$ periods reject nonzero fraction or explicit centavos
            ("1964-12-02", "Art. 1º Cr$ 100,50 (cem cruzeiros e cinquenta centavos)."),
            ("1964-12-02", "Art. 1º Cr$ 100,00 (cem cruzeiros e zero centavos)."),
            ("1966-06-15", "Art. 1º CR$ 100,50 (cem cruzeiros e cinquenta centavos)."),
            ("1984-08-16", "Art. 1º Cr$ 100,50 (cem cruzeiros e cinquenta centavos)."),
            (None, "Art. 1º Cr$ 100,50 (cem cruzeiros e cinquenta centavos)."),
            # Whole-token boundary blocks OCR prefixes falling back to CR$/R$
            ("1993-10-01", "Art. 1º XCR$ 100,00 (duzentos cruzeiros reais)."),
            ("2025-05-01", "Art. 1º NOR$ 100,00 (duzentos reais)."),
            # Cross-currency same-magnitude rejection
            ("1991-06-10", "Art. 1º Cr$ 100,00 (cem reais)."),
            ("1987-05-12", "Art. 1º Cz$ 100,00 (cem cruzados novos)."),
        ]
        for norma_data, text in rejected_cases:
            with self.subTest(rejected_date=norma_data, text=text):
                self.assertEqual(
                    parse_norma_text(text, norma_data=norma_data).numerais, []
                )

        # Controlled synthetic historic mismatches -> payload metadata, non-BRL detail, Nat theorem
        meta_cr = self._meta("104", data="1993-10-01")
        parsed_cr = parse_norma_text(
            "Art. 1º Fica aberto crédito de CR$ 900.000,00 (oitocentos mil cruzeiros reais).",
            norma_data=meta_cr.data,
        )
        achados, summary = analyze_corpus([meta_cr], {meta_cr.urn: parsed_cr})
        num_achados = [
            a for a in achados if a.categoria == "numeral_extenso_divergente"
        ]
        self.assertEqual(len(num_achados), 1)
        finding = num_achados[0]
        self.assertEqual(finding.grau, "provavel")
        self.assertIn("(CR$ 900.000,00)", finding.detalhe)
        self.assertIn("(CR$ 800.000,00)", finding.detalhe)
        self.assertNotIn("(R$ ", finding.detalhe)
        self.assertEqual(
            finding.payload,
            {
                "unidade": "centavos",
                "numerico": 90_000_000,
                "por_extenso": 80_000_000,
                "par_original": "CR$ 900.000,00 (oitocentos mil cruzeiros reais)",
                "moeda": "CR$",
            },
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "resultados"
            write_results(achados, summary, out_dir)
            generate_lean(out_dir / "achados.json", root, module_name="Mcr")
            lean_code = (root / "BrLaw" / "Achados" / "Mcr.lean").read_text(
                encoding="utf-8"
            )
            self.assertIn(
                f"theorem {finding.teorema} : BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere "
                f"{finding.teorema}_evidencia (some {finding.teorema}_evidencia_data) "
                f"(.centavos .crReal) 90000000 80000000 := by decide +kernel",
                lean_code,
            )

    def test_dot_decimal_brl_and_percentage_halves(self) -> None:
        meta = self._meta("105")
        matching_text = """
Art. 1º Taxas de R$ 30.00 (trinta reais), R$500.00 (quinhentos reais), R$ 1000.50 (mil reais e cinquenta centavos) e R$ 0.50 (cinquenta centavos).
Art. 2º Preserva milhar brasileiro R$ 30.000 (trinta mil reais) e R$ 30.000,00 (trinta mil reais).
Art. 3º Alíquotas de 0,5% (meio por cento) e 1,5% (um e meio por cento).
"""
        parsed = parse_norma_text(matching_text, norma_data=meta.data)
        self.assertEqual(len(parsed.numerais), 8)
        for pair in parsed.numerais:
            self.assertEqual(pair.numerico, pair.por_extenso, pair.par_original)
        achados, _ = analyze_corpus([meta], {meta.urn: parsed})
        self.assertEqual(
            [a for a in achados if a.categoria == "numeral_extenso_divergente"], []
        )

        mismatch_text = """
Art. 1º Valor de R$ 30.00 (vinte reais) e alíquota de 2,5% (um e meio por cento).
"""
        parsed_mis = parse_norma_text(mismatch_text, norma_data=meta.data)
        achados_mis, _ = analyze_corpus([meta], {meta.urn: parsed_mis})
        nums = [a for a in achados_mis if a.categoria == "numeral_extenso_divergente"]
        self.assertEqual(len(nums), 2)
        self.assertEqual(
            nums[0].payload,
            {
                "unidade": "centavos",
                "numerico": 3_000,
                "por_extenso": 2_000,
                "par_original": "R$ 30.00 (vinte reais)",
            },
        )
        self.assertEqual(
            nums[1].payload,
            {
                "unidade": "centesimos_percentuais",
                "numerico": 250,
                "por_extenso": 150,
                "par_original": "2,5% (um e meio por cento)",
            },
        )

    def test_negative_controls_are_skipped(self) -> None:
        meta = self._meta("102")
        text = """
Art. 1º Moedas cruzadas Cr$ 100,00 (duzentos reais) e NCz$ 50,00 (cem reais).
Art. 2º Pontos inválidos R$ 30.0 (trinta reais), R$ 30.0000 (trinta reais), R$ 1,234.56 (mil reais), R$ 1.234.56 (mil reais), R$ 30.00,00 (trinta reais), Cr$ 30.00 (trinta cruzeiros), 1.5% (dois por cento), 1.50% (dois por cento).
Art. 3º Mais de duas casas R$ 1.000,005 (dois mil reais), 0,125% (um por cento) e 8,539% (oito milésimos por cento).
Art. 4º Unidades incompatíveis R$ 100,00 (cem por cento), 5% (cinco reais), R$ 100,00 (duzentos reais mensais).
Art. 5º Frações excluídas 1,5% (um e meia por cento), 1,5% (uma e meio por cento), 1,5% (um e meio) e R$ 1,50 (um real e meio).
Art. 6º Faixas com um parêntese: 5 a 10% (cinco por cento), 5% até 10% (dez por cento), entre 5% e 10% (dez por cento), R$ 5 a R$ 10 (dez reais), entre R$ 5,00 e R$ 10,00 (dez reais), 5% - 10% (dez por cento), R$ 5,00 - R$ 10,00 (dez reais).
Art. 7º Sinais: -R$ 100,00 (duzentos reais), +R$ 100,00 (duzentos reais), −R$ 100,00 (duzentos reais), − R$ 100,00 (duzentos reais), + R$ 50,00 (cem reais), -5% (dez por cento), - 5% (dez por cento), −5% (dez por cento), R$ -100,00 (duzentos reais), R$ −100,00 (duzentos reais).
Art. 8º Parênteses aninhados R$ 100,00 (duzentos (200) reais) e quebra dupla R$ 100,00

(duzentos reais).
Gabinete do Prefeito, em 1º de maio de 2025.
R$ 30.00 (vinte reais)
ANEXO I
0,89% (vinte centésimos por cento)
"""
        parsed = parse_norma_text(text, norma_data=meta.data)
        self.assertEqual(parsed.numerais, [])
        achados, _ = analyze_corpus([meta], {meta.urn: parsed})
        self.assertEqual(
            [a for a in achados if a.categoria == "numeral_extenso_divergente"], []
        )

    def test_signed_after_clause_punctuation_and_alphanumeric_identifier_prefix(
        self,
    ) -> None:
        meta = self._meta("102")
        for skipped_text in (
            "Art. 1º Valor:− R$ 30.00 (vinte reais).",
            "Art. 1º Valor;− R$ 30,00 (vinte reais).",
            "Art. 1º Valor=+ 5% (dez por cento).",
            "Art. 1º Multa de R$ 12 a R$ 30,00 (vinte reais).",
            "Art. 1º Multa de R$ 12\na R$ 30,00 (vinte reais).",
        ):
            with self.subTest(skipped=skipped_text):
                parsed = parse_norma_text(skipped_text, norma_data=meta.data)
                self.assertEqual(parsed.numerais, [])

        for expected_text in (
            "Art. 1º Valor: R$ 30.00 (vinte reais).",
            "Art. 1º Lote 12A R$ 30,00 (vinte reais).",
        ):
            with self.subTest(expected=expected_text):
                parsed = parse_norma_text(expected_text, norma_data=meta.data)
                self.assertEqual(len(parsed.numerais), 1)
                self.assertEqual(parsed.numerais[0].numerico, 3000)
                self.assertEqual(parsed.numerais[0].por_extenso, 2000)
                achados, _ = analyze_corpus([meta], {meta.urn: parsed})
                num_achados = [
                    a for a in achados if a.categoria == "numeral_extenso_divergente"
                ]
                self.assertEqual(len(num_achados), 1)

    def test_mismatches_generate_achados_lean_and_dashboard(self) -> None:
        meta = self._meta("103")
        text = """
Ementa: Autoriza crédito de R$ 1.000,01 (mil reais).
Art. 1º A alíquota será de 0,89% (vinte centésimos por cento) e a multa de 0,05% (zero vírgula cinco por cento).
"""
        parsed = parse_norma_text(text)
        achados, summary = analyze_corpus([meta], {meta.urn: parsed})
        num_achados = [
            a for a in achados if a.categoria == "numeral_extenso_divergente"
        ]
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
            lean_code = (root / "BrLaw" / "Achados" / "Mcr.lean").read_text(
                encoding="utf-8"
            )
            self.assertIn(
                f"theorem {first.teorema} : BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere "
                f"{first.teorema}_evidencia none (.centavos .brl) 100001 100000 := by decide +kernel",
                lean_code,
            )
            self.assertIn(
                f"theorem {second.teorema} : BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere "
                f"{second.teorema}_evidencia none .centesimosPercentuais 89 20 := by decide +kernel",
                lean_code,
            )
            self.assertIn(
                f"theorem {third.teorema} : BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere "
                f"{third.teorema}_evidencia none .centesimosPercentuais 5 50 := by decide +kernel",
                lean_code,
            )

            rows = generate_site(out_dir, root / "docs" / "index.html")
            self.assertEqual(rows, len(achados))
            data_js = (root / "docs" / "assets" / "data.js").read_text(encoding="utf-8")
            self.assertIn("numeral_extenso_divergente", data_js)
            self.assertIn("Numeral por extenso", data_js)


if __name__ == "__main__":
    unittest.main()
