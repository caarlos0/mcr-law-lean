"""Unit tests for the BrLaw Python pipeline."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import tempfile
import unittest
from dataclasses import asdict
from pathlib import Path

from scripts.analyze import (
    analyze_corpus,
    write_results,
)
from scripts.gen_site import (
    generate_site,
)
from scripts.legislaturas import (
    DATE_OVERRIDES,
    OFFICIAL_LEGISLATURAS,
    OFFICIAL_PREFEITOS,
    PREFEITURA_PREFEITOS_SOURCE_URL,
    SAPL_LEGISLATURAS_CAPTURED_AT,
    SAPL_LEGISLATURAS_SOURCE_URL,
    DateOverride,
    Legislatura,
    PrefeitoMandato,
    assign_legislatura,
    backfill_legislature_mayors,
    compute_legislature_aggregates,
    parse_strict_iso_date,
    prefeitos_for_interval,
    resolve_origin_law_ids,
    validate_legislaturas,
    validate_prefeitos,
)
from scripts.parse_norma import parse_norma_text
from scripts.run_mcr import extract_corpus_texts
from scripts.sources.sapl import NormaMeta, save_catalog
from tests._fixtures import (
    _load_generated_site,
    _normalize_html_ws,
)


class TestLegislatureRankings(unittest.TestCase):
    @staticmethod
    def _meta(
        source_id: int,
        numero: str,
        ano: int,
        data: str,
        *,
        data_publicacao: str | None = None,
        urn: str | None = None,
        url_norma: str | None = None,
        tipo_sigla: str = "LO",
    ) -> NormaMeta:
        return NormaMeta(
            urn=urn
            or f"urn:lex:br;parana;marechal.candido.rondon:municipal:lei:{data or f'{ano}-01-01'};{numero}",
            source_id=source_id,
            tipo_id=1,
            tipo_sigla=tipo_sigla,
            tipo_descricao="Lei Ordinária",
            numero=numero,
            ano=ano,
            data=data,
            data_publicacao=data_publicacao,
            ementa=f"Dispõe sobre norma {numero}/{ano}.",
            url_norma=url_norma
            or f"https://sapl.marechalcandidorondon.pr.leg.br/norma/{source_id}",
            url_pdf=None,
        )

    def test_official_snapshot_validation_and_rejection_cases(self) -> None:
        self.assertEqual(len(OFFICIAL_LEGISLATURAS), 16)
        self.assertEqual(
            [leg.numero for leg in OFFICIAL_LEGISLATURAS], list(range(1, 17))
        )
        self.assertTrue(
            SAPL_LEGISLATURAS_SOURCE_URL.startswith(
                "https://sapl.marechalcandidorondon.pr.leg.br/"
            )
        )
        self.assertIsNotNone(parse_strict_iso_date(SAPL_LEGISLATURAS_CAPTURED_AT))
        self.assertIn(11292, DATE_OVERRIDES)
        validate_legislaturas(OFFICIAL_LEGISLATURAS, DATE_OVERRIDES)

        with self.assertRaises(ValueError):
            validate_legislaturas([])
        with self.assertRaises(ValueError):
            validate_legislaturas([Legislatura(0, "2021-01-01", "2024-12-31")])
        with self.assertRaises(ValueError):
            validate_legislaturas([Legislatura(True, "2021-01-01", "2024-12-31")])  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            validate_legislaturas(
                [
                    Legislatura(1, "2021-01-01", "2024-12-31"),
                    Legislatura(1, "2025-01-01", "2028-12-31"),
                ]
            )
        with self.assertRaises(ValueError):
            validate_legislaturas([Legislatura(1, "2024-12-31", "2021-01-01")])
        with self.assertRaises(ValueError):
            validate_legislaturas([Legislatura(1, "2024-02-30", "2024-12-31")])
        with self.assertRaises(ValueError):
            validate_legislaturas(
                [
                    Legislatura(1, "2021-01-01", "2024-12-31"),
                    Legislatura(2, "2024-12-31", "2028-12-31"),
                ]
            )
        with self.assertRaises(ValueError):
            validate_legislaturas(
                OFFICIAL_LEGISLATURAS,
                {
                    999: DateOverride(
                        source_id=1000,
                        norma="LO 1/2024",
                        data_catalogo="2025-01-01",
                        data_efetiva="2024-12-01",
                        motivo="mismatched key",
                        url_norma="https://example.org/norma/1000",
                    )
                },
            )

    def test_interval_boundaries_transition_days_cross_year_and_unidentified(
        self,
    ) -> None:
        boundary_cases = [
            ("1961-12-02", 1),
            ("1965-12-01", 1),
            ("1965-12-02", 2),
            ("1970-01-30", 2),
            ("1970-01-31", 3),
            ("1973-01-30", 3),
            ("1973-01-31", 4),
            ("1977-01-30", 4),
            ("1977-01-31", 5),
            ("1983-01-31", 5),
            ("1983-02-01", 6),
            ("1988-12-31", 6),
            ("1989-01-01", 7),
            ("2024-12-31", 15),
            ("2025-01-01", 16),
            ("2028-12-31", 16),
        ]
        for iso, expected_num in boundary_cases:
            leg = assign_legislatura(parse_strict_iso_date(iso))
            self.assertIsNotNone(leg, iso)
            assert leg is not None
            self.assertEqual(leg.numero, expected_num, iso)

        # Cross-year promulgation vs publication: must use catalog `data`, never `ano` or `data_publicacao`
        cross_year = self._meta(
            101,
            "5560",
            2025,
            "2024-12-30",
            data_publicacao="2025-01-04",
        )
        missing_date = self._meta(102, "5561", 2024, "", data_publicacao="2024-06-01")
        invalid_date = self._meta(
            103, "5562", 2024, "2024-02-30", data_publicacao="2024-03-01"
        )
        before_first = self._meta(
            104, "1", 1961, "1961-12-01", data_publicacao="1961-12-05"
        )
        after_last = self._meta(
            105, "9999", 2029, "2029-01-01", data_publicacao="2029-01-02"
        )

        agg = compute_legislature_aggregates(
            [cross_year, missing_date, invalid_date, before_first, after_last],
            [],
            usable_text_source_ids={101, 102},
        )
        by_num = {row["numero"]: row for row in agg["legislaturas"]}
        self.assertEqual(by_num[15]["normas_catalogo"], 1)
        self.assertEqual(by_num[15]["normas_com_texto"], 1)
        self.assertEqual(by_num[16]["normas_catalogo"], 0)
        self.assertEqual(
            agg["periodo_nao_identificado"]["rotulo"], "Período não identificado"
        )
        self.assertEqual(agg["periodo_nao_identificado"]["normas_catalogo"], 4)
        self.assertEqual(agg["periodo_nao_identificado"]["normas_com_texto"], 1)
        self.assertEqual(agg["reconciliacao"]["normas_catalogo_total"], 5)
        self.assertEqual(agg["reconciliacao"]["normas_com_texto_total"], 2)

    def test_override_11292_provenance_and_mcr00069_unchanged(self) -> None:
        lo_5553 = self._meta(
            11292,
            "5553",
            2024,
            "2025-01-18",
            data_publicacao="2024-12-20",
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2025-01-18;5553",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/11292",
        )
        lo_2025 = self._meta(
            11300, "5600", 2025, "2025-06-10", data_publicacao="2025-06-11"
        )

        achados, summary = analyze_corpus(
            [lo_5553, lo_2025],
            {
                lo_5553.urn: parse_norma_text(
                    "Art. 1º Fica autorizado.\n", norma_data=lo_5553.data
                )
            },
            usable_text_source_ids={11292},
        )

        # Existing publicacao_anterior_sancao finding remains unchanged
        pub_ant = [a for a in achados if a.categoria == "publicacao_anterior_sancao"]
        self.assertEqual(len(pub_ant), 1)
        self.assertEqual(pub_ant[0].payload["data_sancao"], 20250118)
        self.assertEqual(pub_ant[0].payload["data_publicacao"], 20241220)

        leg_agg = summary["achados_por_legislatura"]
        self.assertEqual(leg_agg["versao"], 1)
        self.assertEqual(len(leg_agg["overrides_aplicados"]), 1)
        ov = leg_agg["overrides_aplicados"][0]
        self.assertEqual(ov["source_id"], 11292)
        self.assertEqual(ov["norma"], "LO 5553/2024")
        self.assertEqual(ov["data_catalogo"], "2025-01-18")
        self.assertEqual(ov["data_efetiva"], "2024-12-18")
        self.assertIn("MCR-00069", ov["motivo"])

        by_num = {row["numero"]: row for row in leg_agg["legislaturas"]}
        # Assigned to 15th legislature (2021-2024), not 16th
        self.assertEqual(by_num[15]["normas_catalogo"], 1)
        self.assertEqual(by_num[15]["normas_com_texto"], 1)
        self.assertEqual(by_num[15]["normas_afetadas"], 1)
        self.assertEqual(by_num[15]["achados"], 1)
        self.assertEqual(by_num[15]["achados_por_100_normas"], 100.0)
        self.assertFalse(by_num[15]["em_andamento"])

        # 16th legislature is partial current term as of dados_ate=2025-06-10
        self.assertEqual(leg_agg["dados_ate"], "2025-06-10")
        self.assertEqual(by_num[16]["normas_catalogo"], 1)
        self.assertEqual(by_num[16]["achados"], 0)
        self.assertTrue(by_num[16]["em_andamento"])

    def test_duplicate_urns_multiple_findings_zero_denominators_and_reconciliation(
        self,
    ) -> None:
        dup_urn = (
            "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2022-05-10;400"
        )
        amb_urn = (
            "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2023-05-10;401"
        )
        n_dup_a = self._meta(
            2001,
            "400",
            2022,
            "2022-05-10",
            urn=dup_urn,
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/2001",
        )
        n_dup_b = self._meta(
            2002,
            "400",
            2022,
            "2022-05-10",
            urn=dup_urn,
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/2002",
        )
        n_amb_a = self._meta(
            2003,
            "401",
            2023,
            "2023-05-10",
            urn=amb_urn,
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/2000",
        )
        n_amb_b = self._meta(
            2004,
            "401",
            2023,
            "2023-05-10",
            urn=amb_urn,
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/2000",
        )
        n_term16 = self._meta(2005, "500", 2026, "2026-03-10")
        n_unid = self._meta(2006, "501", 2022, "")
        catalog = [n_dup_a, n_dup_b, n_amb_a, n_amb_b, n_term16, n_unid]

        # Two mixed findings on n_dup_b (resolved via exact url_origem tiebreak),
        # one finding on unidentified-date norm n_unid,
        # one finding on ambiguous URN (unlinked, never double-counted),
        # and target urn_alvo/url_alvo pointing to n_term16 must NOT be joined.
        achados = [
            {
                "id": "MCR-00001",
                "categoria": "publicacao_anterior_sancao",
                "grau": "certo",
                "urn_origem": dup_urn,
                "url_origem": n_dup_b.url_norma,
                "urn_alvo": n_term16.urn,
                "url_alvo": n_term16.url_norma,
            },
            {
                "id": "MCR-00002",
                "categoria": "clausula_revogacao_generica",
                "grau": "provavel",
                "urn_origem": dup_urn,
                "url_origem": n_dup_b.url_norma,
                "urn_alvo": n_term16.urn,
                "url_alvo": n_term16.url_norma,
            },
            {
                "id": "MCR-00003",
                "categoria": "numeracao_duplicada",
                "grau": "certo",
                "urn_origem": n_unid.urn,
                "url_origem": n_unid.url_norma,
                "urn_alvo": n_term16.urn,
                "url_alvo": n_term16.url_norma,
            },
            {
                "id": "MCR-00004",
                "categoria": "remissao_norma_revogada",
                "grau": "certo",
                "urn_origem": amb_urn,
                "url_origem": n_amb_a.url_norma,
                "urn_alvo": n_term16.urn,
                "url_alvo": n_term16.url_norma,
            },
        ]

        # Shared resolver handles both NormaMeta and dict catalog inputs
        catalog_dicts = [asdict(m) for m in catalog]
        self.assertEqual(
            resolve_origin_law_ids(achados, catalog), [2002, 2002, 2006, None]
        )
        self.assertEqual(
            resolve_origin_law_ids(achados, catalog_dicts), [2002, 2002, 2006, None]
        )

        # Only source_id 2002 and 2005 have usable analysis text (not 2001 despite same URN)
        agg = compute_legislature_aggregates(
            catalog,
            achados,
            usable_text_source_ids={2002, 2005},
        )
        by_num = {row["numero"]: row for row in agg["legislaturas"]}
        self.assertEqual(by_num[15]["normas_catalogo"], 4)
        self.assertEqual(by_num[15]["normas_com_texto"], 1)
        self.assertEqual(by_num[15]["normas_afetadas"], 1)
        self.assertEqual(by_num[15]["achados"], 2)
        self.assertEqual(by_num[15]["achados_por_100_normas"], 50.0)
        self.assertEqual(
            by_num[15]["por_categoria"],
            {
                "clausula_revogacao_generica": 1,
                "publicacao_anterior_sancao": 1,
            },
        )
        self.assertEqual(by_num[15]["por_grau"], {"certo": 1, "provavel": 1})

        # Unidentified period carries its own category and certainty breakdowns
        unid_bucket = agg["periodo_nao_identificado"]
        self.assertEqual(unid_bucket["normas_catalogo"], 1)
        self.assertEqual(unid_bucket["achados"], 1)
        self.assertEqual(unid_bucket["por_categoria"], {"numeracao_duplicada": 1})
        self.assertEqual(unid_bucket["por_grau"], {"certo": 1})

        # Every bucket's category and certainty maps sum to its achados count
        for bucket_row in [*agg["legislaturas"], unid_bucket]:
            self.assertEqual(
                sum(bucket_row["por_categoria"].values()), bucket_row["achados"]
            )
            self.assertEqual(
                sum(bucket_row["por_grau"].values()), bucket_row["achados"]
            )

        # Target norm n_term16 was never credited with origin findings
        self.assertEqual(by_num[16]["normas_catalogo"], 1)
        self.assertEqual(by_num[16]["normas_com_texto"], 1)
        self.assertEqual(by_num[16]["normas_afetadas"], 0)
        self.assertEqual(by_num[16]["achados"], 0)
        self.assertEqual(by_num[16]["achados_por_100_normas"], 0.0)
        self.assertEqual(by_num[16]["por_categoria"], {})
        self.assertEqual(by_num[16]["por_grau"], {})
        self.assertTrue(by_num[16]["em_andamento"])

        # Zero denominator legislature has rate=None
        self.assertEqual(by_num[1]["normas_catalogo"], 0)
        self.assertIsNone(by_num[1]["achados_por_100_normas"])

        # Exact reconciliation totals
        rec = agg["reconciliacao"]
        self.assertEqual(rec["normas_catalogo_total"], 6)
        self.assertEqual(rec["normas_com_texto_total"], 2)
        self.assertEqual(rec["normas_afetadas_total"], 2)
        self.assertEqual(rec["achados_total"], 4)
        self.assertEqual(rec["achados_nao_vinculados"], 1)
        self.assertEqual(
            sum(r["normas_catalogo"] for r in agg["legislaturas"])
            + agg["periodo_nao_identificado"]["normas_catalogo"],
            rec["normas_catalogo_total"],
        )
        self.assertEqual(
            sum(r["achados"] for r in agg["legislaturas"])
            + agg["periodo_nao_identificado"]["achados"]
            + rec["achados_nao_vinculados"],
            rec["achados_total"],
        )

    def test_mayor_intervals_split_legislatures_dedup_and_backfill(self) -> None:
        self.assertTrue(
            PREFEITURA_PREFEITOS_SOURCE_URL.startswith("https://www.mcr.pr.gov.br/")
        )
        validate_prefeitos(OFFICIAL_PREFEITOS)
        with self.assertRaises(ValueError):
            validate_prefeitos([])
        with self.assertRaises(ValueError):
            validate_prefeitos(
                [
                    PrefeitoMandato(
                        "", "2021-01-01", "2024-12-31", "eleito", ("prefeitura",)
                    )
                ]
            )
        with self.assertRaises(ValueError):
            validate_prefeitos(
                [
                    PrefeitoMandato(
                        "A", "2024-12-31", "2021-01-01", "eleito", ("prefeitura",)
                    )
                ]
            )
        with self.assertRaises(ValueError):
            validate_prefeitos(
                [
                    PrefeitoMandato(
                        "A", "2024-02-30", "2024-12-31", "eleito", ("prefeitura",)
                    )
                ]
            )
        with self.assertRaises(ValueError):
            validate_prefeitos(
                [PrefeitoMandato("A", "2021-01-01", "2024-12-31", "eleito", ())]
            )
        with self.assertRaises(ValueError):
            validate_prefeitos(
                [
                    PrefeitoMandato(
                        "A", "2021-01-01", "2024-12-31", "eleito", ("prefeitura",)
                    ),
                    PrefeitoMandato(
                        "B", "2024-12-31", "2028-12-31", "eleito", ("prefeitura",)
                    ),
                ]
            )

        expected_by_leg = {
            1: ["Arlindo Alberto Lamb"],
            2: ["Werner Wanderer"],
            3: ["Werner Wanderer", "Dealmo Selmiro Poersch", "Almiro Bauermann"],
            4: ["Almiro Bauermann"],
            5: ["Almiro Bauermann", "Verno Scherer"],
            6: ["Verno Scherer", "Dieter Leonhard Seyboth", "Ilmar Priesnitz"],
            7: ["Dieter Leonhard Seyboth"],
            8: ["Ademir Bier"],
            9: ["Aríston Limberger"],
            10: ["Edson Wasem"],
            11: ["Edson Wasem"],
            12: ["Moacir Froehlich"],
            13: ["Moacir Froehlich"],
            14: ["Marcio Rauber"],
            15: ["Marcio Rauber"],
            16: ["Adriano Backes"],
        }
        for leg in OFFICIAL_LEGISLATURAS:
            self.assertEqual(
                prefeitos_for_interval(leg.data_inicio, leg.data_fim),
                expected_by_leg[leg.numero],
                f"legislature {leg.numero}",
            )

        # Consecutive same-person statuses (Verno Scherer interino + nomeado) deduplicate cleanly
        self.assertEqual(
            prefeitos_for_interval("1978-04-17", "1983-01-31"),
            ["Verno Scherer"],
        )

        agg = compute_legislature_aggregates([], [])
        self.assertEqual(agg["fonte_prefeitos"]["url"], PREFEITURA_PREFEITOS_SOURCE_URL)
        by_num = {row["numero"]: row for row in agg["legislaturas"]}
        for num, expected_names in expected_by_leg.items():
            self.assertEqual(by_num[num]["prefeitos"], expected_names)

        # Backfill older persisted summary without prefeitos/fonte_prefeitos; counts stay untouched
        old_persisted = {
            "versao": 1,
            "fonte": agg["fonte"],
            "dados_ate": "2025-06-01",
            "legislaturas": [
                {
                    "numero": 15,
                    "rotulo": "15ª Legislatura",
                    "data_inicio": "2021-01-01",
                    "data_fim": "2024-12-31",
                    "achados": 77,
                    "normas_catalogo": 100,
                },
                {
                    "numero": 3,
                    "rotulo": "3ª Legislatura",
                    "data_inicio": "1970-01-31",
                    "data_fim": "1973-01-30",
                    "achados": 12,
                    "normas_catalogo": 20,
                },
                {
                    "numero": 15,
                    "rotulo": "15ª Legislatura (custom dates)",
                    "data_inicio": "2021-02-01",
                    "data_fim": "2024-12-31",
                    "achados": 5,
                    "normas_catalogo": 5,
                },
            ],
        }
        backfilled = backfill_legislature_mayors(old_persisted)
        self.assertEqual(
            backfilled["fonte_prefeitos"]["url"], PREFEITURA_PREFEITOS_SOURCE_URL
        )
        self.assertEqual(backfilled["legislaturas"][0]["prefeitos"], ["Marcio Rauber"])
        self.assertEqual(backfilled["legislaturas"][0]["achados"], 77)
        self.assertEqual(
            backfilled["legislaturas"][1]["prefeitos"],
            ["Werner Wanderer", "Dealmo Selmiro Poersch", "Almiro Bauermann"],
        )
        self.assertEqual(backfilled["legislaturas"][1]["achados"], 12)
        self.assertNotIn("prefeitos", backfilled["legislaturas"][2])
        # Original dict was not mutated
        self.assertNotIn("prefeitos", old_persisted["legislaturas"][0])

    def test_dashboard_legislature_panel_rendering_a11y_mobile_and_legacy_resumo(
        self,
    ) -> None:
        # Build fixture spanning 5 terms with distinct denominators and ties + 1 unidentified norm
        n12 = self._meta(301, "100", 2010, "2010-05-01")
        n13a = self._meta(302, "200", 2014, "2014-05-01")
        n13b = self._meta(310, "201", 2015, "2015-05-01")
        n14 = self._meta(303, "300", 2018, "2018-05-01")
        n15a = self._meta(304, "400", 2022, "2022-05-01")
        n15b = self._meta(307, "401", 2022, "2022-06-01")
        n15c = self._meta(308, "402", 2023, "2023-06-01")
        n15d = self._meta(309, "403", 2024, "2024-06-01")
        n16 = self._meta(305, "500", 2026, "2026-02-15")
        n_unid = self._meta(306, "600", 2020, "")
        catalog = [n12, n13a, n13b, n14, n15a, n15b, n15c, n15d, n16, n_unid]

        # Term 15: 2 findings / 4 norms (50.0)
        # Term 16: 1 finding / 1 norm (100.0, partial)
        # Term 14: 1 finding / 1 norm (100.0)
        # Term 13: 1 finding / 2 norms (50.0)
        # Term 12: 0 findings / 1 norm (0.0)
        # Terms 1..11: 0 findings / 0 norms (null rate)
        texts = {
            n15a.urn: "Art. 1º Texto A.\nArt. 1º Texto B.\n",
            n15b.urn: "Art. 1º Texto A.\nArt. 1º Texto B.\n",
            n15c.urn: "Art. 1º Texto normal.\n",
            n15d.urn: "Art. 1º Texto normal.\n",
            n14.urn: "Art. 1º Texto.\nArt. 1º Repetido.\n",
            n13a.urn: "Art. 1º Texto.\nArt. 1º Repetido.\n",
            n13b.urn: "Art. 1º Texto normal.\n",
            n16.urn: "Art. 1º Texto.\nArt. 1º Repetido.\n",
            n12.urn: "Art. 1º Texto normal.\n",
        }
        parsed_by_urn = {
            meta.urn: parse_norma_text(texts[meta.urn], norma_data=meta.data)
            for meta in catalog
            if meta.urn in texts
        }
        usable_sids = {meta.source_id for meta in catalog if meta.urn in texts}
        achados, summary = analyze_corpus(
            catalog,
            parsed_by_urn,
            usable_text_source_ids=usable_sids,
        )

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "resultados"
            docs_dir = root / "docs"
            write_results(achados, summary, out_dir)
            generate_site(out_dir, docs_dir / "index.html")
            site = _load_generated_site(docs_dir / "index.html")
            html = site["html"]
            styles_css = site["styles_css"]

            # Persisted in resumo.json
            persisted_resumo = json.loads(
                (out_dir / "resumo.json").read_text(encoding="utf-8")
            )
            self.assertIn("achados_por_legislatura", persisted_resumo)
            by_num = {
                row["numero"]: row
                for row in persisted_resumo["achados_por_legislatura"]["legislaturas"]
            }
            self.assertEqual(
                (
                    by_num[15]["achados"],
                    by_num[15]["normas_catalogo"],
                    by_num[15]["achados_por_100_normas"],
                ),
                (2, 4, 50.0),
            )
            self.assertEqual(
                (
                    by_num[16]["achados"],
                    by_num[16]["normas_catalogo"],
                    by_num[16]["achados_por_100_normas"],
                ),
                (1, 1, 100.0),
            )
            self.assertEqual(
                (
                    by_num[14]["achados"],
                    by_num[14]["normas_catalogo"],
                    by_num[14]["achados_por_100_normas"],
                ),
                (1, 1, 100.0),
            )
            self.assertEqual(
                (
                    by_num[13]["achados"],
                    by_num[13]["normas_catalogo"],
                    by_num[13]["achados_por_100_normas"],
                ),
                (1, 2, 50.0),
            )

            # Audit panel placement: after .charts-grid inside #view-audit; 4-tab nav
            html_norm = _normalize_html_ws(html)
            charts_idx = html_norm.index('<section class="charts-grid">')
            leg_idx = html_norm.index('<section class="panel" id="legislature-panel"')
            findings_idx = html_norm.index(
                '<section class="panel" id="audit-findings-panel">'
            )
            self.assertLess(charts_idx, leg_idx)
            self.assertLess(leg_idx, findings_idx)
            self.assertEqual(len(re.findall(r'class="nav-link(?:\s|")', html)), 4)

            # Home panel placement: between #home-stats and #home-about
            home_stats_idx = html.index('id="home-stats"')
            home_leg_idx = html.index('id="home-legislature-panel"')
            home_about_idx = html.index('id="home-about"')
            self.assertLess(home_stats_idx, home_leg_idx)
            self.assertLess(home_leg_idx, home_about_idx)

            home_section_match = re.search(
                r'<main class="content" id="view-home">(.*?)</main>',
                html,
                re.S,
            )
            self.assertIsNotNone(home_section_match)
            home_section_html = home_section_match.group(1)

            # Copy, a11y, mobile CSS, flat hairline style (no box-shadow), no arrow glyphs in links
            self.assertIn(
                "Achados da auditoria agrupados pela data da norma. Os números não indicam autoria nem responsabilidade. Uma mesma norma pode ter múltiplos achados. “Com texto extraído” mostra quantas normas do catálogo têm texto que o sistema conseguiu extrair para a auditoria. Normas sem PDF disponível ou com PDF ilegível ficam fora dessa contagem.",
                html_norm,
            )
            self.assertNotIn("Achados / 100 normas", html)
            self.assertNotIn("Texto útil", html)
            self.assertNotIn("formatRatePer100", html)
            self.assertNotIn("Achados por 100 normas", home_section_html)
            self.assertNotIn("home-legislature-metric-total", home_section_html)
            self.assertNotIn("home-legislature-metric-rate", home_section_html)
            self.assertIn('id="home-legislature-chart"', home_section_html)
            self.assertIn('id="legislature-chart"', html)
            self.assertNotIn('id="legislature-toggle"', html)
            self.assertNotIn('class="legislature-table"', html)
            self.assertIn(".legislature-chart", styles_css)
            self.assertIn(".legislature-bar-link", styles_css)
            self.assertIn(".legislature-bar-meta", styles_css)
            self.assertRegex(
                styles_css,
                r"#legislature-panel\[hidden\],\s*#home-legislature-panel\[hidden\]\s*\{\s*display:\s*none;\s*\}",
            )
            self.assertNotIn("box-shadow", styles_css)
            self.assertIn(
                'target="_blank" rel="noopener noreferrer">SAPL (legislaturas oficiais)</a>',
                site["app_js"],
            )
            self.assertIn(
                'target="_blank" rel="noopener noreferrer">Prefeitura (galeria de prefeitos)</a>',
                site["app_js"],
            )
            self.assertNotIn("SAPL (legislaturas oficiais) ↗", site["app_js"])
            self.assertNotIn("Prefeitura (galeria de prefeitos) ↗", site["app_js"])
            self.assertRegex(
                html_norm,
                r'id="home-legislature-audit-link" href="\./auditoria">\s*Ver detalhes na auditoria\s*</a>',
            )

            # Legacy resumo.json without achados_por_legislatura and WITHOUT catalog stays hidden
            legacy_out = root / "resultados_legacy"
            legacy_out.mkdir(parents=True)
            (legacy_out / "achados.json").write_text(
                (out_dir / "achados.json").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            legacy_resumo = dict(persisted_resumo)
            legacy_resumo.pop("achados_por_legislatura", None)
            (legacy_out / "resumo.json").write_text(
                json.dumps(legacy_resumo), encoding="utf-8"
            )
            legacy_html_path = root / "docs_legacy" / "index.html"
            generate_site(legacy_out, legacy_html_path)
            legacy_embedded = _load_generated_site(legacy_html_path)["payload"]
            self.assertNotIn("achados_por_legislatura", legacy_embedded["resumo"])

            # Legacy resumo.json without achados_por_legislatura WITH catalog computes exact parity
            fallback_data_dir = root / "data_fallback"
            (fallback_data_dir / "txt").mkdir(parents=True)
            catalog_json = [
                {
                    "source_id": m.source_id,
                    "tipo_sigla": m.tipo_sigla,
                    "tipo_descricao": m.tipo_descricao,
                    "numero": m.numero,
                    "ano": m.ano,
                    "data": m.data,
                    "data_publicacao": m.data_publicacao,
                    "ementa": m.ementa,
                    "urn": m.urn,
                    "url_norma": m.url_norma,
                    "url_pdf": m.url_pdf,
                }
                for m in catalog
            ]
            (fallback_data_dir / "catalog.json").write_text(
                json.dumps(catalog_json), encoding="utf-8"
            )
            for m in catalog:
                if m.urn in texts:
                    (fallback_data_dir / "txt" / f"{m.source_id}.txt").write_text(
                        texts[m.urn], encoding="utf-8"
                    )
            fallback_html_path = root / "docs_fallback" / "index.html"
            generate_site(legacy_out, fallback_html_path, data_dir=fallback_data_dir)
            fallback_embedded = _load_generated_site(fallback_html_path)["payload"]
            self.assertEqual(
                fallback_embedded["resumo"].get("achados_por_legislatura"),
                persisted_resumo["achados_por_legislatura"],
            )

            # Persisted achados_por_legislatura takes precedence over conflicting catalog
            conflict_data_dir = root / "data_conflict"
            conflict_data_dir.mkdir(parents=True)
            conflict_norm = self._meta(999, "1", 1962, "1962-05-01")
            (conflict_data_dir / "catalog.json").write_text(
                json.dumps(
                    [
                        {
                            "source_id": conflict_norm.source_id,
                            "tipo_sigla": conflict_norm.tipo_sigla,
                            "tipo_descricao": conflict_norm.tipo_descricao,
                            "numero": conflict_norm.numero,
                            "ano": conflict_norm.ano,
                            "data": conflict_norm.data,
                            "data_publicacao": conflict_norm.data_publicacao,
                            "ementa": conflict_norm.ementa,
                            "urn": conflict_norm.urn,
                            "url_norma": conflict_norm.url_norma,
                            "url_pdf": conflict_norm.url_pdf,
                        }
                    ]
                ),
                encoding="utf-8",
            )
            conflict_html_path = root / "docs_conflict" / "index.html"
            generate_site(out_dir, conflict_html_path, data_dir=conflict_data_dir)
            conflict_embedded = _load_generated_site(conflict_html_path)["payload"]
            self.assertEqual(
                conflict_embedded["resumo"].get("achados_por_legislatura"),
                persisted_resumo["achados_por_legislatura"],
            )

            # Old persisted resumo.json lacking prefeitos/fonte_prefeitos backfills mayors while persisted counts win
            old_persisted_out = root / "resultados_old_persisted"
            old_persisted_out.mkdir(parents=True)
            (old_persisted_out / "achados.json").write_text(
                (out_dir / "achados.json").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            old_persisted_resumo = json.loads(
                (out_dir / "resumo.json").read_text(encoding="utf-8")
            )
            old_leg = old_persisted_resumo["achados_por_legislatura"]
            old_leg.pop("fonte_prefeitos", None)
            for row in old_leg["legislaturas"]:
                row.pop("prefeitos", None)
                if row["numero"] == 3:
                    row["achados"] = 99
            (old_persisted_out / "resumo.json").write_text(
                json.dumps(old_persisted_resumo), encoding="utf-8"
            )
            old_persisted_html_path = root / "docs_old_persisted" / "index.html"
            generate_site(
                old_persisted_out, old_persisted_html_path, data_dir=conflict_data_dir
            )
            old_persisted_embedded = _load_generated_site(old_persisted_html_path)[
                "payload"
            ]
            old_embedded_leg = old_persisted_embedded["resumo"][
                "achados_por_legislatura"
            ]
            self.assertEqual(
                old_embedded_leg["fonte_prefeitos"]["url"],
                PREFEITURA_PREFEITOS_SOURCE_URL,
            )
            old_by_num = {r["numero"]: r for r in old_embedded_leg["legislaturas"]}
            self.assertEqual(old_by_num[3]["achados"], 99)
            self.assertEqual(
                old_by_num[3]["prefeitos"],
                ["Werner Wanderer", "Dealmo Selmiro Poersch", "Almiro Bauermann"],
            )
            self.assertEqual(old_by_num[15]["achados"], 2)
            self.assertEqual(old_by_num[15]["prefeitos"], ["Marcio Rauber"])

            # All-zero findings fixture to verify zero-width proportional bars
            zero_out = root / "resultados_zero"
            zero_out.mkdir(parents=True)
            (zero_out / "achados.json").write_text("[]", encoding="utf-8")
            zero_resumo = json.loads(
                (out_dir / "resumo.json").read_text(encoding="utf-8")
            )
            zero_resumo["total_achados"] = 0
            for row in zero_resumo["achados_por_legislatura"]["legislaturas"]:
                row["achados"] = 0
                row["achados_por_100_normas"] = (
                    0.0 if row["normas_catalogo"] > 0 else None
                )
            (zero_out / "resumo.json").write_text(
                json.dumps(zero_resumo), encoding="utf-8"
            )
            zero_html_path = root / "docs_zero" / "index.html"
            generate_site(zero_out, zero_html_path)

            node = shutil.which("node")
            if node:
                probe = root / "probe_legislatures.mjs"
                probe.write_text(
                    f"""
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";

