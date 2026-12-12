"""Offline deterministic unit tests for quorum rules and SAPL vote validation."""

from __future__ import annotations

import json
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

from scripts.analyze import analyze_corpus
from scripts.quorum import (
    evaluate_corpus_quorum,
    evaluate_vote,
    limiar_quorum,
    load_quorum_config,
    select_materia_ids_for_quorum,
    write_quorum_report,
)
from scripts.sources.sapl import (
    MCR_CONFIG,
    NormaMeta,
    fetch_votacoes_materias,
    load_catalog,
    load_votacoes_cache,
    load_votacoes_cache_data,
    save_votacoes_cache,
)

FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures" / "sapl" / "quorum"


class TestQuorumThresholdsAndEvaluator(unittest.TestCase):
    def test_boundaries_n12_and_n13(self) -> None:
        # n = 12: maioriaAbsoluta = 7, doisTercos = 8
        self.assertEqual(limiar_quorum("maioriaAbsoluta", 12), 7)
        self.assertEqual(limiar_quorum("doisTercos", 12), 8)
        self.assertEqual(
            evaluate_vote("maioriaAbsoluta", 12, {"sim": 7, "nao": 5})["status"],
            "atingiu",
        )
        self.assertEqual(
            evaluate_vote("maioriaAbsoluta", 12, {"sim": 6, "nao": 6})["status"],
            "insuficiente",
        )
        self.assertEqual(
            evaluate_vote("doisTercos", 12, {"sim": 8, "nao": 4})["status"], "atingiu"
        )
        self.assertEqual(
            evaluate_vote("doisTercos", 12, {"sim": 7, "nao": 5})["status"],
            "insuficiente",
        )

        # n = 13: maioriaAbsoluta = 7, doisTercos = 9
        self.assertEqual(limiar_quorum("maioriaAbsoluta", 13), 7)
        self.assertEqual(limiar_quorum("doisTercos", 13), 9)
        self.assertEqual(
            evaluate_vote("maioriaAbsoluta", 13, {"sim": 7, "nao": 6})["status"],
            "atingiu",
        )
        self.assertEqual(
            evaluate_vote("maioriaAbsoluta", 13, {"sim": 6, "nao": 7})["status"],
            "insuficiente",
        )
        self.assertEqual(
            evaluate_vote("doisTercos", 13, {"sim": 9, "nao": 4})["status"], "atingiu"
        )
        self.assertEqual(
            evaluate_vote("doisTercos", 13, {"sim": 8, "nao": 5})["status"],
            "insuficiente",
        )

    def test_abstentions_do_not_reduce_denominator_and_count_toward_total(self) -> None:
        # 6 sim, 2 nao, 5 abstencoes -> valid = 8, total = 13, threshold for n=13 is 7 -> insuficiente
        res = evaluate_vote(
            "maioriaAbsoluta", 13, {"sim": 6, "nao": 2, "abstencoes": 5}
        )
        self.assertEqual(res["status"], "insuficiente")
        self.assertEqual(res["votos_validos"], 8)
        self.assertEqual(res["total_registrado"], 13)

        # 6 sim, 2 nao, 6 abstencoes -> total = 14 > 13 -> dadosInvalidos
        bad = evaluate_vote(
            "maioriaAbsoluta", 13, {"sim": 6, "nao": 2, "abstencoes": 6}
        )
        self.assertEqual(bad["status"], "dadosInvalidos")
        self.assertEqual(bad["motivo"], "total_excede_membros")

    def test_rejects_bool_float_negative_and_zero_membership(self) -> None:
        for bad_membros in (0, -5, True, False, 13.0, "13"):
            res = evaluate_vote("maioriaAbsoluta", bad_membros, {"sim": 7, "nao": 0})
            self.assertEqual(
                res["status"],
                "dadosInvalidos",
                f"Expected invalid for membros={bad_membros!r}",
            )

        for bad_record in (
            {"sim": True, "nao": 5},
            {"sim": 7, "nao": False},
            {"sim": 7, "nao": 2, "abstencoes": True},
            {"sim": 7.0, "nao": 2},
            {"sim": 7, "nao": 2.5},
            {"sim": -1, "nao": 5},
            {"sim": 7, "nao": -1},
            {"sim": 7, "nao": 2, "abstencoes": -1},
        ):
            res = evaluate_vote("maioriaAbsoluta", 13, bad_record)
            self.assertEqual(
                res["status"], "dadosInvalidos", f"Expected invalid for {bad_record!r}"
            )

    def test_unavailable_data_is_unknown_never_insuficiente(self) -> None:
        self.assertEqual(
            evaluate_vote("maioriaAbsoluta", 13, None)["status"], "desconhecido"
        )
        self.assertEqual(
            evaluate_vote("maioriaAbsoluta", None, {"sim": 7, "nao": 5})["status"],
            "desconhecido",
        )
        self.assertEqual(
            evaluate_vote(None, 13, {"sim": 7, "nao": 5})["status"], "desconhecido"
        )
        self.assertEqual(
            evaluate_vote("maioriaAbsoluta", 13, {"sim": None, "nao": 5})["status"],
            "desconhecido",
        )
        self.assertEqual(
            evaluate_vote("maioriaAbsoluta", 13, {"sim": 7, "nao": None})["status"],
            "desconhecido",
        )


