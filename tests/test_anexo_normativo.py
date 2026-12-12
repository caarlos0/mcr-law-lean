"""Unit tests for the BrLaw Python pipeline."""

from __future__ import annotations

import json
import tempfile
import unittest
from dataclasses import asdict
from pathlib import Path

from scripts.gen_lean import generate_lean
from scripts.gen_site import (
    _index_lean_theorems,
)
from scripts.sources.sapl import NormaMeta
from tests._fixtures import (
    _make_meta,
    _run_fixture,
)


class TestAnexoNormativoAusente(unittest.TestCase):
    def test_true_positive_emits_verified_finding_and_lean_proof(self) -> None:
        meta = _make_meta(
            4467, "LO", "4467", "2012-06-27", data_publicacao="2012-06-28"
        )
        text = (
            "Art. 1º Os valores das diárias constam no Anexo I da presente Lei.\n"
            "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
            "Gabinete do Prefeito do Município de Marechal Cândido Rondon, em 27 de junho de 2012.\n"
            "MOACIR LUIZ FROEHLICH\nPrefeito\n"
        )
        achados, _ = _run_fixture([(meta, text)])
        matched = [a for a in achados if a.categoria == "anexo_normativo_ausente"]
        self.assertEqual(len(matched), 1)
        f = matched[0]
        self.assertEqual(f.extracao, "verificada_no_kernel")
        self.assertEqual(f.artigo, 1)
        self.assertEqual(f.payload["anexo"], "ANEXO I")
        self.assertEqual(len(f.evidencias), 2)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            achados_path = root / "achados.json"
            achados_path.write_text(
                json.dumps([asdict(f)], ensure_ascii=False), encoding="utf-8"
            )
            n = generate_lean(achados_path, root, module_name="Mcr")
            self.assertEqual(n, 1)
            lean_src = (root / "BrLaw" / "Achados" / "Mcr.lean").read_text(
                encoding="utf-8"
            )
            self.assertIn("AnexoNormativoAusenteConfere", lean_src)
            self.assertIn("decide +kernel", lean_src)

    def test_long_closings_split_proofs_below_the_finding_limit(self) -> None:
        text = (
            "Art. 1º Os cargos constam no Anexo I desta Lei.\n"
            "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
            "Gabinete do Prefeito, em 15 de junho de 2020.\n"
            "FULANO DE TAL\nPrefeito\n" + "Secretaria Municipal de Administração\n" * 10
        )
        findings, _ = _run_fixture(
            [(_make_meta(i, "LO", str(i), "2020-06-15"), text) for i in range(1, 17)]
        )
        rows = [asdict(a) for a in findings if a.categoria == "anexo_normativo_ausente"]
        self.assertEqual(len(rows), 16)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "achados.json"
            path.write_text(json.dumps(rows), encoding="utf-8")
            self.assertEqual(generate_lean(path, root), len(rows))
            shards = list((root / "BrLaw" / "Achados").glob("*.lean"))
            self.assertGreater(len(shards), 1)
            for shard in shards:
                self.assertIn("trechoPartes := [", shard.read_text(encoding="utf-8"))
            self.assertEqual(
                set(_index_lean_theorems(root)), {row["teorema"] for row in rows}
            )

    def test_guardrails_reject_non_violations(self) -> None:
        base_meta = _make_meta(
            5001, "LO", "5001", "2020-05-10", data_publicacao="2020-05-11"
        )
        cases = [
            (
                "ocr_anexo_il_present",
                base_meta,
                "Art. 1º Conforme o Anexo II desta Lei.\n"
                "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
                "Gabinete do Prefeito, em 10 de maio de 2020.\nFULANO\nPrefeito\n\nANEXO Il\nMETAS\n",
            ),
            (
                "quoted_amendment",
                base_meta,
                "Art. 1º O art. 240 da Lei Complementar nº 26/2002 passa a vigorar com a seguinte redação:\n"
                '"Art. 240 O imposto segue o Anexo II desta Lei."\n'
                "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
                "Gabinete do Prefeito, em 10 de maio de 2020.\nFULANO\nPrefeito\n",
            ),
            (
                "unquoted_amendment_after_seguinte_redacao",
                base_meta,
                "Art. 1º O art. 8º da Lei nº 5.381/2022 passa a vigorar com a seguinte redação:\n"
                "Art. 8º As gratificações são distribuídas na forma do Anexo Unico, desta lei:\n"
                "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
                "Gabinete do Prefeito, em 10 de maio de 2020.\nFULANO\nPrefeito\n",
            ),
            (
                "ocr_dropped_opening_quote_amendment",
                base_meta,
                "Art. 4º O § 2º da Lei nº 4.000/2009 passa a vigorar:\n"
                "(...)\n"
                '§ 2º O valor segue a tabela constante do Anexo III, da presente lei."\n'
                "Art. 5º Esta Lei entra em vigor na data de sua publicação.\n"
                "Gabinete do Prefeito, em 10 de maio de 2020.\nFULANO\nPrefeito\n",
            ),
            (
                "separate_download_link",
                base_meta,
                "Art. 1º Conforme o Anexo I desta Lei.\n"
                "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
                "Gabinete do Prefeito, em 10 de maio de 2020.\nFULANO\nPrefeito\n"
                "Download: Anexo - Lei 5001/2020\n",
            ),
            (
                "trailing_demonstrativos_after_signature",
                base_meta,
                "Art. 1º Conforme o Anexo I desta Lei.\n"
                "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
                "Gabinete do Prefeito, em 10 de maio de 2020.\nFULANO\nPrefeito\n"
                "DEMONSTRATIVOS FISCAIS\nReceita Corrente: R$ 1.000.000,00\n",
            ),
            (
                "missing_signature_truncated",
                base_meta,
                "Art. 1º Conforme o Anexo I desta Lei.\n"
                "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n",
            ),
            (
                "external_annex_with_desta_lei_in_clause",
                base_meta,
                "Art. 1º O Anexo I previsto no Decreto nº 123/2020 aplica-se à execução desta Lei.\n"
                "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
                "Gabinete do Prefeito, em 10 de maio de 2020.\nFULANO\nPrefeito\n",
            ),
            (
                "sapl_separate_annex_metadata",
                base_meta,
                "Art. 1º Conforme o Anexo I desta Lei.\n"
                "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
                "Gabinete do Prefeito, em 10 de maio de 2020.\nFULANO\nPrefeito\n",
            ),
        ]
        for name, meta, txt in cases:
            with self.subTest(case=name):
                if name == "sapl_separate_annex_metadata":
                    meta = NormaMeta(**asdict(base_meta))
                    meta.anexos = ["https://sapl.example.org/media/anexo1.pdf"]  # type: ignore[attr-defined]
                achados, _ = _run_fixture([(meta, txt)])
                matched = [
                    a for a in achados if a.categoria == "anexo_normativo_ausente"
                ]
                self.assertEqual(matched, [], f"{name} unexpectedly emitted {matched}")

    def test_gen_lean_validation_rejects_bad_anexo_evidences(self) -> None:
        from scripts.gen_lean import _validate_item_evidence

        def _ev(papel: str, trecho: str) -> dict:
            return {
                "papel": papel,
                "tipo_fonte": "texto_extraido",
                "source_id": 5001,
                "trecho_exato": trecho,
                "inicio": 0,
                "fim": len(trecho),
                "linha_inicio": 1,
                "linha_fim": 1,
                "sha256": "0" * 64,
            }

        bad_cases = [
            {
                "id": "MCR-90001",
                "categoria": "anexo_normativo_ausente",
                "extracao": "verificada_no_kernel",
                "payload": {"anexo": "ANEXO I", "anexos_presentes": ["ANEXO I"]},
                "evidencias": [
                    _ev("anexo_ref", "Anexo I desta Lei"),
                    _ev("fecho_completo", "Esta Lei entra em vigor. Prefeito"),
                ],
            },
            {
                "id": "MCR-90002",
                "categoria": "anexo_normativo_ausente",
                "extracao": "verificada_no_kernel",
                "payload": {"anexo": "ANEXO I", "anexos_presentes": []},
                "evidencias": [
                    _ev("anexo_ref", "Anexo I da Lei 4320/1964"),
                    _ev("fecho_completo", "Esta Lei entra em vigor. Prefeito"),
                ],
            },
            {
                "id": "MCR-90003",
                "categoria": "anexo_normativo_ausente",
                "extracao": "verificada_no_kernel",
                "payload": {"anexo": "ANEXO I", "anexos_presentes": []},
                "evidencias": [
                    _ev("anexo_ref", "Anexo I desta Lei"),
                    _ev(
                        "fecho_completo",
                        "Esta Lei entra em vigor. Prefeito (Segue / Fls. 03)",
                    ),
                ],
            },
        ]
        for row in bad_cases:
            with self.subTest(id=row["id"]):
                with self.assertRaises(ValueError):
                    _validate_item_evidence(row)

    def test_partial_annex_publication_reports_only_missing_sibling(self) -> None:
        meta = _make_meta(
            5002, "LO", "5002", "2020-06-15", data_publicacao="2020-06-16"
        )
        text = (
            "Art. 1º Os cargos constam no Anexo I desta Lei.\n"
            "Art. 2º Os vencimentos constam no Anexo II desta Lei.\n"
            "Art. 3º Esta Lei entra em vigor na data de sua publicação.\n"
            "Gabinete do Prefeito do Município de Marechal Cândido Rondon, em 15 de junho de 2020.\n"
            "FULANO DE TAL\nPrefeito\n\n"
            "ANEXO I\nQUADRO DE CARGOS\n" + ("Cargo efetivo - 40h\n" * 40)
        )
        achados, _ = _run_fixture([(meta, text)])
        matched = [a for a in achados if a.categoria == "anexo_normativo_ausente"]
        self.assertEqual([a.payload["anexo"] for a in matched], ["ANEXO II"])
        self.assertEqual(matched[0].extracao, "verificada_no_kernel")
        self.assertEqual(matched[0].payload["anexos_presentes"], ["ANEXO I"])
        self.assertEqual(matched[0].artigo, 2)

    def test_both_annexes_present_with_inline_title_heading_emits_no_finding(
        self,
    ) -> None:
        meta = _make_meta(
            5003, "LO", "5003", "2020-06-15", data_publicacao="2020-06-16"
        )
        text = (
            "Art. 1º Os cargos constam no Anexo I desta Lei.\n"
            "Art. 2º Os vencimentos constam no Anexo II desta Lei.\n"
            "Art. 3º Esta Lei entra em vigor na data de sua publicação.\n"
            "Gabinete do Prefeito do Município de Marechal Cândido Rondon, em 15 de junho de 2020.\n"
            "FULANO DE TAL\nPrefeito\n\n"
            "ANEXO I\nQUADRO DE CARGOS\n"
            + ("Cargo efetivo - 40h\n" * 40)
            + "\nANEXO II QUADRO DE VENCIMENTOS\nProfessor R$ 4.000,00\n"
        )
        achados, _ = _run_fixture([(meta, text)])
        matched = [a for a in achados if a.categoria == "anexo_normativo_ausente"]
        self.assertEqual(matched, [])

    def test_gen_lean_validation_rejects_unbound_self_ref_clause(self) -> None:
        from scripts.gen_lean import _validate_item_evidence

        trecho = (
            "O Anexo I previsto no Decreto nº 123/2020 aplica-se à execução desta Lei."
        )
        fecho = "Art. 2º Esta Lei entra em vigor na data de sua publicação. Prefeito"
        row = {
            "id": "MCR-90004",
            "categoria": "anexo_normativo_ausente",
            "extracao": "verificada_no_kernel",
            "payload": {"anexo": "ANEXO I", "anexos_presentes": []},
            "evidencias": [
                {
                    "papel": "anexo_ref",
                    "tipo_fonte": "texto_extraido",
                    "source_id": 5001,
                    "trecho_exato": trecho,
                    "inicio": 0,
                    "fim": len(trecho),
                    "linha_inicio": 1,
                    "linha_fim": 1,
                    "sha256": "0" * 64,
                },
                {
                    "papel": "fecho_completo",
                    "tipo_fonte": "texto_extraido",
                    "source_id": 5001,
                    "trecho_exato": fecho,
                    "inicio": 100,
                    "fim": 100 + len(fecho),
                    "linha_inicio": 2,
                    "linha_fim": 3,
                    "sha256": "0" * 64,
                },
            ],
        }
        with self.assertRaises(ValueError):
            _validate_item_evidence(row)


if __name__ == "__main__":
    unittest.main()