function runDashboard(htmlPath) {{
  const html = fs.readFileSync(htmlPath, "utf8");
  const baseDir = path.dirname(htmlPath);
  const assetsMatch = html.match(/<script id="site-assets" type="application\\/json">([\\s\\S]*?)<\\/script>/);
  assert.ok(assetsMatch, "missing site-assets script");
  const dataSrcMatch = html.match(/<script src="([^"]*assets\\/data\\.js[^"]*)"><\\/script>/);
  const appSrcMatch = html.match(/<script src="([^"]*assets\\/app\\.js[^"]*)"><\\/script>/);
  assert.ok(dataSrcMatch, "missing data.js script");
  assert.ok(appSrcMatch, "missing app.js script");
  const dataJs = fs.readFileSync(path.join(baseDir, dataSrcMatch[1].split("?")[0]), "utf8");
  const appJs = fs.readFileSync(path.join(baseDir, appSrcMatch[1].split("?")[0]), "utf8");
  const elements = new Map();
  function getEl(id) {{
    if (!elements.has(id)) {{
      const listeners = {{}};
      const attrs = {{}};
      elements.set(id, {{
        id,
        hidden: id === "legislature-panel" || id === "home-legislature-panel" || id === "legislature-toggle",
        innerHTML: "",
        textContent: "",
        value: "",
        disabled: false,
        style: {{}},
        dataset: {{}},
        classList: {{ toggle() {{}}, add() {{}}, remove() {{}} }},
        setAttribute(k, v) {{ attrs[k] = String(v); }},
        getAttribute(k) {{ return attrs[k]; }},
        removeAttribute(k) {{ delete attrs[k]; }},
        addEventListener(ev, fn) {{ (listeners[ev] ||= []).push(fn); }},
        click() {{ (listeners.click || []).forEach(fn => fn()); }},
        querySelectorAll() {{ return []; }},
        querySelector() {{ return null; }},
        getBoundingClientRect() {{ return {{ width: 640, height: 220 }}; }},
      }});
    }}
    return elements.get(id);
  }}
  const sandbox = {{
    console,
    URLSearchParams,
    document: {{
      getElementById(id) {{
        if (id === "site-assets") return {{ textContent: assetsMatch[1] }};
        return getEl(id);
      }},
      querySelectorAll() {{ return []; }},
      querySelector() {{ return null; }},
      addEventListener() {{}},
      body: {{ classList: {{ toggle() {{}}, add() {{}}, remove() {{}} }} }},
    }},
    window: {{
      addEventListener() {{}},
      innerWidth: 360,
      matchMedia() {{ return {{ matches: false }}; }},
    }},
    location: {{ hash: "#auditoria" }},
    history: {{ replaceState() {{}} }},
    requestAnimationFrame(fn) {{ fn(); }},
    setTimeout,
    clearTimeout,
  }};
  const ctx = vm.createContext(sandbox);
  vm.runInContext(dataJs, ctx);
  vm.runInContext(appJs, ctx);
  return {{ getEl, html }};
}}