class TestQuorumFixturesAndSaplCache(unittest.TestCase):
    def test_fixtures_corpus_evaluation_and_report(self) -> None:
        catalog = load_catalog(FIXTURES_DIR / "catalog.json")
        # Legacy entry without materia_id key must load cleanly with None
        self.assertIsNone(catalog[-1].materia_id)

        config = load_quorum_config(FIXTURES_DIR / "quorum_config.json")
        votacoes = load_votacoes_cache(FIXTURES_DIR / "votacoes.json")

        self.assertEqual(
            select_materia_ids_for_quorum(catalog, config),
            [9001, 9002, 9003, 9004, 9005],
        )

        report = evaluate_corpus_quorum(
            catalog, quorum_config=config, votacoes=votacoes
        )
        by_norma = {r["norma"]: r for r in report["registros"]}

        # LC 150/2024: 7 sim >= 7 -> atingiu
        self.assertEqual(by_norma["LC 150/2024"]["status"], "atingiu")
        self.assertEqual(by_norma["LC 150/2024"]["votos_validos"], 11)
        self.assertEqual(by_norma["LC 150/2024"]["total_registrado"], 13)

        # LC 151/2024: 6 sim < 7 and approved -> insuficiente + aprovado_sapl=True
        self.assertEqual(by_norma["LC 151/2024"]["status"], "insuficiente")
        self.assertTrue(by_norma["LC 151/2024"]["aprovado_sapl"])

        # ELO 25/2024: two rounds (sim=5 then sim=8); must NOT sum (5+8=13); round 1 already fails -> insuficiente
        self.assertEqual(by_norma["ELO 25/2024"]["status"], "insuficiente")
        self.assertEqual(by_norma["ELO 25/2024"]["votacao_id"], 7003)
        self.assertEqual(by_norma["ELO 25/2024"]["sim"], 5)
        self.assertEqual(by_norma["ELO 25/2024"]["registros_na_materia"], 2)
        self.assertEqual(
            [t["turno"] for t in by_norma["ELO 25/2024"]["turnos"]],
            ["1_turno", "2_turno"],
        )

        # LC 152/2024: total 14 > 13 -> dadosInvalidos
        self.assertEqual(by_norma["LC 152/2024"]["status"], "dadosInvalidos")
        self.assertEqual(by_norma["LC 152/2024"]["motivo"], "total_excede_membros")

        # LC 153/2024: no vote record -> desconhecido
        self.assertEqual(by_norma["LC 153/2024"]["status"], "desconhecido")
        self.assertEqual(by_norma["LC 153/2024"]["motivo"], "votacao_indisponivel")

        # LC 154/2024: no materia_id -> desconhecido
        self.assertEqual(by_norma["LC 154/2024"]["status"], "desconhecido")
        self.assertEqual(by_norma["LC 154/2024"]["motivo"], "materia_nao_vinculada")

        self.assertEqual(
            report["resumo"],
            {
                "total_avaliadas": 6,
                "atingiu": 1,
                "insuficiente": 2,
                "insuficiente_aprovado": 2,
                "desconhecido": 2,
                "dadosInvalidos": 1,
            },
        )

        with tempfile.TemporaryDirectory() as tmp:
            out_path = write_quorum_report(report, Path(tmp))
            self.assertEqual(out_path.name, "quorum.json")
            loaded = json.loads(out_path.read_text(encoding="utf-8"))
            self.assertEqual(loaded["resumo"]["insuficiente_aprovado"], 2)

    def test_fetch_votacoes_pagination_dedup_and_error_handling(self) -> None:
        pages = {
            f"{MCR_CONFIG.base_url}/api/sessao/tiporesultadovotacao/?format=json&page_size=100": {
                "results": [{"id": 1, "nome": "Aprovado", "natureza": "A"}],
                "pagination": {"links": {"next": None}},
            },
            f"{MCR_CONFIG.base_url}/api/sessao/registrovotacao/?format=json&materia=100&page_size=100": {
                "results": [
                    {
                        "id": 10,
                        "materia": 100,
                        "numero_votos_sim": 7,
                        "numero_votos_nao": 4,
                        "tipo_resultado_votacao": 1,
                    },
                ],
                "pagination": {
                    "links": {
                        "next": "http://sapl.marechalcandidorondon.pr.leg.br/api/sessao/registrovotacao/?format=json&materia=100&page=2",
                    }
                },
            },
            f"{MCR_CONFIG.base_url}/api/sessao/registrovotacao/?format=json&materia=100&page=2": {
                "results": [
                    # Duplicate of id=10 must be deduplicated
                    {
                        "id": 10,
                        "materia": 100,
                        "numero_votos_sim": 7,
                        "numero_votos_nao": 4,
                        "tipo_resultado_votacao": 1,
                    },
                    {
                        "id": 11,
                        "materia": 100,
                        "numero_votos_sim": 8,
                        "numero_votos_nao": 3,
                        "tipo_resultado_votacao": 1,
                    },
                ],
                "pagination": {"links": {"next": None}},
            },
        }

        def fake_get_json(url: str, timeout: int = 30) -> dict:
            if "materia=200" in url:
                raise urllib.error.URLError("offline test failure")
            return pages[url]

        with (
            mock.patch("scripts.sources.sapl._get_json", side_effect=fake_get_json),
            mock.patch("scripts.sources.sapl.time.sleep"),
        ):
            cache = fetch_votacoes_materias(MCR_CONFIG, [100, 100, 200])

        self.assertEqual(cache["fetched_materia_ids"], [100, 200])
        self.assertEqual([r["id"] for r in cache["records"]], [10, 11])
        self.assertEqual(cache["records"][0]["resultado_nome"], "Aprovado")
        self.assertEqual(cache["records"][0]["resultado_natureza"], "A")
        self.assertEqual(len(cache["errors"]), 1)
        self.assertEqual(cache["errors"][0]["materia_id"], 200)

        with tempfile.TemporaryDirectory() as tmp:
            cache_path = Path(tmp) / "votacoes.json"
            self.assertEqual(load_votacoes_cache(cache_path), [])
            save_votacoes_cache(cache, cache_path)
            loaded = load_votacoes_cache(cache_path)
            self.assertEqual([r["id"] for r in loaded], [10, 11])
            loaded_bundle = load_votacoes_cache_data(cache_path)
            self.assertEqual(loaded_bundle["incomplete_materia_ids"], [200])

    def test_multi_round_failing_first_round_not_hidden_by_passing_second(self) -> None:
        elo = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:emenda.lei.organica:2024-08-01;26",
            source_id=1601,
            tipo_id=11,
            tipo_sigla="ELO",
            tipo_descricao="Emenda à Lei Orgânica",
            numero="26",
            ano=2024,
            data="2024-08-01",
            data_publicacao="2024-08-02",
            ementa="ELO com 1º turno abaixo do quórum e 2º turno aprovado.",
            url_norma="https://sapl.example.invalid/norma/1601",
            url_pdf=None,
            materia_id=9101,
        )
        unlabeled = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:emenda.lei.organica:2024-08-05;27",
            source_id=1602,
            tipo_id=11,
            tipo_sigla="ELO",
            tipo_descricao="Emenda à Lei Orgânica",
            numero="27",
            ano=2024,
            data="2024-08-05",
            data_publicacao="2024-08-06",
            ementa="ELO com múltiplos registros sem identificação de turno.",
            url_norma="https://sapl.example.invalid/norma/1602",
            url_pdf=None,
            materia_id=9102,
        )
        missing_second = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:emenda.lei.organica:2024-08-10;28",
            source_id=1603,
            tipo_id=11,
            tipo_sigla="ELO",
            tipo_descricao="Emenda à Lei Orgânica",
            numero="28",
            ano=2024,
            data="2024-08-10",
            data_publicacao="2024-08-11",
            ementa="ELO com apenas 1º turno registrado.",
            url_norma="https://sapl.example.invalid/norma/1603",
            url_pdf=None,
            materia_id=9103,
        )

        config = {"membros": 13, "regras_por_tipo": {"ELO": "doisTercos"}}
        votacoes = [
            {
                "id": 8101,
                "materia": 9101,
                "data_hora": "2024-07-20T19:00:00Z",
                "numero_votos_sim": 8,
                "numero_votos_nao": 4,
                "numero_votos_abstencoes": 1,
                "resultado_nome": "Aprovado em 1º turno",
                "resultado_natureza": "A",
            },
            {
                "id": 8102,
                "materia": 9101,
                "data_hora": "2024-07-30T19:00:00Z",
                "numero_votos_sim": 10,
                "numero_votos_nao": 3,
                "numero_votos_abstencoes": 0,
                "resultado_nome": "Aprovado em 2º turno",
                "resultado_natureza": "A",
            },
            {
                "id": 8201,
                "materia": 9102,
                "data_hora": "2024-08-01T19:00:00Z",
                "numero_votos_sim": 7,
                "numero_votos_nao": 4,
                "numero_votos_abstencoes": 0,
                "resultado_nome": "Aprovado",
                "resultado_natureza": "A",
            },
            {
                "id": 8202,
                "materia": 9102,
                "data_hora": "2024-08-02T19:00:00Z",
                "numero_votos_sim": 10,
                "numero_votos_nao": 3,
                "numero_votos_abstencoes": 0,
                "resultado_nome": "Aprovado",
                "resultado_natureza": "A",
            },
            {
                "id": 8301,
                "materia": 9103,
                "data_hora": "2024-08-08T19:00:00Z",
                "numero_votos_sim": 10,
                "numero_votos_nao": 3,
                "numero_votos_abstencoes": 0,
                "resultado_nome": "Aprovado em 1º turno",
                "resultado_natureza": "A",
            },
        ]

        report = evaluate_corpus_quorum(
            [elo, unlabeled, missing_second], quorum_config=config, votacoes=votacoes
        )
        by_norma = {r["norma"]: r for r in report["registros"]}

        self.assertEqual(by_norma["ELO 26/2024"]["status"], "insuficiente")
        self.assertTrue(by_norma["ELO 26/2024"]["aprovado_sapl"])
        self.assertEqual(by_norma["ELO 26/2024"]["votacao_id"], 8101)
        self.assertEqual(by_norma["ELO 26/2024"]["sim"], 8)
        self.assertEqual(
            [(t["turno"], t["status"]) for t in by_norma["ELO 26/2024"]["turnos"]],
            [("1_turno", "insuficiente"), ("2_turno", "atingiu")],
        )

        self.assertEqual(by_norma["ELO 27/2024"]["status"], "desconhecido")
        self.assertEqual(by_norma["ELO 27/2024"]["motivo"], "turnos_nao_identificados")

        self.assertEqual(by_norma["ELO 28/2024"]["status"], "desconhecido")
        self.assertEqual(by_norma["ELO 28/2024"]["motivo"], "turno_ausente")

        achados, _ = analyze_corpus(
            [elo, unlabeled, missing_second],
            {},
            quorum_config=config,
            votacoes=votacoes,
        )
        quorum_achados = [a for a in achados if a.categoria == "quorum_insuficiente"]
        self.assertEqual(len(quorum_achados), 1)
        self.assertEqual(quorum_achados[0].norma_origem, "ELO 26/2024")
        self.assertEqual(quorum_achados[0].payload["votacao_id"], 8101)

        # Mixed result: approved first round fails quorum (8101, sim=8) while second round
        # has invalid counts (sim=10, nao=4 -> total 14 > 13). Preserve dadosInvalidos on the
        # norm summary, and still emit the confirmed first-round finding referencing vote 8101.
        mixed_votacoes = [
            votacoes[0],
            {
                "id": 8102,
                "materia": 9101,
                "data_hora": "2024-07-30T19:00:00Z",
                "numero_votos_sim": 10,
                "numero_votos_nao": 4,
                "numero_votos_abstencoes": 0,
                "resultado_nome": "Aprovado em 2º turno",
                "resultado_natureza": "A",
            },
        ]
        mixed_report = evaluate_corpus_quorum(
            [elo], quorum_config=config, votacoes=mixed_votacoes
        )
        self.assertEqual(mixed_report["registros"][0]["status"], "dadosInvalidos")
        self.assertEqual(mixed_report["registros"][0]["motivo"], "total_excede_membros")
        self.assertEqual(mixed_report["resumo"]["dadosInvalidos"], 1)
        self.assertEqual(mixed_report["resumo"]["insuficiente_aprovado"], 1)
        self.assertEqual(
            [
                (t["turno"], t["status"], t["votacao_id"])
                for t in mixed_report["registros"][0]["turnos"]
            ],
            [("1_turno", "insuficiente", 8101), ("2_turno", "dadosInvalidos", 8102)],
        )

        mixed_achados, mixed_summary = analyze_corpus(
            [elo], {}, quorum_config=config, votacoes=mixed_votacoes
        )
        mixed_quorum = [
            a for a in mixed_achados if a.categoria == "quorum_insuficiente"
        ]
        self.assertEqual(len(mixed_quorum), 1)
        self.assertEqual(mixed_quorum[0].norma_origem, "ELO 26/2024")
        self.assertEqual(mixed_quorum[0].payload["votacao_id"], 8101)
        self.assertEqual(mixed_quorum[0].payload["sim"], 8)
        self.assertEqual(mixed_quorum[0].payload["turno"], "1_turno")
        self.assertEqual(mixed_summary["quorum"]["dadosInvalidos"], 1)
        self.assertEqual(mixed_summary["quorum"]["insuficiente_aprovado"], 1)

    def test_lone_unlabeled_vote_for_two_round_norm_stays_desconhecido(self) -> None:
        # Shaped like live SAPL matter 114067 (ELO 24/2019), vote 1913:
        # approved, 11 yes votes, no round label.
        elo = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:emenda.lei.organica:2019-10-01;24",
            source_id=1801,
            tipo_id=11,
            tipo_sigla="ELO",
            tipo_descricao="Emenda à Lei Orgânica",
            numero="24",
            ano=2019,
            data="2019-10-01",
            data_publicacao="2019-10-02",
            ementa="Emenda à Lei Orgânica com único registro sem identificação de turno.",
            url_norma="https://sapl.example.invalid/norma/1801",
            url_pdf=None,
            materia_id=114067,
        )
        vote_1913 = [
            {
                "id": 1913,
                "materia": 114067,
                "data_hora": "2019-09-23T19:00:00Z",
                "numero_votos_sim": 11,
                "numero_votos_nao": 0,
                "numero_votos_abstencoes": 0,
                "resultado_nome": "Aprovado",
                "resultado_natureza": "A",
            }
        ]
        for cfg in (
            {"membros": 13, "regras_por_tipo": {"ELO": "doisTercos"}},
            {
                "membros": 13,
                "regras_por_tipo": {"ELO": "doisTercos"},
                "turnos_por_tipo": {"ELO": 2},
            },
        ):
            report = evaluate_corpus_quorum(
                [elo], quorum_config=cfg, votacoes=vote_1913
            )
            rec = report["registros"][0]
            self.assertEqual(rec["status"], "desconhecido")
            self.assertEqual(rec["motivo"], "turnos_nao_identificados")
            self.assertEqual(rec["turnos_exigidos"], 2)
            self.assertEqual(report["resumo"]["atingiu"], 0)
            self.assertEqual(report["resumo"]["desconhecido"], 1)

            achados, _ = analyze_corpus(
                [elo], {}, quorum_config=cfg, votacoes=vote_1913
            )
            self.assertEqual(
                [a for a in achados if a.categoria == "quorum_insuficiente"], []
            )

    def test_explicit_one_round_override_and_contradictory_round_label_eligibility(
        self,
    ) -> None:
        elo_override = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:emenda.lei.organica:2024-10-01;30",
            source_id=1901,
            tipo_id=11,
            tipo_sigla="ELO",
            tipo_descricao="Emenda à Lei Orgânica",
            numero="30",
            ano=2024,
            data="2024-10-01",
            data_publicacao="2024-10-02",
            ementa="ELO com override explícito de 1 turno e voto de 1º turno aprovado.",
            url_norma="https://sapl.example.invalid/norma/1901",
            url_pdf=None,
            materia_id=9201,
        )
        vote_passing_1st = [
            {
                "id": 92011,
                "materia": 9201,
                "data_hora": "2024-09-25T19:00:00Z",
                "numero_votos_sim": 9,
                "numero_votos_nao": 4,
                "numero_votos_abstencoes": 0,
                "resultado_nome": "Aprovado em 1º turno",
                "resultado_natureza": "A",
            }
        ]
        cfg_one_round = {
            "membros": 13,
            "regras_por_tipo": {"ELO": "doisTercos"},
            "turnos_por_tipo": {"ELO": 1},
        }
        report_one = evaluate_corpus_quorum(
            [elo_override], quorum_config=cfg_one_round, votacoes=vote_passing_1st
        )
        self.assertEqual(report_one["registros"][0]["status"], "atingiu")
        self.assertEqual(report_one["registros"][0]["turnos_exigidos"], 1)

        # One-round policy + two records (passing 1º turno + failing approved 2º turno):
        # extra 2º turno label makes coverage ambiguous -> desconhecido, no finding, 0 summary count.
        two_records_one_round = [
            vote_passing_1st[0],
            {
                "id": 92014,
                "materia": 9201,
                "data_hora": "2024-09-26T19:00:00Z",
                "numero_votos_sim": 8,
                "numero_votos_nao": 5,
                "numero_votos_abstencoes": 0,
                "resultado_nome": "Aprovado em 2º turno",
                "resultado_natureza": "A",
            },
        ]
        report_one_two_recs = evaluate_corpus_quorum(
            [elo_override], quorum_config=cfg_one_round, votacoes=two_records_one_round
        )
        self.assertEqual(report_one_two_recs["registros"][0]["status"], "desconhecido")
        self.assertEqual(
            report_one_two_recs["registros"][0]["motivo"], "turnos_nao_identificados"
        )
        self.assertEqual(report_one_two_recs["resumo"]["insuficiente_aprovado"], 0)
        achados_one_two, summary_one_two = analyze_corpus(
            [elo_override],
            {},
            quorum_config=cfg_one_round,
            votacoes=two_records_one_round,
        )
        self.assertEqual(
            [a for a in achados_one_two if a.categoria == "quorum_insuficiente"], []
        )
        self.assertEqual(summary_one_two["quorum"]["insuficiente_aprovado"], 0)

        # Two required rounds + contradictory "turno único" approved record below threshold:
        # must stay desconhecido/turno_ausente with zero findings and zero insuficiente_aprovado.
        cfg_two_rounds = {
            "membros": 13,
            "regras_por_tipo": {"ELO": "doisTercos"},
            "turnos_por_tipo": {"ELO": 2},
        }
        vote_single_label = [
            {
                "id": 92012,
                "materia": 9201,
                "data_hora": "2024-09-26T19:00:00Z",
                "numero_votos_sim": 8,
                "numero_votos_nao": 5,
                "numero_votos_abstencoes": 0,
                "resultado_nome": "Aprovado em turno único",
                "resultado_natureza": "A",
            }
        ]
        report_contra = evaluate_corpus_quorum(
            [elo_override], quorum_config=cfg_two_rounds, votacoes=vote_single_label
        )
        self.assertEqual(report_contra["registros"][0]["status"], "desconhecido")
        self.assertEqual(report_contra["registros"][0]["motivo"], "turno_ausente")
        self.assertEqual(report_contra["resumo"]["insuficiente_aprovado"], 0)
        achados_contra, summary_contra = analyze_corpus(
            [elo_override], {}, quorum_config=cfg_two_rounds, votacoes=vote_single_label
        )
        self.assertEqual(
            [a for a in achados_contra if a.categoria == "quorum_insuficiente"], []
        )
        self.assertEqual(summary_contra["quorum"]["insuficiente_aprovado"], 0)

        # Contrast: identified 1º turno below threshold with missing 2º turno still emits a finding.
        vote_failing_1st = [
            {
                "id": 92013,
                "materia": 9201,
                "data_hora": "2024-09-27T19:00:00Z",
                "numero_votos_sim": 8,
                "numero_votos_nao": 5,
                "numero_votos_abstencoes": 0,
                "resultado_nome": "Aprovado em 1º turno",
                "resultado_natureza": "A",
            }
        ]
        achados_1st, summary_1st = analyze_corpus(
            [elo_override], {}, quorum_config=cfg_two_rounds, votacoes=vote_failing_1st
        )
        quorum_1st = [a for a in achados_1st if a.categoria == "quorum_insuficiente"]
        self.assertEqual(len(quorum_1st), 1)
        self.assertEqual(quorum_1st[0].payload["votacao_id"], 92013)
        self.assertEqual(summary_1st["quorum"]["insuficiente_aprovado"], 1)

    def test_incomplete_paginated_fetch_stays_desconhecido_live_and_after_cache_reload(
        self,
    ) -> None:
        lc = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2024-09-01;160",
            source_id=1701,
            tipo_id=2,
            tipo_sigla="LC",
            tipo_descricao="Lei Complementar",
            numero="160",
            ano=2024,
            data="2024-09-01",
            data_publicacao="2024-09-02",
            ementa="LC com falha na página 2 da coleta SAPL.",
            url_norma="https://sapl.example.invalid/norma/1701",
            url_pdf=None,
            materia_id=300,
        )
        config = {"membros": 13, "regras_por_tipo": {"LC": "maioriaAbsoluta"}}

        page1_url = f"{MCR_CONFIG.base_url}/api/sessao/registrovotacao/?format=json&materia=300&page_size=100"
        page2_url = f"{MCR_CONFIG.base_url}/api/sessao/registrovotacao/?format=json&materia=300&page=2"
        tipos_url = f"{MCR_CONFIG.base_url}/api/sessao/tiporesultadovotacao/?format=json&page_size=100"

        def fake_get_json(url: str, timeout: int = 30) -> dict:
            if url == tipos_url:
                return {
                    "results": [{"id": 1, "nome": "Aprovado", "natureza": "A"}],
                    "pagination": {"links": {"next": None}},
                }
            if url == page1_url:
                return {
                    "results": [
                        {
                            "id": 901,
                            "materia": 300,
                            "numero_votos_sim": 6,
                            "numero_votos_nao": 5,
                            "numero_votos_abstencoes": 0,
                            "tipo_resultado_votacao": 1,
                        }
                    ],
                    "pagination": {"links": {"next": page2_url}},
                }
            if url == page2_url:
                raise TimeoutError("page 2 timed out")
            raise AssertionError(f"Unexpected URL: {url}")

        with (
            mock.patch("scripts.sources.sapl._get_json", side_effect=fake_get_json),
            mock.patch("scripts.sources.sapl.time.sleep"),
        ):
            live_bundle = fetch_votacoes_materias(MCR_CONFIG, [300])

        self.assertEqual(live_bundle["incomplete_materia_ids"], [300])
        self.assertEqual(len(live_bundle["records"]), 1)
        self.assertEqual(len(live_bundle["errors"]), 1)

        live_report = evaluate_corpus_quorum(
            [lc], quorum_config=config, votacoes=live_bundle
        )
        self.assertEqual(live_report["registros"][0]["status"], "desconhecido")
        self.assertEqual(live_report["registros"][0]["motivo"], "coleta_incompleta")
        self.assertEqual(live_report["registros"][0]["registros_na_materia"], 1)

        live_achados, _ = analyze_corpus(
            [lc], {}, quorum_config=config, votacoes=live_bundle
        )
        self.assertEqual(
            [a for a in live_achados if a.categoria == "quorum_insuficiente"], []
        )

        with tempfile.TemporaryDirectory() as tmp:
            cache_path = Path(tmp) / "votacoes.json"
            save_votacoes_cache(live_bundle, cache_path)
            reloaded_bundle = load_votacoes_cache_data(cache_path)

        self.assertEqual(reloaded_bundle["incomplete_materia_ids"], [300])
        reloaded_report = evaluate_corpus_quorum(
            [lc], quorum_config=config, votacoes=reloaded_bundle
        )
        self.assertEqual(reloaded_report["registros"][0]["status"], "desconhecido")
        self.assertEqual(reloaded_report["registros"][0]["motivo"], "coleta_incompleta")

        reloaded_achados, _ = analyze_corpus(
            [lc], {}, quorum_config=config, votacoes=reloaded_bundle
        )
        self.assertEqual(
            [a for a in reloaded_achados if a.categoria == "quorum_insuficiente"], []
        )


if __name__ == "__main__":
    unittest.main()
