"""Offline deterministic unit tests for quorum rules and SAPL vote validation."""

from __future__ import annotations

import json
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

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
    fetch_votacoes_materias,
    load_catalog,
    load_votacoes_cache,
    save_votacoes_cache,
)

FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures" / "sapl" / "quorum"


class TestQuorumThresholdsAndEvaluator(unittest.TestCase):
    def test_boundaries_n12_and_n13(self) -> None:
        # n = 12: maioriaAbsoluta = 7, doisTercos = 8
        self.assertEqual(limiar_quorum("maioriaAbsoluta", 12), 7)
        self.assertEqual(limiar_quorum("doisTercos", 12), 8)
        self.assertEqual(evaluate_vote("maioriaAbsoluta", 12, {"sim": 7, "nao": 5})["status"], "atingiu")
        self.assertEqual(evaluate_vote("maioriaAbsoluta", 12, {"sim": 6, "nao": 6})["status"], "insuficiente")
        self.assertEqual(evaluate_vote("doisTercos", 12, {"sim": 8, "nao": 4})["status"], "atingiu")
        self.assertEqual(evaluate_vote("doisTercos", 12, {"sim": 7, "nao": 5})["status"], "insuficiente")

        # n = 13: maioriaAbsoluta = 7, doisTercos = 9
        self.assertEqual(limiar_quorum("maioriaAbsoluta", 13), 7)
        self.assertEqual(limiar_quorum("doisTercos", 13), 9)
        self.assertEqual(evaluate_vote("maioriaAbsoluta", 13, {"sim": 7, "nao": 6})["status"], "atingiu")
        self.assertEqual(evaluate_vote("maioriaAbsoluta", 13, {"sim": 6, "nao": 7})["status"], "insuficiente")
        self.assertEqual(evaluate_vote("doisTercos", 13, {"sim": 9, "nao": 4})["status"], "atingiu")
        self.assertEqual(evaluate_vote("doisTercos", 13, {"sim": 8, "nao": 5})["status"], "insuficiente")

    def test_abstentions_do_not_reduce_denominator_and_count_toward_total(self) -> None:
        # 6 sim, 2 nao, 5 abstencoes -> valid = 8, total = 13, threshold for n=13 is 7 -> insuficiente
        res = evaluate_vote("maioriaAbsoluta", 13, {"sim": 6, "nao": 2, "abstencoes": 5})
        self.assertEqual(res["status"], "insuficiente")
        self.assertEqual(res["votos_validos"], 8)
        self.assertEqual(res["total_registrado"], 13)

        # 6 sim, 2 nao, 6 abstencoes -> total = 14 > 13 -> dadosInvalidos
        bad = evaluate_vote("maioriaAbsoluta", 13, {"sim": 6, "nao": 2, "abstencoes": 6})
        self.assertEqual(bad["status"], "dadosInvalidos")
        self.assertEqual(bad["motivo"], "total_excede_membros")

    def test_rejects_bool_float_negative_and_zero_membership(self) -> None:
        for bad_membros in (0, -5, True, False, 13.0, "13"):
            res = evaluate_vote("maioriaAbsoluta", bad_membros, {"sim": 7, "nao": 0})
            self.assertEqual(res["status"], "dadosInvalidos", f"Expected invalid for membros={bad_membros!r}")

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
            self.assertEqual(res["status"], "dadosInvalidos", f"Expected invalid for {bad_record!r}")

    def test_unavailable_data_is_unknown_never_insuficiente(self) -> None:
        self.assertEqual(evaluate_vote("maioriaAbsoluta", 13, None)["status"], "desconhecido")
        self.assertEqual(evaluate_vote("maioriaAbsoluta", None, {"sim": 7, "nao": 5})["status"], "desconhecido")
        self.assertEqual(evaluate_vote(None, 13, {"sim": 7, "nao": 5})["status"], "desconhecido")
        self.assertEqual(evaluate_vote("maioriaAbsoluta", 13, {"sim": None, "nao": 5})["status"], "desconhecido")
        self.assertEqual(evaluate_vote("maioriaAbsoluta", 13, {"sim": 7, "nao": None})["status"], "desconhecido")


class TestQuorumFixturesAndSaplCache(unittest.TestCase):
    def test_fixtures_corpus_evaluation_and_report(self) -> None:
        catalog = load_catalog(FIXTURES_DIR / "catalog.json")
        # Legacy entry without materia_id key must load cleanly with None
        self.assertIsNone(catalog[-1].materia_id)

        config = load_quorum_config(FIXTURES_DIR / "quorum_config.json")
        votacoes = load_votacoes_cache(FIXTURES_DIR / "votacoes.json")

        self.assertEqual(select_materia_ids_for_quorum(catalog, config), [9001, 9002, 9003, 9004, 9005])

        report = evaluate_corpus_quorum(catalog, quorum_config=config, votacoes=votacoes)
        by_norma = {r["norma"]: r for r in report["registros"]}

        # LC 150/2024: 7 sim >= 7 -> atingiu
        self.assertEqual(by_norma["LC 150/2024"]["status"], "atingiu")
        self.assertEqual(by_norma["LC 150/2024"]["votos_validos"], 11)
        self.assertEqual(by_norma["LC 150/2024"]["total_registrado"], 13)

        # LC 151/2024: 6 sim < 7 and approved -> insuficiente + aprovado_sapl=True
        self.assertEqual(by_norma["LC 151/2024"]["status"], "insuficiente")
        self.assertTrue(by_norma["LC 151/2024"]["aprovado_sapl"])

        # ELO 25/2024: two rounds (sim=5 then sim=8); must NOT sum (5+8=13); latest round sim=8 < 9 -> insuficiente
        self.assertEqual(by_norma["ELO 25/2024"]["status"], "insuficiente")
        self.assertEqual(by_norma["ELO 25/2024"]["votacao_id"], 7004)
        self.assertEqual(by_norma["ELO 25/2024"]["sim"], 8)
        self.assertEqual(by_norma["ELO 25/2024"]["registros_na_materia"], 2)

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
                    {"id": 10, "materia": 100, "numero_votos_sim": 7, "numero_votos_nao": 4, "tipo_resultado_votacao": 1},
                ],
                "pagination": {
                    "links": {
                        "next": f"http://sapl.marechalcandidorondon.pr.leg.br/api/sessao/registrovotacao/?format=json&materia=100&page=2",
                    }
                },
            },
            f"{MCR_CONFIG.base_url}/api/sessao/registrovotacao/?format=json&materia=100&page=2": {
                "results": [
                    # Duplicate of id=10 must be deduplicated
                    {"id": 10, "materia": 100, "numero_votos_sim": 7, "numero_votos_nao": 4, "tipo_resultado_votacao": 1},
                    {"id": 11, "materia": 100, "numero_votos_sim": 8, "numero_votos_nao": 3, "tipo_resultado_votacao": 1},
                ],
                "pagination": {"links": {"next": None}},
            },
        }

        def fake_get_json(url: str, timeout: int = 30) -> dict:
            if "materia=200" in url:
                raise urllib.error.URLError("offline test failure")
            return pages[url]

        with mock.patch("scripts.sources.sapl._get_json", side_effect=fake_get_json), mock.patch(
            "scripts.sources.sapl.time.sleep"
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


if __name__ == "__main__":
    unittest.main()