const full = runDashboard({json.dumps(str(docs_dir / "index.html"))});
const panel = full.getEl("legislature-panel");
const auditChart = full.getEl("legislature-chart");
const source = full.getEl("legislature-source");

assert.equal(panel.hidden, false);
assert.equal(full.getEl("legislature-meta").textContent, "16 legislaturas + período não identificado");
assert.ok(!full.getEl("legislature-meta").textContent.includes("Dados até"));

// Audit renders all 16 legislatures in reverse chronological order (16 -> 1) plus unidentified bucket last (17 items total)
const auditItems = [...auditChart.innerHTML.matchAll(/<li class="legislature-bar-item[^"]*">([\\s\\S]*?)<\\/li>/g)].map(m => m[1]);
assert.equal(auditItems.length, 17, auditChart.innerHTML);
// No-catalog fixture cannot reconcile row membership, so bars keep persisted aggregates visible without drill-down links
assert.equal(full.getEl("audit-leg-field").hidden, true);
// First bar: 16th legislature (2025-2028, Adriano Backes, Em andamento, count 1, 50.00% width, non-link without catalog)
assert.ok(!auditItems[0].includes("href="), auditItems[0]);
assert.ok(auditItems[0].includes("2025-2028"), auditItems[0]);
assert.ok(auditItems[0].includes("Adriano Backes"), auditItems[0]);
assert.ok(auditItems[0].includes("Em andamento"), auditItems[0]);
assert.ok(auditItems[0].includes('<span class="legislature-bar-count">1</span>'), auditItems[0]);
assert.ok(auditItems[0].includes('style="width:50.00%"'), auditItems[0]);
assert.ok(auditItems[0].includes("Com texto extraído: 1 / 1 (100,0%)"), auditItems[0]);
// Second bar: 15th legislature (2021-2024, Marcio Rauber, count 2, 100.00% width, non-link without catalog)
assert.ok(!auditItems[1].includes("href="), auditItems[1]);
assert.ok(auditItems[1].includes("2021-2024"), auditItems[1]);
assert.ok(auditItems[1].includes("Marcio Rauber"), auditItems[1]);
assert.ok(auditItems[1].includes('<span class="legislature-bar-count">2</span>'), auditItems[1]);
assert.ok(auditItems[1].includes('style="width:100.00%"'), auditItems[1]);
assert.ok(auditItems[1].includes("Com texto extraído: 4 / 4 (100,0%)"), auditItems[1]);
// Third bar: 14th legislature (2017-2020, Marcio Rauber, count 1, non-link without catalog)
assert.ok(!auditItems[2].includes("href="), auditItems[2]);
assert.ok(auditItems[2].includes("2017-2020"), auditItems[2]);
// Last identified bar (index 15): 1st legislature (1961-1965), 0 findings -> non-link
assert.ok(auditItems[15].includes("1961-1965"), auditItems[15]);
assert.ok(!auditItems[15].includes("href="), auditItems[15]);
// Final bar (index 16): Período não identificado -> non-link, no mayor
assert.ok(auditItems[16].includes("Período não identificado"), auditItems[16]);
assert.ok(!auditItems[16].includes("href="), auditItems[16]);
assert.ok(!auditItems[16].includes('class="legislature-bar-mayor"'), auditItems[16]);
assert.ok(!source.innerHTML.includes("↗"));
assert.ok(!source.innerHTML.includes("→"));

// Home top 3 horizontal bar chart strictly by absolute achados desc, tiebreak numero desc:
// 15 (2021-2024, Marcio Rauber, 2), 16 (2025-2028, Adriano Backes, 1, Em andamento), 14 (2017-2020, Marcio Rauber, 1)
const homePanel = full.getEl("home-legislature-panel");
const homeChart = full.getEl("home-legislature-chart");
const homeMeta = full.getEl("home-legislature-meta");
const homeSource = full.getEl("home-legislature-source");

assert.equal(homePanel.hidden, false);
const barItems = [...homeChart.innerHTML.matchAll(/<li class="legislature-bar-item">([\\s\\S]*?)<\\/li>/g)].map(m => m[1]);
assert.equal(barItems.length, 3, homeChart.innerHTML);

// Bar 1: 15th legislature (2021-2024, Marcio Rauber, count 2, 100.00% width)
assert.ok(barItems[0].includes("2021-2024"), barItems[0]);
assert.ok(barItems[0].includes("Marcio Rauber"), barItems[0]);
assert.ok(barItems[0].includes('<span class="legislature-bar-count">2</span>'), barItems[0]);
assert.ok(barItems[0].includes('aria-hidden="true"'), barItems[0]);
assert.ok(barItems[0].includes('style="width:100.00%"'), barItems[0]);

// Bar 2: 16th legislature (2025-2028, Adriano Backes, Em andamento, count 1, 50.00% width)
assert.ok(barItems[1].includes("2025-2028"), barItems[1]);
assert.ok(barItems[1].includes("Adriano Backes"), barItems[1]);
assert.ok(barItems[1].includes("Em andamento"), barItems[1]);
assert.ok(barItems[1].includes('<span class="legislature-bar-count">1</span>'), barItems[1]);
assert.ok(barItems[1].includes('style="width:50.00%"'), barItems[1]);

// Bar 3: 14th legislature (2017-2020, Marcio Rauber, count 1, 50.00% width)
assert.ok(barItems[2].includes("2017-2020"), barItems[2]);
assert.ok(barItems[2].includes("Marcio Rauber"), barItems[2]);
assert.ok(barItems[2].includes('<span class="legislature-bar-count">1</span>'), barItems[2]);
assert.ok(barItems[2].includes('style="width:50.00%"'), barItems[2]);

assert.ok(!homeChart.innerHTML.includes("Período não identificado"));
assert.equal(homeMeta.textContent, "Top 3 de 16 legislaturas");
assert.ok(!homeMeta.textContent.includes("Dados até"));
assert.ok(homeSource.innerHTML.includes("Dados até"));
assert.ok(source.innerHTML.includes("Dados até"));
assert.ok(homeSource.innerHTML.includes('target="_blank" rel="noopener noreferrer">SAPL (legislaturas oficiais)</a>'));
assert.ok(homeSource.innerHTML.includes('target="_blank" rel="noopener noreferrer">Prefeitura (galeria de prefeitos)</a>'));
assert.ok(!homeSource.innerHTML.includes("↗"));
assert.ok(!homeSource.innerHTML.includes("→"));
assert.ok(!full.html.includes('id="home-legislature-metric-total"'));
assert.ok(!full.html.includes('id="home-legislature-metric-rate"'));

// All-zero fixture renders 0% width bars without NaN or division errors
const zero = runDashboard({json.dumps(str(zero_html_path))});
const zeroChart = zero.getEl("home-legislature-chart");
const zeroItems = [...zeroChart.innerHTML.matchAll(/<li class="legislature-bar-item">([\\s\\S]*?)<\\/li>/g)].map(m => m[1]);
assert.equal(zeroItems.length, 3);
for (const itemHtml of zeroItems) {{
  assert.ok(itemHtml.includes('style="width:0%"'), itemHtml);
  assert.ok(itemHtml.includes('<span class="legislature-bar-count">0</span>'), itemHtml);
}}

// Old persisted resumo without prefeitos backfills split mayor names and preserves persisted counts
const oldPersisted = runDashboard({json.dumps(str(old_persisted_html_path))});
const oldChart = oldPersisted.getEl("home-legislature-chart");
const oldItems = [...oldChart.innerHTML.matchAll(/<li class="legislature-bar-item">([\\s\\S]*?)<\\/li>/g)].map(m => m[1]);
assert.equal(oldItems.length, 3);
assert.ok(oldItems[0].includes("1970-1973"), oldItems[0]);
assert.ok(oldItems[0].includes("Werner Wanderer, Dealmo Selmiro Poersch, Almiro Bauermann"), oldItems[0]);
assert.ok(oldItems[0].includes('<span class="legislature-bar-count">99</span>'), oldItems[0]);
const oldAuditItems = [...oldPersisted.getEl("legislature-chart").innerHTML.matchAll(/<li class="legislature-bar-item[^"]*">([\\s\\S]*?)<\\/li>/g)].map(m => m[1]);
assert.equal(oldAuditItems.length, 17);
// 3rd legislature is at index 13 in reverse chronological order (16..1)
assert.ok(oldAuditItems[13].includes("1970-1973"), oldAuditItems[13]);
assert.ok(oldAuditItems[13].includes("Werner Wanderer, Dealmo Selmiro Poersch, Almiro Bauermann"), oldAuditItems[13]);
assert.ok(oldAuditItems[13].includes('<span class="legislature-bar-count">99</span>'), oldAuditItems[13]);

// Legacy resumo WITHOUT catalog keeps both Audit and Home legislature panels hidden cleanly
const legacy = runDashboard({json.dumps(str(legacy_html_path))});
assert.equal(legacy.getEl("legislature-panel").hidden, true);
assert.equal(legacy.getEl("home-legislature-panel").hidden, true);

// Legacy resumo WITH catalog renders both Audit and Home panels via fallback with mayor names
const fallback = runDashboard({json.dumps(str(fallback_html_path))});
assert.equal(fallback.getEl("legislature-panel").hidden, false);
assert.equal(fallback.getEl("home-legislature-panel").hidden, false);
assert.ok(fallback.getEl("home-legislature-chart").innerHTML.includes("2021-2024"));
assert.ok(fallback.getEl("home-legislature-chart").innerHTML.includes("Marcio Rauber"));
const fallbackAuditItems = [...fallback.getEl("legislature-chart").innerHTML.matchAll(/<li class="legislature-bar-item[^"]*">([\\s\\S]*?)<\\/li>/g)].map(m => m[1]);
assert.equal(fallbackAuditItems.length, 17);
assert.ok(fallbackAuditItems[0].includes("2025-2028"), fallbackAuditItems[0]);
assert.ok(fallbackAuditItems[0].includes("Adriano Backes"), fallbackAuditItems[0]);
assert.ok(fallbackAuditItems[1].includes("2021-2024"), fallbackAuditItems[1]);
assert.ok(fallbackAuditItems[1].includes("Marcio Rauber"), fallbackAuditItems[1]);
""",
                    encoding="utf-8",
                )
                res = subprocess.run([node, str(probe)], capture_output=True, text=True)
                self.assertEqual(
                    res.returncode, 0, f"node probe failed:\n{res.stdout}\n{res.stderr}"
                )

    def test_split_auditoria_achados_donuts_legislature_filter_and_routing(
        self,
    ) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            catalog_dir = root / "catalog"
            catalog_dir.mkdir(parents=True)
            laws = [
                {
                    "source_id": 1001,
                    "urn": "urn:lex:br;pr;mcr:municipal:lei:2022;5001",
                    "tipo": "LO",
                    "tipo_nome": "Lei Ordinária",
                    "numero": "5001",
                    "ano": 2022,
                    "data": "2022-05-10",
                    "ementa": "Lei da 15a legislatura",
                    "url": "https://example.org/1001",
                    "texto_chars": 1200,
                },
                {
                    "source_id": 1002,
                    "urn": "urn:lex:br;pr;mcr:municipal:lei.complementar:2025;200",
                    "tipo": "LC",
                    "tipo_nome": "Lei Complementar",
                    "numero": "200",
                    "ano": 2025,
                    "data": "2025-03-15",
                    "ementa": "Lei da 16a legislatura",
                    "url": "https://example.org/1002",
                    "texto_chars": 900,
                },
                {
                    "source_id": 1003,
                    "urn": "urn:lex:br;pr;mcr:municipal:lei:2018;4001",
                    "tipo": "LO",
                    "tipo_nome": "Lei Ordinária",
                    "numero": "4001",
                    "ano": 2018,
                    "data": "2018-04-01",
                    "ementa": "Lei da 14a legislatura",
                    "url": "https://example.org/1003",
                    "texto_chars": 0,
                },
            ]
            urn_by_sid = {law["source_id"]: law["urn"] for law in laws}
            (catalog_dir / "catalog.json").write_text(
                json.dumps(laws), encoding="utf-8"
            )

            def build_site(
                name: str,
                achados: list[dict],
                resumo: dict,
                with_catalog: bool = True,
            ) -> Path:
                out_res = root / f"res_{name}"
                out_docs = root / f"docs_{name}"
                out_res.mkdir(parents=True, exist_ok=True)
                (out_res / "achados.json").write_text(
                    json.dumps(achados), encoding="utf-8"
                )
                (out_res / "resumo.json").write_text(
                    json.dumps(resumo), encoding="utf-8"
                )
                generate_site(
                    out_res,
                    out_docs / "index.html",
                    data_dir=catalog_dir if with_catalog else root / "missing_data",
                )
                return out_docs / "index.html"

            # 1. Six categories (>5 -> top 4 + Outras categorias tail) + full 5-bucket extraction + legislatures
            six_cats = [
                ("remissao_norma_revogada", 1001, 2022, "LO"),
                ("remissao_norma_revogada", 1001, 2022, "LO"),
                ("remissao_norma_revogada", 1001, 2022, "LO"),
                ("data_impossivel", 1002, 2025, "LC"),
                ("data_impossivel", 1002, 2025, "LC"),
                ("lacuna_numeracao", 1001, 2022, "LO"),
                ("lacuna_numeracao", 1003, 2018, "LO"),
                ("alteracao_lei_revogada", 1001, 2022, "LO"),
                ("vigencia_inconsistente", 1002, 2025, "LC"),
                ("multa_contraditoria", 1003, 2018, "LO"),
            ]
            achados_6 = [
                {
                    "id": f"MCR-{i + 1:05d}",
                    "categoria": cat,
                    "norma_origem": f"{tipo} {100 + i}/{ano}",
                    "urn_origem": urn_by_sid[sid],
                    "norma_alvo": "",
                    "url_origem": f"https://example.org/{sid}",
                    "url_alvo": "",
                    "origem_sapl_id": sid,
                    "ano": ano,
                    "tipo": tipo,
                    "tema": "administrativo",
                    "detalhe": f"Detalhe {i + 1}",
                    "trecho": "",
                    "teorema": f"t_{i + 1}",
                }
                for i, (cat, sid, ano, tipo) in enumerate(six_cats)
            ]
            resumo_6 = {
                "normas_no_catalogo": 100,
                "normas_com_texto": 70,
                "normas_revogadas_detectadas": 5,
                "total_achados": len(achados_6),
                "por_categoria": {
                    "remissao_norma_revogada": 3,
                    "data_impossivel": 2,
                    "lacuna_numeracao": 2,
                    "alteracao_lei_revogada": 1,
                    "vigencia_inconsistente": 1,
                    "multa_contraditoria": 1,
                },
                "por_extracao": {"verificada_no_kernel": len(achados_6)},
                "extracao": {
                    "cached_none": 10,
                    "none": 2,
                    "no_pdf": 15,
                    "no_pdf_sem_url": 5,
                    "sem_url_pdf": 5,
                    "skip_download": False,
                    "placeholder": 3,
                },
            }
            html_6 = build_site("six", achados_6, resumo_6)

            # 2. Single-slice category (100%) + legacy residual extraction (sum < total)
            achados_1 = [achados_6[0]]
            resumo_1 = {
                "normas_no_catalogo": 100,
                "normas_com_texto": 40,
                "total_achados": 1,
                "por_categoria": {"remissao_norma_revogada": 1},
                "extracao": {},
            }
            html_1 = build_site("single", achados_1, resumo_1)

            # 3. Empty findings (0) + inconsistent extraction (sum > normas_no_catalogo)
            resumo_inconsistent = {
                "normas_no_catalogo": 10,
                "normas_com_texto": 8,
                "total_achados": 0,
                "por_categoria": {},
                "extracao": {"cached_none": 5, "no_pdf": 2, "sem_url_pdf": 1},
            }
            html_inconsistent = build_site("inconsistent", [], resumo_inconsistent)

            # 4. Empty catalog (normas_no_catalogo == 0)
            resumo_zero = {
                "normas_no_catalogo": 0,
                "normas_com_texto": 0,
                "total_achados": 0,
                "por_categoria": {},
                "extracao": {},
            }
            html_zero = build_site("zero", [], resumo_zero, with_catalog=False)

            # 5. 18 observed registered categories (including 1-finding slices) and rank-swapped variant
            eighteen_counts = [
                ("formatacao_artigo_lc95", 886),
                ("clausula_revogacao_generica", 248),
                ("salto_numeracao_inciso", 166),
                ("inciso_duplicado", 119),
                ("remissao_norma_revogada", 107),
                ("salto_numeracao_artigo", 91),
                ("paragrafo_unico_numerado", 28),
                ("numeral_extenso_divergente", 24),
                ("paragrafo_unico_com_numerado", 20),
                ("alinea_duplicada", 15),
                ("salto_numeracao_alinea", 15),
                ("numeracao_duplicada", 11),
                ("publicacao_anterior_sancao", 11),
                ("salto_numeracao_paragrafo", 11),
                ("paragrafo_duplicado", 3),
                ("remissao_futura", 2),
                ("data_impossivel", 1),
                ("revogacao_duplicada", 1),
            ]
            achados_18 = []
            idx_18 = 0
            for cat, count in eighteen_counts:
                for _ in range(count):
                    idx_18 += 1
                    achados_18.append(
                        {
                            "id": f"MCR-18-{idx_18:05d}",
                            "categoria": cat,
                            "norma_origem": "LO 5001/2022",
                            "urn_origem": urn_by_sid[1001],
                            "norma_alvo": "",
                            "url_origem": "https://example.org/1001",
                            "url_alvo": "",
                            "origem_sapl_id": 1001,
                            "ano": 2022,
                            "tipo": "LO",
                            "tema": "administrativo",
                            "detalhe": f"Detalhe 18-{idx_18}",
                            "trecho": "",
                            "teorema": f"t18_{idx_18}",
                        }
                    )
            resumo_18 = {
                "normas_no_catalogo": 100,
                "normas_com_texto": 80,
                "normas_revogadas_detectadas": 5,
                "total_achados": len(achados_18),
                "por_categoria": dict(eighteen_counts),
                "por_extracao": {"verificada_no_kernel": len(achados_18)},
                "extracao": {
                    "cached_none": 10,
                    "none": 0,
                    "no_pdf": 10,
                    "placeholder": 0,
                },
            }
            html_18 = build_site("eighteen", achados_18, resumo_18)

            # Swap counts between formatacao_artigo_lc95 (rank 1) and data_impossivel (rank 17)
            swapped_counts = [
                ("data_impossivel", 20),
                ("revogacao_duplicada", 10),
                ("formatacao_artigo_lc95", 1),
            ]
            achados_18_swapped = []
            idx_sw = 0
            for cat, count in swapped_counts:
                for _ in range(count):
                    idx_sw += 1
                    achados_18_swapped.append(
                        {
                            "id": f"MCR-SW-{idx_sw:05d}",
                            "categoria": cat,
                            "norma_origem": "LO 5001/2022",
                            "urn_origem": urn_by_sid[1001],
                            "norma_alvo": "",
                            "url_origem": "https://example.org/1001",
                            "url_alvo": "",
                            "origem_sapl_id": 1001,
                            "ano": 2022,
                            "tipo": "LO",
                            "tema": "administrativo",
                            "detalhe": f"Detalhe SW-{idx_sw}",
                            "trecho": "",
                            "teorema": f"tsw_{idx_sw}",
                        }
                    )
            resumo_18_swapped = {
                "normas_no_catalogo": 100,
                "normas_com_texto": 80,
                "normas_revogadas_detectadas": 5,
                "total_achados": len(achados_18_swapped),
                "por_categoria": dict(swapped_counts),
                "por_extracao": {"verificada_no_kernel": len(achados_18_swapped)},
                "extracao": {
                    "cached_none": 10,
                    "none": 0,
                    "no_pdf": 10,
                    "placeholder": 0,
                },
            }
            html_18_swapped = build_site(
                "eighteen_swapped", achados_18_swapped, resumo_18_swapped
            )

            probe = root / "probe_split.mjs"
            probe.write_text(
                rf"""
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";

function runDashboard(htmlPath, initialHash = "#auditoria") {{
  const html = fs.readFileSync(htmlPath, "utf8");
  const baseDir = path.dirname(htmlPath);
  const assetsMatch = html.match(/<script id="site-assets" type="application\/json">([\s\S]*?)<\/script>/);
  assert.ok(assetsMatch, "embedded site-assets missing");
  const dataSrcMatch = html.match(/<script src="([^"]*assets\/data\.js[^"]*)"><\/script>/);
  const appSrcMatch = html.match(/<script src="([^"]*assets\/app\.js[^"]*)"><\/script>/);
  assert.ok(dataSrcMatch, "data.js script missing");
  assert.ok(appSrcMatch, "app.js script missing");
  const dataJs = fs.readFileSync(path.join(baseDir, dataSrcMatch[1].split("?")[0]), "utf8");
  const appJs = fs.readFileSync(path.join(baseDir, appSrcMatch[1].split("?")[0]), "utf8");

  const elements = new Map();
  const winListeners = new Map();
  const docListeners = new Map();
  const replaceCalls = [];
  const locationObj = {{ pathname: "/", search: "", hash: "" }};
  function setLoc(url) {{
    const s = String(url || "/");
    const hIdx = s.indexOf("#");
    const beforeHash = hIdx === -1 ? s : s.slice(0, hIdx);
    locationObj.hash = hIdx === -1 ? "" : s.slice(hIdx);
    const qIdx = beforeHash.indexOf("?");
    locationObj.pathname = (qIdx === -1 ? beforeHash : beforeHash.slice(0, qIdx)) || "/";
    locationObj.search = qIdx === -1 ? "" : beforeHash.slice(qIdx);
  }}
  function curUrl() {{
    return (locationObj.pathname || "/") + (locationObj.search || "") + (locationObj.hash || "");
  }}
  if (String(initialHash || "").startsWith("#")) locationObj.hash = initialHash;
  else setLoc(initialHash);
  function fireHash(h) {{
    if (String(h || "").startsWith("#")) {{
      locationObj.hash = h;
      for (const fn of winListeners.get("hashchange") || []) fn();
    }} else {{
      setLoc(h);
      for (const fn of winListeners.get("popstate") || []) fn();
    }}
  }}
  let activeEl = null;
  let nextTimerId = 1;
  const pendingTimers = new Map();
  function fakeSetTimeout(fn) {{
    const id = nextTimerId++;
    pendingTimers.set(id, fn);
    return id;
  }}
  function fakeClearTimeout(id) {{
    pendingTimers.delete(id);
  }}
  function flushTimers() {{
    const batch = [...pendingTimers.entries()];
    pendingTimers.clear();
    for (const [, fn] of batch) fn();
  }}

  function makeEl(id) {{
    const listeners = new Map();
    const attrs = new Map();
    const classes = new Set();
    let _html = "";
    let _clearBtns = [];
    let _donutFigure = null;
    let _donutSegments = [];
    let _donutTargets = [];
    let _donutLegendTargets = [];
    let _donutSmallLinks = [];
    let _rect = id === "year-tooltip" || id === "donut-tooltip"
      ? {{ width: 220, height: 100, left: 0, top: 0 }}
      : {{ width: 720, height: 240, left: 0, top: 0 }};
    const el = {{
      id,
      hidden: id === "year-tooltip" || id === "donut-tooltip",
      disabled: false,
      value: "",
      textContent: "",
      get innerHTML() {{ return _html; }},
      set innerHTML(v) {{
        _html = String(v);
        _clearBtns = [..._html.matchAll(/data-clear="([^"]+)"/g)].map(m => {{
          const b = makeEl(`clear-${{m[1]}}`);
          b.dataset.clear = m[1];
          return b;
        }});
        if (_html.includes('class="donut-figure')) {{
          _donutFigure = makeEl(`${{id}}-figure`);
          _donutSegments = [..._html.matchAll(/<(path|circle)[^>]*class="donut-segment"[^>]*data-donut-key="([^"]+)"[^>]*>/g)].map(m => {{
            const s = makeEl(`${{id}}-seg-${{m[2]}}`);
            s.setAttribute("data-donut-key", m[2]);
            s.tagName = m[1].toUpperCase();
            return s;
          }});
          _donutTargets = [..._html.matchAll(/<(a|g)[^>]*class="[^"]*donut-slice-target[^"]*"[^>]*data-donut-key="([^"]+)"([^>]*)>/g)].map((m, idx) => {{
            const t = makeEl(`${{id}}-target-${{m[2]}}`);
            t.setAttribute("data-donut-key", m[2]);
            t.tagName = m[1].toUpperCase();
            const hrefM = m[3].match(/href="([^"]+)"/);
            if (hrefM) t.setAttribute("href", hrefM[1]);
            const tabM = m[3].match(/tabindex="([^"]+)"/);
            if (tabM) t.setAttribute("tabindex", tabM[1]);
            const roleM = m[3].match(/role="([^"]+)"/);
            if (roleM) t.setAttribute("role", roleM[1]);
            const ariaLabelM = m[3].match(/aria-label="([^"]+)"/);
            if (ariaLabelM) t.setAttribute("aria-label", ariaLabelM[1]);
            const ariaDescM = m[3].match(/aria-description="([^"]+)"/);
            if (ariaDescM) t.setAttribute("aria-description", ariaDescM[1]);
            t.setRect({{ left: 200 + idx * 10, top: 240, width: 40, height: 40 }});
            return t;
          }});
          _donutLegendTargets = [..._html.matchAll(/<(a|button)[^>]*class="[^"]*donut-legend-target[^"]*"[^>]*data-donut-key="([^"]+)"([^>]*)>/g)].map((m, idx) => {{
            const lt = makeEl(`${{id}}-legend-${{m[2]}}`);
            lt.setAttribute("data-donut-key", m[2]);
            lt.tagName = m[1].toUpperCase();
            const hrefM = m[3].match(/href="([^"]+)"/);
            if (hrefM) lt.setAttribute("href", hrefM[1]);
            const ariaLabelM = m[3].match(/aria-label="([^"]+)"/);
            if (ariaLabelM) lt.setAttribute("aria-label", ariaLabelM[1]);
            const ariaDescM = m[3].match(/aria-description="([^"]+)"/);
            if (ariaDescM) lt.setAttribute("aria-description", ariaDescM[1]);
            lt.setRect({{ left: 480, top: 180 + idx * 28, width: 220, height: 24 }});
            return lt;
          }});
          _donutSmallLinks = [..._html.matchAll(/<a[^>]*class="[^"]*donut-small-slice-link[^"]*"[^>]*data-donut-key="([^"]+)"([^>]*)>/g)].map((m, idx) => {{
            const a = makeEl(`${{id}}-small-${{m[1]}}`);
            a.setAttribute("data-donut-key", m[1]);
            a.tagName = "A";
            const hrefM = m[2].match(/href="([^"]+)"/);
            if (hrefM) a.setAttribute("href", hrefM[1]);
            const ariaLabelM = m[2].match(/aria-label="([^"]+)"/);
            if (ariaLabelM) a.setAttribute("aria-label", ariaLabelM[1]);
            a.setRect({{ left: 100 + idx * 10, top: 320, width: 120, height: 28 }});
            return a;
          }});
        }} else {{
          _donutFigure = null;
          _donutSegments = [];
          _donutTargets = [];
          _donutLegendTargets = [];
          _donutSmallLinks = [];
        }}
      }},
      style: {{ display: "", left: "", top: "" }},
      dataset: {{}},
      focusCalls: 0,
      parentElement: {{ clientWidth: 720 }},
      classList: {{
        add(c) {{ classes.add(c); }},
        remove(c) {{ classes.delete(c); }},
        toggle(c, f) {{ if (f === undefined) {{ if (classes.has(c)) classes.delete(c); else classes.add(c); }} else if (f) classes.add(c); else classes.delete(c); }},
        contains(c) {{ return classes.has(c); }},
      }},
      setAttribute(k, v) {{ attrs.set(k, String(v)); }},
      getAttribute(k) {{ return attrs.has(k) ? attrs.get(k) : null; }},
      removeAttribute(k) {{ attrs.delete(k); }},
      addEventListener(type, fn) {{
        if (!listeners.has(type)) listeners.set(type, []);
        listeners.get(type).push(fn);
      }},
      dispatchEvent(type, ev = {{}}) {{
        let prevented = !!ev.defaultPrevented;
        const eventObj = Object.assign({{}}, ev, {{
          get defaultPrevented() {{ return prevented; }},
          preventDefault() {{
            prevented = true;
            if (typeof ev.preventDefault === "function") ev.preventDefault();
          }},
          currentTarget: el,
          target: ev.target || el,
        }});
        for (const fn of listeners.get(type) || []) fn(eventObj);
        if (!prevented && el.tagName === "A" && el.getAttribute("href")) {{
          if (type === "click" || (type === "keydown" && eventObj.key === "Enter")) {{
            fireHash(el.getAttribute("href"));
          }}
        }}
      }},
      querySelector(sel) {{
        if (sel === ".donut-figure") return _donutFigure;
        return null;
      }},
      querySelectorAll(sel) {{
        if (sel === "button[data-clear]") return _clearBtns;
        if (sel === ".donut-segment") return _donutSegments;
        if (sel === ".donut-slice-target") return _donutTargets;
        if (sel === ".donut-legend-target") return _donutLegendTargets;
        if (sel === ".donut-small-slice-link") return _donutSmallLinks;
        return [];
      }},
      contains(node) {{
        if (!node) return false;
        return node === el || node === _donutFigure || _donutTargets.includes(node) || _donutLegendTargets.includes(node) || _donutSegments.includes(node) || _donutSmallLinks.includes(node);
      }},
      setRect(r) {{ _rect = Object.assign({{ left: 0, top: 0, width: 0, height: 0 }}, r); }},
      getBoundingClientRect() {{ return _rect; }},
      focus() {{ el.focusCalls += 1; activeEl = el; }},
      blur() {{ if (activeEl === el) activeEl = null; }},
      scrollIntoView() {{}},
      close() {{}},
      showModal() {{}},
    }};
    return el;
  }}

  function getEl(id) {{
    if (!elements.has(id)) elements.set(id, makeEl(id));
    return elements.get(id);
  }}

  getEl("site-assets").textContent = assetsMatch[1];

  const sandbox = {{
    console,
    Math,
    Date,
    JSON,
    Number,
    String,
    Array,
    Object,
    Set,
    Map,
    RegExp,
    URLSearchParams,
    Intl,
    setTimeout: fakeSetTimeout,
    clearTimeout: fakeClearTimeout,
    requestAnimationFrame(cb) {{ cb(0); return 1; }},
    cancelAnimationFrame() {{}},
    location: locationObj,
    history: {{
      replaceState(_s, _t, url) {{
        replaceCalls.push(url);
        setLoc(url);
      }},
      pushState(_s, _t, url) {{
        setLoc(url);
      }},
    }},
    localStorage: {{ getItem() {{ return null; }}, setItem() {{}} }},
    document: {{
      documentElement: makeEl("html"),
      get activeElement() {{ return activeEl; }},
      set activeElement(v) {{ activeEl = v; }},
      getElementById: getEl,
      createElement: (tag) => makeEl(tag),
      createElementNS: (_ns, tag) => makeEl(tag),
      querySelectorAll() {{ return []; }},
      addEventListener(type, fn) {{
        if (!docListeners.has(type)) docListeners.set(type, []);
        docListeners.get(type).push(fn);
      }},
      dispatchEvent(type, ev = {{}}) {{
        for (const fn of docListeners.get(type) || []) fn(ev);
      }},
    }},
    window: {{
      innerWidth: 1200,
      innerHeight: 800,
      matchMedia() {{ return {{ matches: false, addEventListener() {{}} }}; }},
      addEventListener(type, fn) {{
        if (!winListeners.has(type)) winListeners.set(type, []);
        winListeners.get(type).push(fn);
      }},
      dispatchEvent(type, ev = {{}}) {{
        for (const fn of winListeners.get(type) || []) fn(ev);
      }},
      scrollTo() {{}},
      getSelection() {{ return ""; }},
    }},
    fetch: async () => ({{ ok: false, status: 404, json: async () => ({{}}) }}),
  }};
  sandbox.globalThis = sandbox;
  const ctx = vm.createContext(sandbox);
  vm.runInContext(dataJs, ctx);
  vm.runInContext(appJs, ctx);
  return {{
    getEl,
    locationObj,
    curUrl,
    replaceCalls,
    sandbox,
    flushTimers,
    evalExpr(expr) {{ return vm.runInContext(expr, ctx); }},
    fireHash,
  }};
}}

// 1. Category donut (all 6 categories rendered individually, no Outras categorias / <details>) and 5-bucket extraction donut + shared hover/focus interactivity
{{
  const app = runDashboard({json.dumps(str(html_6))}, "#auditoria");
  assert.equal(app.evalExpr("activeView"), "audit");
  assert.equal(app.getEl("tab-audit").getAttribute("aria-current"), "page");
  assert.equal(app.getEl("tab-findings").getAttribute("aria-current"), null);
  assert.equal(app.getEl("view-audit").style.display, "");
  assert.equal(app.getEl("view-findings").style.display, "none");
  assert.equal(app.getEl("tab-findings-count").textContent, "10");

  const catEl = app.getEl("cat-chart");
  const catHtml = catEl.innerHTML;
  const donutTip = app.getEl("donut-tooltip");
  assert.equal(donutTip.hidden, true);
  assert.match(catHtml, /<svg class="donut-svg"[^>]*role="group"/);
  assert.doesNotMatch(catHtml, /<svg class="donut-svg"[^>]*aria-hidden=/);
  assert.match(catHtml, /<circle class="donut-track"[^>]*aria-hidden="true"/);
  assert.match(catHtml, /<div class="donut-center" aria-hidden="true">/);
  assert.doesNotMatch(catHtml, /donut-note/);
  assert.doesNotMatch(catHtml, /Selecione qualquer categoria/);
  assert.doesNotMatch(catHtml, /donut-small-slices/);
  assert.doesNotMatch(catHtml, /Fatias menores/);
  assert.doesNotMatch(catHtml, /Outras categorias/);
  assert.doesNotMatch(catHtml, /<details/);
  assert.doesNotMatch(catHtml, /stroke-dasharray=/);
  assert.match(catHtml, /<ul class="donut-legend"/);
  assert.doesNotMatch(catHtml, /donut-legend--multi/);
  assert.equal([...catHtml.matchAll(/<a class="donut-legend-target donut-legend-link"/g)].length, 6);
  assert.doesNotMatch(catHtml, /data-donut-detail/);
  assert.doesNotMatch(catHtml, /Passe o cursor ou navegue com Tab/);
  assert.doesNotMatch(catHtml, /<(?:a|g|path|circle|button)\b[^>]*\stitle="/);
  assert.equal([...catHtml.matchAll(/<span class="donut-legend-label" title="[^"]+">/g)].length, 6);
  assert.equal([...catHtml.matchAll(/<path class="donut-segment"/g)].length, 6);
  assert.equal([...catHtml.matchAll(/stroke-linecap="butt"/g)].length, 6);
  assert.equal([...catHtml.matchAll(/pointer-events="stroke"/g)].length, 6);
  assert.equal([...catHtml.matchAll(/<a class="donut-slice-target donut-slice-link"/g)].length, 6);
  assert.match(catHtml, /href="\/achados\?cat=remissao_norma_revogada"/);
  assert.match(catHtml, /href="\/achados\?cat=data_impossivel"/);
  assert.match(catHtml, /href="\/achados\?cat=lacuna_numeracao"/);
  assert.match(catHtml, /href="\/achados\?cat=alteracao_lei_revogada"/);
  assert.match(catHtml, /href="\/achados\?cat=vigencia_inconsistente"/);
  assert.match(catHtml, /href="\/achados\?cat=multa_contraditoria"/);
  assert.match(catHtml, /aria-label="[^"]*30,0%\)"/);
  assert.match(catHtml, /aria-label="[^"]*10,0%\)"/);
  // SVG decorative shapes must not be in tab order (one Tab stop per positive slice on <a>)
  assert.doesNotMatch(catHtml, /<path[^>]*tabindex=/);
  assert.doesNotMatch(catHtml, /<circle[^>]*tabindex=/);

  // Floating tooltip hover, positioning, focus precedence, and dismissal on category donut
  const catFigure = catEl.querySelector(".donut-figure");
  const catSegs = catEl.querySelectorAll(".donut-segment");
  const catTargets = catEl.querySelectorAll(".donut-slice-target");
  assert.equal(catSegs.length, 6);
  assert.equal(catTargets.length, 6);
  assert.equal(catTargets[0].tagName, "A");
  assert.match(catTargets[0].getAttribute("aria-label"), /Norma revogada: 3 \(30,0%\)/);
  assert.ok(catTargets[0].getAttribute("aria-description"));

  // Pointer hover shows floating tooltip +14px right and 12px above, flips left at right edge
  const target0 = catTargets[0];
  const seg0 = catSegs[0];
  target0.dispatchEvent("mouseenter", {{ clientX: 300, clientY: 260 }});
  assert.equal(catFigure.classList.contains("has-active"), true);
  assert.equal(seg0.classList.contains("is-active"), true);
  assert.equal(donutTip.hidden, false);
  assert.equal(donutTip.getAttribute("data-active-key"), "remissao_norma_revogada");
  assert.match(donutTip.innerHTML, /Norma revogada/);
  assert.match(donutTip.innerHTML, /30,0%/);
  assert.match(donutTip.innerHTML, /chart-tooltip-desc/);
  assert.equal(donutTip.style.left, "314px");
  assert.equal(donutTip.style.top, "148px");

  // Mousemove near right edge flips left (-tipW - 14)
  target0.dispatchEvent("mousemove", {{ clientX: 1100, clientY: 260 }});
  assert.equal(donutTip.style.left, "866px");

  // WCAG 1.4.13 hoverable tooltip without time limit: slow pointer crossing from slice into #donut-tooltip stays open
  target0.dispatchEvent("mouseenter", {{ clientX: 300, clientY: 260 }});
  assert.equal(donutTip.style.left, "314px");
  assert.equal(donutTip.style.top, "148px");
  // Leave slice & figure into the 12-16px gap toward #donut-tooltip (314..534, 148..248)
  target0.dispatchEvent("mouseleave", {{ clientX: 307, clientY: 254 }});
  catFigure.dispatchEvent("mouseleave", {{ clientX: 307, clientY: 254 }});
  // Flushing all timers simulates taking arbitrarily longer than 200ms to cross the gap
  app.flushTimers();
  assert.equal(donutTip.hidden, false);
  assert.equal(donutTip.getAttribute("data-active-key"), "remissao_norma_revogada");
  app.sandbox.document.dispatchEvent("mousemove", {{ clientX: 311, clientY: 250 }});
  app.flushTimers();
  assert.equal(donutTip.hidden, false);
  donutTip.dispatchEvent("mouseenter");
  assert.equal(donutTip.hidden, false);
  app.sandbox.document.dispatchEvent("pointerdown", {{ target: donutTip }});
  assert.equal(donutTip.hidden, false);
  // Escape dismisses immediately even while pointer is over #donut-tooltip
  app.sandbox.document.dispatchEvent("keydown", {{ key: "Escape" }});
  assert.equal(donutTip.hidden, true);

  // Moving outside the slice-to-tooltip corridor dismisses immediately
  target0.dispatchEvent("mouseenter", {{ clientX: 300, clientY: 260 }});
  target0.dispatchEvent("mouseleave", {{ clientX: 307, clientY: 254 }});
  assert.equal(donutTip.hidden, false);
  app.sandbox.document.dispatchEvent("mousemove", {{ clientX: 250, clientY: 310 }});
  assert.equal(catFigure.classList.contains("has-active"), false);
  assert.equal(seg0.classList.contains("is-active"), false);
  assert.equal(donutTip.hidden, true);
  assert.equal(donutTip.getAttribute("data-active-key"), null);

  // Leaving #donut-tooltip dismisses immediately
  target0.dispatchEvent("mouseenter", {{ clientX: 300, clientY: 260 }});
  target0.dispatchEvent("mouseleave", {{ clientX: 307, clientY: 254 }});
  donutTip.dispatchEvent("mouseenter");
  donutTip.dispatchEvent("mouseleave", {{ clientX: 600, clientY: 220 }});
  assert.equal(catFigure.classList.contains("has-active"), false);
  assert.equal(seg0.classList.contains("is-active"), false);
  assert.equal(donutTip.hidden, true);
  assert.equal(donutTip.getAttribute("data-active-key"), null);

  // Focus on target1 centers tooltip above slice; near top edge falls back below with 10px clamp
  const seg1 = catSegs[1];
  const target1 = catTargets[1];
  const seg5 = catSegs[5];
  const target5 = catTargets[5];
  target1.setRect({{ left: 300, top: 240, width: 40, height: 40 }});
  target1.dispatchEvent("focus");
  assert.equal(donutTip.hidden, false);
  assert.equal(donutTip.getAttribute("data-active-key"), "data_impossivel");
  assert.equal(donutTip.style.left, "210px");
  assert.equal(donutTip.style.top, "128px");
  target1.setRect({{ left: 20, top: 20, width: 40, height: 40 }});
  target1.dispatchEvent("focus");
  assert.equal(donutTip.style.left, "10px");
  assert.equal(donutTip.style.top, "70px");

  // Focus on target1, hover target5, then mouseleave target5 restores focused target1
  target5.dispatchEvent("mouseenter", {{ clientX: 400, clientY: 300 }});
  assert.equal(donutTip.getAttribute("data-active-key"), "vigencia_inconsistente");
  assert.match(donutTip.innerHTML, /vigencia_inconsistente/);
  assert.match(donutTip.innerHTML, /10,0%/);
  target5.dispatchEvent("mouseleave");
  app.flushTimers();
  assert.equal(donutTip.getAttribute("data-active-key"), "data_impossivel");
  assert.equal(seg1.classList.contains("is-active"), true);
  assert.equal(seg5.classList.contains("is-active"), false);

  // Figure mouseleave also restores focused target1
  target5.dispatchEvent("mouseenter", {{ clientX: 400, clientY: 300 }});
  assert.equal(donutTip.getAttribute("data-active-key"), "vigencia_inconsistente");
  catFigure.dispatchEvent("mouseleave");
  app.flushTimers();
  assert.equal(donutTip.getAttribute("data-active-key"), "data_impossivel");
  assert.equal(seg1.classList.contains("is-active"), true);

  // Escape dismisses tooltip and mouseleave does NOT resurrect dismissed focus
  app.sandbox.document.dispatchEvent("keydown", {{ key: "Escape" }});
  assert.equal(catFigure.classList.contains("has-active"), false);
  assert.equal(donutTip.hidden, true);
  assert.equal(donutTip.getAttribute("data-active-key"), null);
  catFigure.dispatchEvent("mouseleave");
  app.flushTimers();
  assert.equal(donutTip.hidden, true);

  // Blur clears focus cleanly
  target1.dispatchEvent("focus");
  assert.equal(donutTip.hidden, false);
  target1.dispatchEvent("blur");
  assert.equal(donutTip.hidden, true);

  // Extraction donut: non-link focusable targets reveal floating tooltip on hover/focus/tap without navigating
  const extEl = app.getEl("extraction-chart");
  const extHtml = extEl.innerHTML;
  assert.match(extHtml, /<svg class="donut-svg"[^>]*role="group"/);
  assert.doesNotMatch(extHtml, /<svg class="donut-svg"[^>]*aria-hidden=/);
  assert.doesNotMatch(extHtml, /<a\b/);
  assert.match(extHtml, /<ul class="donut-legend"/);
  assert.doesNotMatch(extHtml, /donut-legend--multi/);
  assert.equal([...extHtml.matchAll(/<button type="button" class="donut-legend-target"/g)].length, 5);
  assert.doesNotMatch(extHtml, /data-donut-detail/);
  assert.match(extHtml, /Texto extraído: 70 \(70,0%\)/);
  assert.match(extHtml, /PDF sem texto \/ ilegível: 12 \(12,0%\)/);
  assert.match(extHtml, /PDF indisponível no SAPL: 10 \(10,0%\)/);
  assert.match(extHtml, /Stub de migração: 3 \(3,0%\)/);
  assert.match(extHtml, /Sem link de PDF: 5 \(5,0%\)/);
  assert.doesNotMatch(extHtml, /motivo não informado/);

  const extFigure = extEl.querySelector(".donut-figure");
  const extSegs = extEl.querySelectorAll(".donut-segment");
  const extTargets = extEl.querySelectorAll(".donut-slice-target");
  assert.equal(extSegs.length, 5);
  assert.equal(extTargets.length, 5);
  assert.equal(extTargets[0].tagName, "G");
  assert.equal(extTargets[0].getAttribute("tabindex"), "0");
  extTargets[1].dispatchEvent("focus");
  assert.equal(extFigure.classList.contains("has-active"), true);
  assert.equal(extSegs[1].classList.contains("is-active"), true);
  assert.equal(donutTip.hidden, false);
  assert.match(donutTip.innerHTML, /PDF sem texto \/ ilegível/);
  assert.match(donutTip.innerHTML, /12,0%/);
  assert.doesNotMatch(donutTip.innerHTML, /filtrar achados/i);

  // Tap/click on extraction slice keeps tooltip visible without changing URL
  extTargets[2].dispatchEvent("touchstart");
  extTargets[2].dispatchEvent("click");
  assert.equal(app.curUrl(), "/auditoria");
  assert.equal(donutTip.hidden, false);
  assert.match(donutTip.innerHTML, /PDF indisponível no SAPL/);

  // Slice-to-hole mouseleave on extraction donut restores focused slice
  extTargets[0].dispatchEvent("mouseenter", {{ clientX: 320, clientY: 260 }});
  assert.match(donutTip.innerHTML, /Texto extraído/);
  extTargets[0].dispatchEvent("mouseleave");
  app.flushTimers();
  assert.equal(extSegs[1].classList.contains("is-active"), true);
  assert.match(donutTip.innerHTML, /PDF sem texto \/ ilegível/);

  // Rerendering cat-chart resets cat-chart WITHOUT hiding extraction-chart's active tooltip
  app.evalExpr("renderCatChart()");
  assert.equal(donutTip.hidden, false);
  assert.match(donutTip.innerHTML, /PDF sem texto \/ ilegível/);

  // Empty data on cat-chart also does NOT hide extraction-chart's active tooltip
  app.evalExpr('renderDonutChart(document.getElementById("cat-chart"), {{ total: 0, slices: [] }})');
  assert.equal(donutTip.hidden, false);
  assert.match(donutTip.innerHTML, /PDF sem texto \/ ilegível/);
  app.evalExpr("renderCatChart()");

  // Scroll and outside pointerdown hide active tooltip; inside pointerdown preserves it
  app.sandbox.document.dispatchEvent("pointerdown", {{ target: extTargets[1] }});
  assert.equal(donutTip.hidden, false);
  app.sandbox.document.dispatchEvent("pointerdown", {{ target: app.getEl("view-audit") }});
  assert.equal(donutTip.hidden, true);
  extTargets[1].dispatchEvent("focus");
  assert.equal(donutTip.hidden, false);
  app.sandbox.window.dispatchEvent("scroll");
  assert.equal(donutTip.hidden, true);

  // Real click on category slice <a> navigates, filters findings, and hides tooltip
  const freshCatTargets = app.getEl("cat-chart").querySelectorAll(".donut-slice-target");
  const multaTarget = freshCatTargets.find(t => t.getAttribute("data-donut-key") === "multa_contraditoria");
  assert.ok(multaTarget);
  multaTarget.dispatchEvent("mouseenter", {{ clientX: 300, clientY: 260 }});
  assert.equal(donutTip.hidden, false);
  multaTarget.dispatchEvent("click", {{ button: 0 }});
  assert.equal(app.evalExpr("activeView"), "findings");
  assert.equal(app.evalExpr("state.cat"), "multa_contraditoria");
  assert.equal(app.evalExpr("filteredRows().length"), 1);
  assert.equal(donutTip.hidden, true);

  // Return to #auditoria and test Enter activation on category slice <a>
  app.fireHash("#auditoria");
  assert.equal(app.evalExpr("activeView"), "audit");
  const dataTarget = app.getEl("cat-chart").querySelectorAll(".donut-slice-target").find(t => t.getAttribute("data-donut-key") === "data_impossivel");
  assert.ok(dataTarget);
  dataTarget.dispatchEvent("focus");
  assert.equal(donutTip.hidden, false);
  dataTarget.dispatchEvent("keydown", {{ key: "Enter" }});
  assert.equal(app.evalExpr("activeView"), "findings");
  assert.equal(app.evalExpr("state.cat"), "data_impossivel");
  assert.equal(donutTip.hidden, true);

  // Route exit from #auditoria clears active donut tooltip
  app.fireHash("#auditoria");
  app.getEl("extraction-chart").querySelectorAll(".donut-slice-target")[0].dispatchEvent("mouseenter", {{ clientX: 300, clientY: 260 }});
  assert.equal(donutTip.hidden, false);
  app.fireHash("#achados");
  assert.equal(donutTip.hidden, true);

  // Return to #auditoria for remaining routing checks
  app.fireHash("#auditoria");
  assert.equal(app.evalExpr("activeView"), "audit");

  // "/" shortcut on #auditoria does NOT focus #q or #law-q
  app.sandbox.document.activeElement = null;
  app.sandbox.document.dispatchEvent("keydown", {{ key: "/", preventDefault() {{}} }});
  assert.equal(app.getEl("q").focusCalls, 0);
  assert.equal(app.getEl("law-q").focusCalls, 0);

  // Bare #auditoria? stays on Auditoria (no redirect to #achados)
  app.fireHash("#auditoria?");
  assert.equal(app.evalExpr("activeView"), "audit");

  // Legislature drill-down #achados?leg=15 switches to findings, populates #audit-leg, filters rows, renders chip
  app.fireHash("#achados?leg=15");
  assert.equal(app.evalExpr("activeView"), "findings");
  assert.equal(app.getEl("tab-findings").getAttribute("aria-current"), "page");
  assert.equal(app.getEl("view-findings").style.display, "");
  assert.equal(app.getEl("view-audit").style.display, "none");
  assert.equal(app.evalExpr("state.leg"), 15);
  assert.equal(app.getEl("audit-leg").value, "15");
  assert.equal(app.getEl("audit-leg-field").hidden, false);
  assert.equal(app.evalExpr("filteredRows().length"), 5);
  assert.match(app.getEl("active-filters").innerHTML, /Legislatura: 2021-2024/);

  // "/" shortcut on #achados focuses #q
  app.sandbox.document.activeElement = null;
  app.sandbox.document.dispatchEvent("keydown", {{ key: "/", preventDefault() {{}} }});
  assert.equal(app.getEl("q").focusCalls, 1);

  // Removing leg chip clears state.leg and URL
  const legClear = app.getEl("active-filters").querySelectorAll("button[data-clear]").find(b => b.dataset.clear === "leg");
  assert.ok(legClear);
  legClear.dispatchEvent("click");
  assert.equal(app.evalExpr("state.leg"), 0);
  assert.equal(app.getEl("audit-leg").value, "0");
  assert.equal(app.curUrl(), "/achados");

  // Changing #audit-leg dropdown filters rows and updates URL
  app.getEl("audit-leg").value = "16";
  app.getEl("audit-leg").dispatchEvent("change", {{ target: app.getEl("audit-leg") }});
  assert.equal(app.evalExpr("state.leg"), 16);
  assert.equal(app.evalExpr("filteredRows().length"), 3);
  assert.equal(app.curUrl(), "/achados?leg=16");

  // Legacy #auditoria?categoria=...&law=...&leg=... redirects via history.replaceState to canonical /achados?...
  const replacesBefore = app.replaceCalls.length;
  app.fireHash("#auditoria?categoria=data_impossivel&law=1002&leg=16");
  assert.equal(app.evalExpr("activeView"), "findings");
  assert.equal(app.curUrl(), "/achados?lei=1002&cat=data_impossivel&leg=16");
  assert.ok(app.replaceCalls.length > replacesBefore);
  assert.equal(app.evalExpr("state.lei"), 1002);
  assert.equal(app.evalExpr("state.cat"), "data_impossivel");
  assert.equal(app.evalExpr("state.leg"), 16);

  // Invalid leg params are rejected cleanly
  app.fireHash("/achados?leg=99");
  assert.equal(app.evalExpr("state.leg"), 0);
  assert.equal(app.curUrl(), "/achados");
}}

// 2. Single-slice 100% category donut uses full <circle> (no stroke-dasharray) and legacy residual extraction bucket
{{
  const app = runDashboard({json.dumps(str(html_1))}, "#auditoria");
  const catHtml = app.getEl("cat-chart").innerHTML;
  assert.equal([...catHtml.matchAll(/<circle\b/g)].length, 2); // track + 100% ring
  assert.doesNotMatch(catHtml, /stroke-dasharray=/);
  assert.doesNotMatch(catHtml, /Outras categorias/);
  assert.doesNotMatch(catHtml, /<details/);

  const extHtml = app.getEl("extraction-chart").innerHTML;
  assert.match(extHtml, /Sem texto \(motivo não informado\)/);
  assert.match(extHtml, /60/);
}}

// 3. Empty findings (0) + inconsistent extraction (sum > normas_no_catalogo) fallback
{{
  const app = runDashboard({json.dumps(str(html_inconsistent))}, "#auditoria");
  const catHtml = app.getEl("cat-chart").innerHTML;
  assert.doesNotMatch(catHtml, /<svg/);
  assert.match(catHtml, /Nenhum achado/);

  const extHtml = app.getEl("extraction-chart").innerHTML;
  assert.match(extHtml, /inconsistente/i);
  assert.match(extHtml, /Sem texto extraído/);
  assert.doesNotMatch(extHtml, /NaN/);
}}

// 4. Empty catalog (normas_no_catalogo == 0) renders extraction empty state cleanly
{{
  const app = runDashboard({json.dumps(str(html_zero))}, "#auditoria");
  const extHtml = app.getEl("extraction-chart").innerHTML;
  assert.doesNotMatch(extHtml, /<svg/);
  assert.doesNotMatch(extHtml, /NaN/);
}}

// 5. 18-category distribution (including 1-finding slices): no Outras categorias, 18 unique stable-by-ID colors, zero-count registry entries omitted
{{
  const app18 = runDashboard({json.dumps(str(html_18))}, "#auditoria");
  const catHtml18 = app18.getEl("cat-chart").innerHTML;
  assert.equal(app18.getEl("cat-meta").textContent, "18 categorias");
  assert.doesNotMatch(catHtml18, /Outras categorias/);
  assert.doesNotMatch(catHtml18, /<details/);
  // Zero-count registered category must NOT be materialized
  assert.doesNotMatch(catHtml18, /hierarquia_normativa/);
  assert.doesNotMatch(catHtml18, /palavra_repetida/);

  const segMatches18 = [...catHtml18.matchAll(/<path class="donut-segment" data-donut-key="([^"]+)"[^>]*stroke="([^"]+)"/g)];
  assert.equal(segMatches18.length, 18);
  assert.match(catHtml18, /<ul class="donut-legend donut-legend--multi"/);
  const legendTargets18 = app18.getEl("cat-chart").querySelectorAll(".donut-legend-target");
  assert.equal(legendTargets18.length, 18);
  const revDupLegend = legendTargets18.find(t => t.getAttribute("data-donut-key") === "revogacao_duplicada");
  assert.ok(revDupLegend);
  const segByKey18 = new Map(app18.getEl("cat-chart").querySelectorAll(".donut-segment").map(s => [s.getAttribute("data-donut-key"), s]));
  revDupLegend.dispatchEvent("mouseenter", {{ clientX: 500, clientY: 220 }});
  assert.equal(segByKey18.get("revogacao_duplicada").classList.contains("is-active"), true);
  assert.equal(revDupLegend.classList.contains("is-active"), true);
  assert.equal(app18.getEl("donut-tooltip").hidden, false);
  revDupLegend.dispatchEvent("mouseleave", {{ clientX: 50, clientY: 50 }});
  app18.flushTimers();
  assert.equal(app18.getEl("donut-tooltip").hidden, true);
  const colorByCat18 = new Map(segMatches18.map(m => [m[1], m[2]]));
  // All 18 categories must have distinct colors (no palette recycling)
  assert.equal(new Set(colorByCat18.values()).size, 18);
  // 1-finding slices must have valid SVG arc targets and NO fallback pill list or hint text below the donut
  assert.match(catHtml18, /href="\/achados\?cat=data_impossivel"/);
  assert.match(catHtml18, /href="\/achados\?cat=revogacao_duplicada"/);
  assert.doesNotMatch(catHtml18, /donut-small-slices/);
  assert.doesNotMatch(catHtml18, /donut-small-slice-link/);
  assert.doesNotMatch(catHtml18, /Fatias menores/);
  assert.doesNotMatch(catHtml18, /Selecione qualquer categoria/);
  assert.doesNotMatch(catHtml18, /donut-note/);
  assert.equal(app18.getEl("cat-chart").querySelectorAll(".donut-small-slice-link").length, 0);
  const revDupTarget = app18.getEl("cat-chart").querySelectorAll(".donut-slice-target").find(t => t.getAttribute("data-donut-key") === "revogacao_duplicada");
  assert.ok(revDupTarget);
  const tip18 = app18.getEl("donut-tooltip");
  revDupTarget.dispatchEvent("mouseenter", {{ clientX: 200, clientY: 320 }});
  assert.equal(tip18.hidden, false);
  assert.equal(tip18.getAttribute("data-active-key"), "revogacao_duplicada");
  revDupTarget.dispatchEvent("click", {{ button: 0 }});
  assert.equal(app18.evalExpr("activeView"), "findings");
  assert.equal(app18.evalExpr("state.cat"), "revogacao_duplicada");
  assert.equal(app18.evalExpr("filteredRows().length"), 1);
  assert.equal(tip18.hidden, true);

  // Rank-independent stable colors: swapping counts keeps exact same color per category ID
  const appSwapped = runDashboard({json.dumps(str(html_18_swapped))}, "#auditoria");
  const catHtmlSwapped = appSwapped.getEl("cat-chart").innerHTML;
  const segMatchesSwapped = [...catHtmlSwapped.matchAll(/<path class="donut-segment" data-donut-key="([^"]+)"[^>]*stroke="([^"]+)"/g)];
  assert.equal(segMatchesSwapped.length, 3);
  const colorByCatSwapped = new Map(segMatchesSwapped.map(m => [m[1], m[2]]));
  assert.equal(colorByCatSwapped.get("formatacao_artigo_lc95"), colorByCat18.get("formatacao_artigo_lc95"));
  assert.equal(colorByCatSwapped.get("data_impossivel"), colorByCat18.get("data_impossivel"));
  assert.equal(colorByCatSwapped.get("revogacao_duplicada"), colorByCat18.get("revogacao_duplicada"));
}}
""",
                encoding="utf-8",
            )
            res = subprocess.run([node, str(probe)], capture_output=True, text=True)
            self.assertEqual(
                res.returncode, 0, f"node probe failed:\n{res.stdout}\n{res.stderr}"
            )

    def test_legislature_drilldown_matches_aggregate_and_excludes_unidentified_year_rows(
        self,
    ) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data_dir = root / "data"
            data_dir.mkdir(parents=True)
            res_dir = root / "resultados"
            res_dir.mkdir(parents=True)
            out_html = root / "site" / "index.html"
            out_html.parent.mkdir(parents=True)

            catalog = [
                NormaMeta(
                    source_id=2001,
                    tipo_id=1,
                    tipo_sigla="LO",
                    tipo_descricao="Lei Ordinária",
                    numero="100",
                    ano=2022,
                    data="2022-05-10",
                    data_publicacao=None,
                    ementa="Lei com data válida",
                    urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2022-05-10;100",
                    url_norma="https://example.org/norma/2001",
                    url_pdf="https://example.org/2001.pdf",
                ),
                NormaMeta(
                    source_id=2002,
                    tipo_id=1,
                    tipo_sigla="LO",
                    tipo_descricao="Lei Ordinária",
                    numero="101",
                    ano=2022,
                    data="",
                    data_publicacao=None,
                    ementa="Lei sem data no catálogo",
                    urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2022;101",
                    url_norma="https://example.org/norma/2002",
                    url_pdf="https://example.org/2002.pdf",
                ),
                NormaMeta(
                    source_id=2003,
                    tipo_id=1,
                    tipo_sigla="LO",
                    tipo_descricao="Lei Ordinária",
                    numero="102",
                    ano=2022,
                    data="data-invalida",
                    data_publicacao=None,
                    ementa="Lei com data inválida no catálogo",
                    urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2022;102",
                    url_norma="https://example.org/norma/2003",
                    url_pdf="https://example.org/2003.pdf",
                ),
            ]
            save_catalog(catalog, data_dir / "catalog.json")

            achados = [
                {
                    "id": "MCR-2022-VALID",
                    "categoria": "data_impossivel",
                    "grau": "certo",
                    "norma_origem": "LO 100/2022",
                    "urn_origem": catalog[0].urn,
                    "url_origem": catalog[0].url_norma,
                    "detalhe": "Data impossível em norma com data válida",
                    "teorema": "t_valid",
                    "evidencia": "kernel_verified",
                    "extracao": "verificada_no_kernel",
                },
                {
                    "id": "MCR-2022-MISSING",
                    "categoria": "data_impossivel",
                    "grau": "certo",
                    "norma_origem": "LO 101/2022",
                    "urn_origem": catalog[1].urn,
                    "url_origem": catalog[1].url_norma,
                    "detalhe": "Data impossível em norma sem data de catálogo",
                    "teorema": "t_missing",
                    "evidencia": "kernel_verified",
                    "extracao": "verificada_no_kernel",
                },
                {
                    "id": "MCR-2022-INVALID",
                    "categoria": "data_impossivel",
                    "grau": "certo",
                    "norma_origem": "LO 102/2022",
                    "urn_origem": catalog[2].urn,
                    "url_origem": catalog[2].url_norma,
                    "detalhe": "Data impossível em norma com data inválida",
                    "teorema": "t_invalid",
                    "evidencia": "kernel_verified",
                    "extracao": "verificada_no_kernel",
                },
            ]
            resumo = {
                "normas_no_catalogo": 3,
                "normas_com_texto": 3,
                "total_achados": 3,
                "por_categoria": {"data_impossivel": 3},
                "extracao": {},
            }
            (res_dir / "achados.json").write_text(json.dumps(achados), encoding="utf-8")
            (res_dir / "resumo.json").write_text(json.dumps(resumo), encoding="utf-8")
            generate_site(res_dir, out_html, data_dir=data_dir)

            probe = root / "probe_leg_parity.mjs"
            probe.write_text(
                rf"""
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";

const htmlPath = {json.dumps(str(out_html))};
const html = fs.readFileSync(htmlPath, "utf8");
const baseDir = path.dirname(htmlPath);
const assetsMatch = html.match(/<script id="site-assets" type="application\/json">([\s\S]*?)<\/script>/);
assert.ok(assetsMatch);
const dataSrcMatch = html.match(/<script src="([^"]*assets\/data\.js[^"]*)"><\/script>/);
const appSrcMatch = html.match(/<script src="([^"]*assets\/app\.js[^"]*)"><\/script>/);
assert.ok(dataSrcMatch);
assert.ok(appSrcMatch);
const dataJs = fs.readFileSync(path.join(baseDir, dataSrcMatch[1].split("?")[0]), "utf8");
const appJs = fs.readFileSync(path.join(baseDir, appSrcMatch[1].split("?")[0]), "utf8");

const elements = new Map();
function makeEl(id) {{
  let _html = "";
  const attrs = new Map();
  const classes = new Set();
  return {{
    id,
    hidden: false,
    disabled: false,
    value: "",
    textContent: "",
    get innerHTML() {{ return _html; }},
    set innerHTML(v) {{ _html = String(v); }},
    style: {{ display: "" }},
    dataset: {{}},
    parentElement: {{ clientWidth: 720 }},
    classList: {{
      add(c) {{ classes.add(c); }},
      remove(c) {{ classes.delete(c); }},
      toggle(c, f) {{ if (f === undefined) {{ if (classes.has(c)) classes.delete(c); else classes.add(c); }} else if (f) classes.add(c); else classes.delete(c); }},
      contains(c) {{ return classes.has(c); }},
    }},
    setAttribute(k, v) {{ attrs.set(k, String(v)); }},
    getAttribute(k) {{ return attrs.has(k) ? attrs.get(k) : null; }},
    removeAttribute(k) {{ attrs.delete(k); }},
    addEventListener() {{}},
    querySelector() {{ return null; }},
    querySelectorAll() {{ return []; }},
    closest() {{ return null; }},
    focus() {{}},
    scrollIntoView() {{}},
    getBoundingClientRect() {{ return {{ width: 720, height: 240 }}; }},
  }};
}}
function getEl(id) {{
  if (!elements.has(id)) elements.set(id, makeEl(id));
  return elements.get(id);
}}
getEl("site-assets").textContent = assetsMatch[1];

const winListeners = new Map();
const locationObj = {{ hash: "", pathname: "/auditoria", search: "" }};
function setLoc(url) {{
  const s = String(url || "/");
  const hIdx = s.indexOf("#");
  const beforeHash = hIdx === -1 ? s : s.slice(0, hIdx);
  locationObj.hash = hIdx === -1 ? "" : s.slice(hIdx);
  const qIdx = beforeHash.indexOf("?");
  locationObj.pathname = (qIdx === -1 ? beforeHash : beforeHash.slice(0, qIdx)) || "/";
  locationObj.search = qIdx === -1 ? "" : beforeHash.slice(qIdx);
}}
const sandbox = {{
  console,
  URLSearchParams,
  setTimeout,
  clearTimeout,
  requestAnimationFrame: fn => fn(),
  location: locationObj,
  history: {{
    replaceState(_s, _t, url) {{ setLoc(url); }},
    pushState(_s, _t, url) {{ setLoc(url); }},
  }},
  window: {{
    innerWidth: 1200,
    addEventListener(type, fn) {{
      if (!winListeners.has(type)) winListeners.set(type, []);
      winListeners.get(type).push(fn);
    }},
    scrollTo() {{}},
  }},
  document: {{
    activeElement: null,
    body: {{ style: {{ overflow: "" }} }},
    getElementById: getEl,
    querySelector() {{ return null; }},
    querySelectorAll() {{ return []; }},
    addEventListener() {{}},
  }},
  fetch: async () => ({{ ok: false, status: 404, json: async () => ({{}}), text: async () => "" }}),
}};
sandbox.window.location = locationObj;
sandbox.window.history = sandbox.history;
sandbox.globalThis = sandbox;
const ctx = vm.createContext(sandbox);
vm.runInContext(dataJs, ctx);
vm.runInContext(appJs, ctx);

// Chart aggregate has 1 in 15ª Legislatura and 2 in Período não identificado
const legChartHtml = getEl("legislature-chart").innerHTML;
const leg15Link = legChartHtml.match(/<a class="legislature-bar-link" href="(\/achados\?leg=15)">([\s\S]*?)<\/a>/);
assert.ok(leg15Link, "15ª Legislatura bar link missing");
assert.match(leg15Link[2], /2021-2024/);
assert.match(leg15Link[2], /<span class="legislature-bar-count">1<\/span>/);
assert.match(legChartHtml, /Período não identificado[\s\S]*?<span class="legislature-bar-count">2<\/span>/);

// Following the bar link returns ONLY MCR-2022-VALID (never the unidentified 2022 findings)
setLoc(leg15Link[1]);
for (const fn of winListeners.get("popstate") || []) fn();
const reachedIds = Array.from(vm.runInContext("filteredRows().map(r => r.id)", ctx));
assert.deepEqual(reachedIds, ["MCR-2022-VALID"]);
""",
                encoding="utf-8",
            )
            res = subprocess.run([node, str(probe)], capture_output=True, text=True)
            self.assertEqual(
                res.returncode, 0, f"node probe failed:\n{res.stdout}\n{res.stderr}"
            )

    def test_extraction_donut_cache_hit_blank_url_and_skip_download_label(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data_dir = root / "data"
            pdf_dir = data_dir / "pdfs"
            txt_dir = data_dir / "txt"
            pdf_dir.mkdir(parents=True)
            txt_dir.mkdir(parents=True)

            # 1 blank-URL law with cached text, 1 blank-URL law with no PDF, 1 URL-present law with no local PDF
            catalog = [
                NormaMeta(
                    source_id=3001,
                    tipo_id=1,
                    tipo_sigla="LO",
                    tipo_descricao="Lei Ordinária",
                    numero="1",
                    ano=2022,
                    data="2022-01-10",
                    data_publicacao=None,
                    ementa="Blank URL with cached text",
                    urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2022-01-10;1",
                    url_norma="https://example.org/norma/3001",
                    url_pdf="",
                ),
                NormaMeta(
                    source_id=3002,
                    tipo_id=1,
                    tipo_sigla="LO",
                    tipo_descricao="Lei Ordinária",
                    numero="2",
                    ano=2022,
                    data="2022-01-11",
                    data_publicacao=None,
                    ementa="Blank URL with no PDF",
                    urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2022-01-11;2",
                    url_norma="https://example.org/norma/3002",
                    url_pdf="",
                ),
                NormaMeta(
                    source_id=3003,
                    tipo_id=1,
                    tipo_sigla="LO",
                    tipo_descricao="Lei Ordinária",
                    numero="3",
                    ano=2022,
                    data="2022-01-12",
                    data_publicacao=None,
                    ementa="Has URL but no local PDF",
                    urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2022-01-12;3",
                    url_norma="https://example.org/norma/3003",
                    url_pdf="https://example.org/3003.pdf",
                ),
            ]
            save_catalog(catalog, data_dir / "catalog.json")
            (txt_dir / "3001.txt").write_text(
                "Art. 1º Lei com texto em cache.", encoding="utf-8"
            )

            parsed_by_urn, usable_ids, counts = extract_corpus_texts(
                catalog,
                pdf_dir,
                txt_dir,
                skip_download=True,
                use_ocr=False,
                workers=1,
            )
            self.assertEqual(len(parsed_by_urn), 1)
            self.assertEqual(usable_ids, {3001})
            self.assertEqual(counts["cached"], 1)
            self.assertEqual(counts["no_pdf"], 2)
            self.assertEqual(counts["sem_url_pdf"], 2)
            self.assertEqual(counts["no_pdf_sem_url"], 1)
            self.assertIs(counts["skip_download"], True)

            def render_site(
                name: str, extracao: dict, *, site_data_dir: Path | None = data_dir
            ) -> Path:
                res_dir = root / f"res_{name}"
                res_dir.mkdir(parents=True)
                out_html = root / f"site_{name}" / "index.html"
                out_html.parent.mkdir(parents=True)
                resumo = {
                    "normas_no_catalogo": 3,
                    "normas_com_texto": 1,
                    "total_achados": 0,
                    "por_categoria": {},
                    "extracao": extracao,
                }
                (res_dir / "achados.json").write_text("[]", encoding="utf-8")
                (res_dir / "resumo.json").write_text(
                    json.dumps(resumo), encoding="utf-8"
                )
                generate_site(res_dir, out_html, data_dir=site_data_dir)
                return out_html

            html_fresh = render_site("fresh", counts)
            legacy_counts = {
                k: v
                for k, v in counts.items()
                if k not in {"no_pdf_sem_url", "skip_download"}
            }
            empty_data_dir = root / "empty_data"
            empty_data_dir.mkdir(parents=True)
            html_legacy_no_catalog = render_site(
                "legacy_no_cat", legacy_counts, site_data_dir=empty_data_dir
            )
            # Mutate local cache after analysis (delete cached txt for blank-URL law 3001)
            (txt_dir / "3001.txt").unlink()
            html_legacy_changed_cache = render_site(
                "legacy_changed_cache", legacy_counts, site_data_dir=data_dir
            )

            probe = root / "probe_ext_cache.mjs"
            probe.write_text(
                rf"""
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";

function renderExtractionHtml(htmlPath) {{
  const html = fs.readFileSync(htmlPath, "utf8");
  const baseDir = path.dirname(htmlPath);
  const assetsMatch = html.match(/<script id="site-assets" type="application\/json">([\s\S]*?)<\/script>/);
  assert.ok(assetsMatch);
  const dataSrcMatch = html.match(/<script src="([^"]*assets\/data\.js[^"]*)"><\/script>/);
  const appSrcMatch = html.match(/<script src="([^"]*assets\/app\.js[^"]*)"><\/script>/);
  assert.ok(dataSrcMatch);
  assert.ok(appSrcMatch);
  const dataJs = fs.readFileSync(path.join(baseDir, dataSrcMatch[1].split("?")[0]), "utf8");
  const appJs = fs.readFileSync(path.join(baseDir, appSrcMatch[1].split("?")[0]), "utf8");
  const elements = new Map();
  function makeEl(id) {{
    let _html = "";
    const attrs = new Map();
    const classes = new Set();
    return {{
      id,
      hidden: false,
      disabled: false,
      value: "",
      textContent: "",
      get innerHTML() {{ return _html; }},
      set innerHTML(v) {{ _html = String(v); }},
      style: {{ display: "" }},
      dataset: {{}},
      parentElement: {{ clientWidth: 720 }},
      classList: {{
        add(c) {{ classes.add(c); }},
        remove(c) {{ classes.delete(c); }},
        toggle(c, f) {{ if (f === undefined) {{ if (classes.has(c)) classes.delete(c); else classes.add(c); }} else if (f) classes.add(c); else classes.delete(c); }},
        contains(c) {{ return classes.has(c); }},
      }},
      setAttribute(k, v) {{ attrs.set(k, String(v)); }},
      getAttribute(k) {{ return attrs.has(k) ? attrs.get(k) : null; }},
      removeAttribute(k) {{ attrs.delete(k); }},
      addEventListener() {{}},
      querySelector() {{ return null; }},
      querySelectorAll() {{ return []; }},
      closest() {{ return null; }},
      focus() {{}},
      scrollIntoView() {{}},
      getBoundingClientRect() {{ return {{ width: 720, height: 240 }}; }},
    }};
  }}
  function getEl(id) {{
    if (!elements.has(id)) elements.set(id, makeEl(id));
    return elements.get(id);
  }}
  getEl("site-assets").textContent = assetsMatch[1];
  const locationObj = {{ hash: "#auditoria", pathname: "/index.html", search: "" }};
  const sandbox = {{
    console,
    URLSearchParams,
    setTimeout,
    clearTimeout,
    requestAnimationFrame: fn => fn(),
    location: locationObj,
    history: {{ replaceState() {{}} }},
    window: {{ innerWidth: 1200, addEventListener() {{}}, scrollTo() {{}} }},
    document: {{
      activeElement: null,
      body: {{ style: {{ overflow: "" }} }},
      getElementById: getEl,
      querySelector() {{ return null; }},
      querySelectorAll() {{ return []; }},
      addEventListener() {{}},
    }},
    fetch: async () => ({{ ok: false, status: 404, json: async () => ({{}}), text: async () => "" }}),
  }};
  sandbox.window.location = locationObj;
  sandbox.window.history = sandbox.history;
  sandbox.globalThis = sandbox;
  const ctx = vm.createContext(sandbox);
  vm.runInContext(dataJs, ctx);
  vm.runInContext(appJs, ctx);
  return getEl("extraction-chart").innerHTML;
}}

// Persisted intersection splits no_pdf cleanly into 1 absent local PDF + 1 missing link
const freshHtml = renderExtractionHtml({json.dumps(str(html_fresh))});
assert.doesNotMatch(freshHtml, /inconsistente/i);
assert.doesNotMatch(freshHtml, /PDF indisponível no SAPL/);
assert.doesNotMatch(freshHtml, /Sem PDF disponível/);
assert.match(freshHtml, /aria-label="Texto extraído: 1 \(33,3%\)"/);
assert.match(freshHtml, /aria-label="PDF ausente localmente: 1 \(33,3%\)"/);
assert.match(freshHtml, /aria-label="Sem link de PDF: 1 \(33,3%\)"/);

// Legacy artifacts without persisted no_pdf_sem_url (no catalog OR changed cache) keep no_pdf combined
for (const htmlPath of [{json.dumps(str(html_legacy_no_catalog))}, {json.dumps(str(html_legacy_changed_cache))}]) {{
  const legacyHtml = renderExtractionHtml(htmlPath);
  assert.doesNotMatch(legacyHtml, /inconsistente/i);
  assert.doesNotMatch(legacyHtml, /PDF indisponível no SAPL/);
  assert.doesNotMatch(legacyHtml, /Sem link de PDF/);
  assert.match(legacyHtml, /aria-label="Texto extraído: 1 \(33,3%\)"/);
  assert.match(legacyHtml, /aria-label="Sem PDF disponível: 2 \(66,7%\)"/);
}}
""",
                encoding="utf-8",
            )
            res = subprocess.run([node, str(probe)], capture_output=True, text=True)
            self.assertEqual(
                res.returncode, 0, f"node probe failed:\n{res.stdout}\n{res.stderr}"
            )


if __name__ == "__main__":
    unittest.main()
