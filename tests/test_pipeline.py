"""Unit tests for the BrLaw Python pipeline."""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.analyze import (
    analyze_corpus,
    canonical_catalog_record,
    resolve_catalog_evidence,
    resolve_vote_evidence,
    write_results,
)
from scripts.categorize import categorize_law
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
from scripts.extract_text import has_ocr_noise, is_placeholder_text, looks_like_bad_ocr
from scripts.gen_lean import generate_lean
from scripts.gen_site import CATEGORY_META, _fnv1a32, generate_catalog_assets, generate_site
from scripts.parse_norma import parse_norma_text
from scripts.sources.sapl import NormaMeta, save_catalog, save_votacoes_cache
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
            self.assertIn("BrLaw.Evidencia.DataExtraidaConfere", lean_code)
            self.assertIn("BrLaw.Evidencia.RegraSobreDadosExtraidos", lean_code)
            self.assertIn(".normaRevogada", lean_code)
            self.assertIn(".artigoInexistente", lean_code)

            site_rows = generate_site(out_dir, root / "docs" / "index.html")
            self.assertEqual(site_rows, len(achados))
            html = (root / "docs" / "index.html").read_text(encoding="utf-8")
            self.assertIn("law-data", html)
            self.assertIn("BrLaw/Achados/Mcr.lean#L", html)
            self.assertIn("remissao_norma_revogada", html)
            self.assertIn("verificada_no_kernel", html)
            self.assertIn("evidence-quote", html)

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

    def test_quorum_integration_findings_lean_and_site(self) -> None:
        lc_fail_approved = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2024-04-12;151",
            source_id=1501,
            tipo_id=2,
            tipo_sigla="LC",
            tipo_descricao="Lei Complementar",
            numero="151",
            ano=2024,
            data="2024-04-12",
            data_publicacao="2024-04-13",
            ementa="LC aprovada abaixo do quórum.",
            url_norma="https://sapl.example.invalid/norma/1501",
            url_pdf=None,
            materia_id=9002,
        )
        lc_fail_rejected = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2024-04-15;152",
            source_id=1502,
            tipo_id=2,
            tipo_sigla="LC",
            tipo_descricao="Lei Complementar",
            numero="152",
            ano=2024,
            data="2024-04-15",
            data_publicacao="2024-04-16",
            ementa="LC rejeitada abaixo do quórum (não deve gerar achado).",
            url_norma="https://sapl.example.invalid/norma/1502",
            url_pdf=None,
            materia_id=9006,
        )
        lc_invalid = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2024-06-01;153",
            source_id=1503,
            tipo_id=2,
            tipo_sigla="LC",
            tipo_descricao="Lei Complementar",
            numero="153",
            ano=2024,
            data="2024-06-01",
            data_publicacao="2024-06-02",
            ementa="LC com contagem inválida (não deve gerar achado).",
            url_norma="https://sapl.example.invalid/norma/1503",
            url_pdf=None,
            materia_id=9004,
        )
        lc_missing = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei.complementar:2024-07-01;154",
            source_id=1504,
            tipo_id=2,
            tipo_sigla="LC",
            tipo_descricao="Lei Complementar",
            numero="154",
            ano=2024,
            data="2024-07-01",
            data_publicacao="2024-07-02",
            ementa="LC sem registro de votação (desconhecido, não gera achado).",
            url_norma="https://sapl.example.invalid/norma/1504",
            url_pdf=None,
            materia_id=9005,
        )

        quorum_config = {"membros": 13, "regras_por_tipo": {"LC": "maioriaAbsoluta"}}
        votacoes = [
            {
                "id": 7002,
                "materia": 9002,
                "numero_votos_sim": 6,
                "numero_votos_nao": 5,
                "numero_votos_abstencoes": 1,
                "resultado_nome": "Aprovado",
                "resultado_natureza": "A",
            },
            {
                "id": 7006,
                "materia": 9006,
                "numero_votos_sim": 4,
                "numero_votos_nao": 8,
                "numero_votos_abstencoes": 0,
                "resultado_nome": "Rejeitado",
                "resultado_natureza": "R",
            },
            {
                "id": 7005,
                "materia": 9004,
                "numero_votos_sim": 8,
                "numero_votos_nao": 4,
                "numero_votos_abstencoes": 2,
                "resultado_nome": "Aprovado",
                "resultado_natureza": "A",
            },
        ]

        achados, summary = analyze_corpus(
            [lc_fail_approved, lc_fail_rejected, lc_invalid, lc_missing],
            {},
            quorum_config=quorum_config,
            votacoes=votacoes,
        )
        quorum_achados = [a for a in achados if a.categoria == "quorum_insuficiente"]
        self.assertEqual(len(quorum_achados), 1)
        qa = quorum_achados[0]
        self.assertEqual(qa.norma_origem, "LC 151/2024")
        self.assertEqual(summary["quorum"]["insuficiente"], 2)
        self.assertEqual(summary["quorum"]["insuficiente_aprovado"], 1)
        self.assertEqual(summary["quorum"]["dadosInvalidos"], 1)
        self.assertEqual(summary["quorum"]["desconhecido"], 1)

        ev_by_papel = {ev.papel: ev for ev in qa.evidencias}
        self.assertEqual(set(ev_by_papel.keys()), {"norma_quorum", "votacao_sapl", "config_quorum"})
        vote_ev = ev_by_papel["votacao_sapl"]
        cfg_ev = ev_by_papel["config_quorum"]
        self.assertEqual(vote_ev.tipo_fonte, "votacao_sapl")
        self.assertEqual(vote_ev.snapshot, "votacoes.json?id=7002")
        self.assertEqual(cfg_ev.tipo_fonte, "config_quorum")
        self.assertEqual(cfg_ev.snapshot, "quorum_config.json")
        cfg_parsed = json.loads(cfg_ev.trecho_exato)
        self.assertEqual(cfg_parsed["membros"], 13)
        self.assertEqual(cfg_parsed["regras_por_tipo"]["LC"], "maioriaAbsoluta")

        # Changing the vote counts must change the cited vote evidence and its hash.
        votacoes_alt = json.loads(json.dumps(votacoes))
        votacoes_alt[0]["numero_votos_sim"] = 5
        votacoes_alt[0]["numero_votos_nao"] = 6
        achados_alt, _ = analyze_corpus(
            [lc_fail_approved],
            {},
            quorum_config=quorum_config,
            votacoes=votacoes_alt,
        )
        vote_ev_alt = next(
            ev
            for a in achados_alt
            if a.categoria == "quorum_insuficiente"
            for ev in a.evidencias
            if ev.papel == "votacao_sapl"
        )
        self.assertNotEqual(vote_ev.sha256, vote_ev_alt.sha256)
        self.assertNotEqual(vote_ev.trecho_exato, vote_ev_alt.trecho_exato)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            votacoes_path = root / "votacoes.json"
            save_votacoes_cache(votacoes, votacoes_path)
            resolved_json, resolved_rec = resolve_vote_evidence(votacoes_path, vote_ev)
            self.assertEqual(resolved_json, vote_ev.trecho_exato)
            self.assertEqual(resolved_rec["id"], 7002)
            self.assertEqual(resolved_rec["numero_votos_sim"], qa.payload["sim"])
            self.assertEqual(resolved_rec["numero_votos_nao"], qa.payload["nao"])
            self.assertEqual(resolved_rec["numero_votos_abstencoes"], qa.payload["abstencoes"])

            out_dir = root / "resultados"
            write_results(achados, summary, out_dir)
            n = generate_lean(out_dir / "achados.json", root, module_name="Mcr")
            self.assertEqual(n, 1)
            lean_code = (root / "BrLaw" / "Achados" / "Mcr.lean").read_text(encoding="utf-8")
            self.assertIn("import BrLaw.Quorum", lean_code)
            self.assertIn("tipoFonte := .votacaoSapl", lean_code)
            self.assertIn("tipoFonte := .configQuorum", lean_code)
            self.assertIn("votacoes.json?id=7002", lean_code)
            self.assertIn(
                "(BrLaw.Quorum.avaliar .maioriaAbsoluta (some 13) (some ⟨6, 5, 1⟩) = .insuficiente) := by decide +kernel",
                lean_code,
            )

            site_rows = generate_site(out_dir, root / "docs" / "index.html")
            self.assertEqual(site_rows, 1)
            html = (root / "docs" / "index.html").read_text(encoding="utf-8")
            self.assertIn("quorum_insuficiente", html)
            self.assertIn("Quórum insuficiente", html)

    def _mk_meta(self, sid: int, data: str = "2024-06-15", ano: int = 2024) -> NormaMeta:
        return NormaMeta(
            urn=f"urn:lex:br;parana;marechal.candido.rondon:municipal:lei:{data};{sid}",
            source_id=sid,
            tipo_id=1,
            tipo_sigla="LO",
            tipo_descricao="Lei Ordinária",
            numero=str(sid),
            ano=ano,
            data=data,
            data_publicacao=data,
            ementa=f"Norma sintética {sid}",
            url_norma=f"https://example.org/norma/{sid}",
            url_pdf=None,
        )

    def test_lc95_article_formatting(self) -> None:
        cases = [
            (
                "valid_transition_and_suffixes",
                "Art. 1º Um.\nArt. 8° Oito.\nArt. 9º Nove.\nArt. 9º-A Nove A.\nArt. 10. Dez.\nArt. 10-A. Dez A.\n",
                "2024-06-15",
                [],
            ),
            (
                "invalid_art9_and_art10_and_prefix",
                "Artigo 1º Um.\nArt. 9. Nove sem ordinal.\nArt. 9-A. Nove A sem ordinal.\nArt. 10º Dez com ordinal.\nArt. 10º-A Dez A com ordinal.\n",
                "2024-06-15",
                [
                    (1, False, True),
                    (9, True, False),
                    (9, True, False),
                    (10, True, True),
                    (10, True, True),
                ],
            ),
            (
                "suspect_ocr_o_skipped",
                "Art. 1o Um OCR.\nArt. 9o Nove OCR.\nArt. 10o Dez OCR.\nArt. 11 O. Cento e dez OCR.\n",
                "2024-06-15",
                [],
            ),
            (
                "pre_lc95_skipped",
                "Artigo 1º Um.\nArt. 9. Nove.\nArt. 10º Dez.\n",
                "1995-05-10",
                [],
            ),
        ]
        for name, text, data, expected in cases:
            with self.subTest(name=name):
                meta = self._mk_meta(700, data=data, ano=int(data[:4]))
                achados, _ = analyze_corpus([meta], {meta.urn: parse_norma_text(text)})
                fmts = [
                    (a.payload["numero"], a.payload["usa_prefixo_art"], a.payload["usa_ordinal"])
                    for a in achados
                    if a.categoria == "formatacao_artigo_lc95"
                ]
                self.assertEqual(fmts, expected)

    def test_lc95_article_gaps_vetoed_suffixes_and_duplicates(self) -> None:
        cases = [
            (
                "gap_detected",
                "Art. 1º Um.\nArt. 2º Dois.\nArt. 4º Quatro.\n",
                [(200, 400)],
            ),
            (
                "vetoed_slot_no_gap",
                "Art. 1º Um.\nArt. 2º (Vetado).\nArt. 3º Três.\n",
                [],
            ),
            (
                "suffix_insertion_no_gap",
                "Art. 1º Um.\nArt. 2º Dois.\nArt. 2º-A Dois A.\nArt. 3º Três.\n",
                [],
            ),
            (
                "ocr_placeholder_and_ellipsis_suppress_gap",
                "Art. 1º Um.\n...\nArt. 4º Quatro.\n",
                [],
            ),
            (
                "ocr_noise_suppressed_while_clean_gap_kept",
                "Art. 1º Um.\nArt. r Dois corrompido.\nArt. 3º Três.\n",
                [],
            ),
            (
                "consolidated_history_suppresses_gap",
                "Art. 1º Um. (Redação dada pela Lei nº 100/2020)\nArt. 3º Três.\n",
                [],
            ),
        ]
        for name, text, expected_gaps in cases:
            with self.subTest(name=name):
                meta = self._mk_meta(710)
                achados, _ = analyze_corpus([meta], {meta.urn: parse_norma_text(text)})
                gaps = [
                    (a.payload["anterior"], a.payload["posterior"])
                    for a in achados
                    if a.categoria == "salto_numeracao_artigo"
                ]
                self.assertEqual(gaps, expected_gaps)

        # Split OCR noise from absence: clean gap must NOT be treated as OCR noise
        clean_gap = "Art. 1º Um.\nArt. 2º Dois.\nArt. 3º Três.\nArt. 5º Cinco.\n"
        self.assertFalse(has_ocr_noise(clean_gap))
        self.assertTrue(looks_like_bad_ocr(clean_gap))

    def test_lc95_lone_numbered_paragraph(self) -> None:
        cases = [
            (
                "lone_par1_flagged",
                "Art. 1º Caput.\n§ 1º Único parágrafo numerado.\nArt. 2º Vigência.\n",
                [100],
            ),
            (
                "paragrafo_unico_ok",
                "Art. 1º Caput.\nParágrafo único. Correto.\nArt. 2º Vigência.\n",
                [],
            ),
            (
                "surviving_par2_with_par1_revoked_ok",
                "Art. 1º Caput.\n§ 1º (Revogado).\n§ 2º Sobrevivente.\nArt. 2º Vigência.\n",
                [],
            ),
            (
                "two_active_paragraphs_ok",
                "Art. 1º Caput.\n§ 1º Primeiro.\n§ 2º Segundo.\n",
                [],
            ),
        ]
        for name, text, expected_arts in cases:
            with self.subTest(name=name):
                meta = self._mk_meta(720)
                achados, _ = analyze_corpus([meta], {meta.urn: parse_norma_text(text)})
                lone = [a.artigo for a in achados if a.categoria == "paragrafo_unico_numerado"]
                self.assertEqual(lone, expected_arts)

    def test_lc95_child_scopes_paragraphs_incisos_alineas_and_orphans(self) -> None:
        # Distinct parents reuse labels without colliding; orphan alíneas do not attach to prior inciso;
        # duplicate article occurrences stay separate; noncanonical Roman incisos rejected.
        text = """
Art. 1º Primeiro artigo:
I - inciso um;
a) alínea a;
b) alínea b;
b) alínea b duplicada;
d) alínea d com salto;
II - inciso dois;
II - inciso dois duplicado;
IV - inciso quatro com salto.
§ 1º Primeiro parágrafo:
a) alínea órfã antes de inciso não deve anexar ao inciso IV do caput;
I - inciso um do parágrafo;
II-A - inciso dois A (sufixo não gera salto);
III - inciso três do parágrafo.
§ 1º Primeiro parágrafo duplicado.
§ 3º Terceiro parágrafo com salto.
Art. 2º Primeiro Art. 2º:
I - inciso um;
II - inciso dois.
Art. 2º Segundo Art. 2º (não mesclar filhos com o primeiro):
I - inciso um do segundo Art. 2º;
II - inciso dois do segundo Art. 2º.
Art. 3º Inciso romano não canônico:
I - primeiro;
IIII - inválido;
III - terceiro.
"""
        meta = self._mk_meta(730)
        parsed = parse_norma_text(text)

        # Verify orphan alínea did NOT attach to Art. 1º caput inciso IV
        art1_occ = parsed.artigo_ocorrencias[0]
        self.assertEqual(art1_occ.incisos[-1].desig, 400)
        self.assertEqual(art1_occ.incisos[-1].alineas, [])

        # Verify Art. 3º rejected IIII and flagged unparsed inciso
        art3_occ = parsed.artigo_ocorrencias[-1]
        self.assertEqual([i.desig for i in art3_occ.incisos], [100, 300])
        self.assertTrue(art3_occ.has_unparsed_inciso)

        achados, summary = analyze_corpus([meta], {meta.urn: parsed})
        by_cat: dict[str, list] = {}
        for a in achados:
            by_cat.setdefault(a.categoria, []).append(a)

        self.assertIn("numeracao_duplicada", by_cat)
        self.assertEqual(len(by_cat.get("paragrafo_duplicado", [])), 1)
        self.assertEqual(len(by_cat.get("salto_numeracao_paragrafo", [])), 1)
        # Only Art. 1º caput has duplicate/gap incisos; Art. 1º § 1º (I, II-A, III), Art. 2º occurrences,
        # and Art. 3º (unparsed IIII) must not produce false findings.
        self.assertEqual(len(by_cat.get("inciso_duplicado", [])), 1)
        self.assertEqual(len(by_cat.get("salto_numeracao_inciso", [])), 1)
        self.assertEqual(len(by_cat.get("alinea_duplicada", [])), 1)
        self.assertEqual(len(by_cat.get("salto_numeracao_alinea", [])), 1)

        # End-to-end JSON -> Lean -> dashboard verification for all new categories,
        # including a wrapped article heading ("Artigo\n7º") that must stay on one Lean comment line.
        full_text = (
            text
            + "\nArt. 4. Artigo 4 sem ordinal.\n"
            + "§ 1º Único parágrafo numerado.\n"
            + "Art. 6º Salto de artigo.\n"
            + "Artigo\n7º Cabeçalho quebrado em duas linhas.\n"
        )
        meta_full = self._mk_meta(731)
        achados_full, summary_full = analyze_corpus([meta_full], {meta_full.urn: parse_norma_text(full_text)})
        expected_new_cats = {
            "formatacao_artigo_lc95",
            "salto_numeracao_artigo",
            "paragrafo_unico_numerado",
            "paragrafo_duplicado",
            "salto_numeracao_paragrafo",
            "inciso_duplicado",
            "salto_numeracao_inciso",
            "alinea_duplicada",
            "salto_numeracao_alinea",
        }
        found_cats = {a.categoria for a in achados_full}
        self.assertTrue(expected_new_cats.issubset(found_cats), f"Missing: {expected_new_cats - found_cats}")
        for cat in expected_new_cats:
            self.assertIn(cat, CATEGORY_META)
        for a in achados_full:
            self.assertNotIn("\n", a.detalhe)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "resultados"
            write_results(achados_full, summary_full, out_dir)
            n = generate_lean(out_dir / "achados.json", root, module_name="Mcr")
            self.assertEqual(n, len(achados_full))
            lean_code = (root / "BrLaw" / "Achados" / "Mcr.lean").read_text(encoding="utf-8")
            self.assertIn("BrLaw.Regras.formatacaoArtigoLC95Valida", lean_code)
            self.assertIn("BrLaw.Regras.paragrafoNumeradoIsolado", lean_code)
            self.assertIn("BrLaw.duplicados", lean_code)
            self.assertIn("BrLaw.saltos", lean_code)
            self.assertIn("Artigo 7º", lean_code)
            self.assertEqual(lean_code.count(":= by decide +kernel"), len(achados_full))
            for line in lean_code.splitlines():
                stripped = line.strip()
                if not stripped:
                    continue
                self.assertFalse(
                    stripped.startswith("7º"),
                    f"Wrapped heading escaped Lean comment: {line!r}",
                )

            site_rows = generate_site(out_dir, root / "docs" / "index.html")
            self.assertEqual(site_rows, len(achados_full))
            html = (root / "docs" / "index.html").read_text(encoding="utf-8")
            for cat in expected_new_cats:
                self.assertIn(cat, html)

    def test_lc95_spaced_paragraph_suffix(self) -> None:
        text = (
            "Art. 1º Disposição principal.\n"
            "§ 1º Primeiro.\n"
            "§ 1º - A Acrescido.\n"
            "§ 2º Segundo.\n"
        )
        parsed = parse_norma_text(text)
        self.assertEqual(parsed.artigos[0].paragrafos, [100, 101, 200])
        self.assertEqual([p.desig for p in parsed.artigo_ocorrencias[0].paragrafos], [100, 101, 200])

        meta = self._mk_meta(732)
        achados, _ = analyze_corpus([meta], {meta.urn: parsed})
        cats = [a.categoria for a in achados]
        self.assertNotIn("paragrafo_duplicado", cats)
        self.assertNotIn("salto_numeracao_paragrafo", cats)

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

    def test_evidence_spans_hashes_and_catalog_pointers(self) -> None:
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
            ementa="Norma base com acentuação",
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
            ementa="Primeira revogação",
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
            ementa="Lei ordinária com múltiplos defeitos",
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
            ementa="Lei futura",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/5400",
            url_pdf=None,
        )

        texts = {
            lc_base.urn: "Art. 1º Base.\nArt. 2º (Revogado)\n",
            lc_rep1.urn: "Art. 1º Fica revogada a Lei Complementar nº 10/2010.\n",
            lo_bad.urn: (
                "PREÂMBULO: Município de Marechal Cândido Rondon — Paraná.\n"
                "Art. 1º Fica aberto crédito adicional suplementar no valor de R$ 100.000,00 (duzentos mil reais):\n"
                "3.3.90.30.0000 - Material de Consumo R$ 40.000,00\n"
                "3.3.90.39.0000 - Serviços R$ 50.000,00\n"
                "TOTAL R$ 100.000,00\n"
                "Parágrafo único. Detalhe único.\n"
                "§ 1º Primeiro parágrafo conflitante.\n"
                "Art. 2º Aplica-se a Lei nº 5400/2022 e o art. 2º da Lei Complementar nº 10/2010.\n"
                "Art. 2º O relatório será entregue até 31 de abril de 2024 e até 31º de abril de 2024, "
                "além de até 10 de maio de 2018 que que registra o art. 99 da Lei Complementar nº 20/2015.\n"
                "Art. 3º Fica revogada a Lei Complementar nº 10/2010.\n"
                "Art. 4º Revogam-se as disposições em contrário.\n"
            ),
            lo_future.urn: "Art. 1º Norma futura.\n",
        }
        metas = [lc_base, lc_rep1, lo_bad, lo_future]
        meta_by_urn = {m.urn: m for m in metas}
        parsed = {urn: parse_norma_text(txt) for urn, txt in texts.items()}
        achados, summary = analyze_corpus(metas, parsed)

        self.assertGreater(len(achados), 0)
        self.assertIn("por_extracao", summary)

        for a in achados:
            self.assertTrue(a.evidencias, f"{a.id} ({a.categoria}) is missing evidencias")
            for ev in a.evidencias:
                self.assertEqual(len(ev.sha256), 64)
                self.assertGreaterEqual(ev.inicio, 0)
                self.assertGreater(ev.fim, ev.inicio)
                self.assertGreaterEqual(ev.linha_inicio, 1)
                self.assertGreaterEqual(ev.linha_fim, ev.linha_inicio)
                if ev.tipo_fonte == "texto_extraido":
                    raw = texts[ev.urn]
                    self.assertEqual(raw[ev.inicio : ev.fim], ev.trecho_exato)
                    self.assertEqual(ev.sha256, hashlib.sha256(raw.encode("utf-8")).hexdigest())
                    self.assertEqual(ev.ponteiro_json, "")
                elif ev.tipo_fonte == "catalogo_sapl":
                    canon = canonical_catalog_record(meta_by_urn[ev.urn])
                    self.assertEqual(canon[ev.inicio : ev.fim], ev.trecho_exato)
                    self.assertEqual(ev.sha256, hashlib.sha256(canon.encode("utf-8")).hexdigest())
                    self.assertIsNotNone(ev.ponteiro_json)
                    self.assertTrue(ev.ponteiro_json.startswith("/"))
                    self.assertEqual(ev.snapshot, f"catalog.json?source_id={ev.source_id}")
                else:
                    self.fail(f"Unexpected tipo_fonte: {ev.tipo_fonte}")

        impossible_dates = [a for a in achados if a.categoria == "data_impossivel"]
        self.assertEqual(len(impossible_dates), 2)
        by_quote = {a.evidencias[0].trecho_exato: a for a in impossible_dates}
        self.assertIn("31 de abril de 2024", by_quote)
        self.assertEqual(by_quote["31 de abril de 2024"].extracao, "verificada_no_kernel")
        self.assertIn("31º de abril de 2024", by_quote)
        self.assertEqual(by_quote["31º de abril de 2024"].extracao, "nao_verificada")

        pub_before_sancao = [a for a in achados if a.categoria == "publicacao_anterior_sancao"]
        self.assertEqual(len(pub_before_sancao), 1)
        self.assertEqual(
            [ev.ponteiro_json for ev in pub_before_sancao[0].evidencias],
            ["/data", "/data_publicacao"],
        )

        # Saved catalog with nonconsecutive source_ids (and 1-record catalog) must resolve locator + pointers.
        with tempfile.TemporaryDirectory() as tmp:
            cat_path = Path(tmp) / "catalog.json"
            save_catalog([lo_bad], cat_path)
            for ev, expected_val in zip(
                pub_before_sancao[0].evidencias,
                [lo_bad.data, lo_bad.data_publicacao],
            ):
                self.assertEqual(ev.snapshot, f"catalog.json?source_id={lo_bad.source_id}")
                canon, resolved_val = resolve_catalog_evidence(cat_path, ev)
                self.assertEqual(resolved_val, expected_val)
                self.assertEqual(canon[ev.inicio : ev.fim], ev.trecho_exato)

            multi_cat_path = Path(tmp) / "catalog_multi.json"
            save_catalog(metas, multi_cat_path)
            for a in achados:
                for ev in a.evidencias:
                    if ev.tipo_fonte == "catalogo_sapl":
                        canon, _ = resolve_catalog_evidence(multi_cat_path, ev)
                        self.assertEqual(canon[ev.inicio : ev.fim], ev.trecho_exato)

        # Changing 1 byte outside the quote must change the SHA-256 snapshot digest.
        altered_texts = dict(texts)
        altered_texts[lo_bad.urn] = texts[lo_bad.urn] + " "
        altered_parsed = {urn: parse_norma_text(txt) for urn, txt in altered_texts.items()}
        altered_achados, _ = analyze_corpus(metas, altered_parsed)
        orig_date_ev = by_quote["31 de abril de 2024"].evidencias[0]
        alt_date_ev = [
            a.evidencias[0]
            for a in altered_achados
            if a.categoria == "data_impossivel" and a.evidencias[0].trecho_exato == "31 de abril de 2024"
        ][0]
        self.assertEqual(orig_date_ev.trecho_exato, alt_date_ev.trecho_exato)
        self.assertNotEqual(orig_date_ev.sha256, alt_date_ev.sha256)

    def test_heading_spans_ignore_leading_blank_lines(self) -> None:
        meta = self._mk_meta(7777, data="2024-06-15", ano=2024)
        text = (
            "Art. 1º Dispõe sobre teste.\n"
            "\n"
            "Art. 2º Primeira ocorrência.\n"
            "\n"
            "  § 1º Primeiro parágrafo.\n"
            "\n"
            "  § 1º Parágrafo duplicado.\n"
            "\n"
            "  I - Primeiro inciso;\n"
            "\n"
            "  I - Inciso duplicado;\n"
            "\n"
            "  a) primeira alínea;\n"
            "\n"
            "  a) alínea duplicada.\n"
            "\n"
            "Art. 2º Segunda ocorrência.\n"
        )
        parsed = {meta.urn: parse_norma_text(text)}
        achados, _ = analyze_corpus([meta], parsed)

        dup_art = [a for a in achados if a.categoria == "numeracao_duplicada"]
        self.assertEqual(len(dup_art), 1)
        self.assertEqual(
            [(ev.trecho_exato, ev.linha_inicio, ev.linha_fim) for ev in dup_art[0].evidencias],
            [
                ("Art. 2º Primeira ocorrência.", 3, 3),
                ("Art. 2º Segunda ocorrência.", 17, 17),
            ],
        )

        dup_par = [a for a in achados if a.categoria == "paragrafo_duplicado"]
        self.assertEqual(len(dup_par), 1)
        self.assertEqual(
            [(ev.trecho_exato, ev.linha_inicio, ev.linha_fim) for ev in dup_par[0].evidencias],
            [
                ("§ 1º Primeiro parágrafo.", 5, 5),
                ("§ 1º Parágrafo duplicado.", 7, 7),
            ],
        )

        dup_inc = [a for a in achados if a.categoria == "inciso_duplicado"]
        self.assertEqual(len(dup_inc), 1)
        self.assertEqual(
            [(ev.trecho_exato, ev.linha_inicio, ev.linha_fim) for ev in dup_inc[0].evidencias],
            [
                ("I - Primeiro inciso;", 9, 9),
                ("I - Inciso duplicado;", 11, 11),
            ],
        )

        dup_al = [a for a in achados if a.categoria == "alinea_duplicada"]
        self.assertEqual(len(dup_al), 1)
        self.assertEqual(
            [(ev.trecho_exato, ev.linha_inicio, ev.linha_fim) for ev in dup_al[0].evidencias],
            [
                ("a) primeira alínea;", 13, 13),
                ("a) alínea duplicada.", 15, 15),
            ],
        )

        for a in achados:
            for ev in a.evidencias:
                self.assertLess(ev.inicio, ev.fim)
                self.assertEqual(text[ev.inicio : ev.fim], ev.trecho_exato)

    def test_tampered_or_missing_verified_evidence_fails_generation_and_kernel(self) -> None:
        meta = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2024-06-15;7001",
            source_id=7001,
            tipo_id=1,
            tipo_sigla="LO",
            tipo_descricao="Lei Ordinária",
            numero="7001",
            ano=2024,
            data="2024-06-15",
            data_publicacao="2024-06-20",
            ementa="Teste data impossível",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/7001",
            url_pdf=None,
        )
        text = "Art. 1º O prazo encerra em 31 de abril de 2024.\n"
        achados, summary = analyze_corpus([meta], {meta.urn: parse_norma_text(text)})
        date_findings = [a for a in achados if a.categoria == "data_impossivel"]
        self.assertEqual(len(date_findings), 1)
        self.assertEqual(date_findings[0].extracao, "verificada_no_kernel")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "resultados"
            write_results(date_findings, summary, out_dir)
            achados_path = out_dir / "achados.json"
            raw_items = json.loads(achados_path.read_text(encoding="utf-8"))

            # Tamper payload numbers while keeping the exact quote "31 de abril de 2024" -> must fail fast.
            tampered = json.loads(json.dumps(raw_items))
            tampered[0]["payload"]["dia"] = 30
            tampered[0]["payload"]["mes"] = 2
            tampered_path = out_dir / "tampered.json"
            tampered_path.write_text(json.dumps(tampered), encoding="utf-8")
            with self.assertRaises(ValueError):
                generate_lean(tampered_path, root, module_name="Tampered")

            # Remove evidencias on a verificada_no_kernel finding -> must fail fast.
            missing_ev = json.loads(json.dumps(raw_items))
            missing_ev[0]["evidencias"] = []
            missing_path = out_dir / "missing.json"
            missing_path.write_text(json.dumps(missing_ev), encoding="utf-8")
            with self.assertRaises(ValueError):
                generate_lean(missing_path, root, module_name="Missing")

            # Valid generation compiles with Lean 4 kernel, whereas tampering the Lean theorem fails kernel check.
            n = generate_lean(achados_path, root, module_name="Valid")
            self.assertEqual(n, 1)
            valid_lean = root / "BrLaw" / "Achados" / "Valid.lean"
            valid_root = root / "BrLaw" / "Achados.lean"
            valid_code = valid_lean.read_text(encoding="utf-8")
            valid_root_code = valid_root.read_text(encoding="utf-8")
            self.assertIn("BrLaw.Evidencia.DataExtraidaConfere", valid_code)

            # Rejecting a tampered regeneration into the same module_name preserves prior files intact.
            with self.assertRaises(ValueError):
                generate_lean(tampered_path, root, module_name="Valid")
            self.assertTrue(valid_lean.exists())
            self.assertEqual(valid_lean.read_text(encoding="utf-8"), valid_code)
            self.assertEqual(valid_root.read_text(encoding="utf-8"), valid_root_code)

            # Rejecting a bad later shard preserves all prior shards and Achados.lean intact.
            two_valid = [json.loads(json.dumps(raw_items[0])), json.loads(json.dumps(raw_items[0]))]
            two_valid[1]["id"] = "MCR-00002"
            two_valid[1]["teorema"] = "thm_data_2"
            two_valid_path = out_dir / "two_valid.json"
            two_valid_path.write_text(json.dumps(two_valid), encoding="utf-8")
            self.assertEqual(generate_lean(two_valid_path, root, module_name="Shard", shard_size=1), 2)
            shard1 = root / "BrLaw" / "Achados" / "Shard001.lean"
            shard2 = root / "BrLaw" / "Achados" / "Shard002.lean"
            prior_shard1 = shard1.read_text(encoding="utf-8")
            prior_shard2 = shard2.read_text(encoding="utf-8")
            prior_root = valid_root.read_text(encoding="utf-8")

            two_bad = json.loads(json.dumps(two_valid))
            two_bad[1]["payload"]["dia"] = 30
            two_bad[1]["payload"]["mes"] = 2
            two_bad_path = out_dir / "two_bad.json"
            two_bad_path.write_text(json.dumps(two_bad), encoding="utf-8")
            with self.assertRaises(ValueError):
                generate_lean(two_bad_path, root, module_name="Shard", shard_size=1)
            self.assertEqual(shard1.read_text(encoding="utf-8"), prior_shard1)
            self.assertEqual(shard2.read_text(encoding="utf-8"), prior_shard2)
            self.assertEqual(valid_root.read_text(encoding="utf-8"), prior_root)

            lake = shutil.which("lake")
            if lake:
                repo_root = Path(__file__).resolve().parent.parent
                ok = subprocess.run(
                    [lake, "env", "lean", str(valid_lean)],
                    cwd=repo_root,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(ok.returncode, 0, ok.stderr + ok.stdout)

                tampered_lean = root / "BrLaw" / "Achados" / "TamperedLean.lean"
                tampered_code = valid_code.replace(" 31 4 2024 :=", " 30 2 2024 :=")
                self.assertNotEqual(tampered_code, valid_code)
                tampered_lean.write_text(tampered_code, encoding="utf-8")
                bad = subprocess.run(
                    [lake, "env", "lean", str(tampered_lean)],
                    cwd=repo_root,
                    capture_output=True,
                    text=True,
                )
                self.assertNotEqual(bad.returncode, 0, "Tampered DataExtraidaConfere theorem unexpectedly compiled")

    def test_generate_site_home_view_and_minimal_footer(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            res_dir = root / "resultados"
            res_dir.mkdir(parents=True)
            docs_dir = root / "docs"

            achados = [
                {
                    "id": "MCR-00001",
                    "categoria": "remissao_norma_revogada",
                    "grau": "certo",
                    "urn_origem": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-01-10;100",
                    "norma_origem": "LO 100/2020",
                    "url_origem": "https://example.org/norma/1001",
                    "norma_alvo": "LO 10/2010",
                    "url_alvo": "https://example.org/norma/10",
                    "detalhe": "Cita norma revogada",
                    "trecho": "Art. 1º Aplica-se a Lei 10/2010.",
                    "teorema": "thm_1",
                },
            ]
            resumo = {
                "normas_no_catalogo": 10,
                "normas_com_texto": 9,
                "normas_revogadas_detectadas": 1,
                "total_achados": 1,
                "revogadas": {},
            }
            (res_dir / "achados.json").write_text(json.dumps(achados), encoding="utf-8")
            (res_dir / "resumo.json").write_text(json.dumps(resumo), encoding="utf-8")

            out_html = docs_dir / "index.html"
            generate_site(res_dir, out_html, data_dir=root / "missing-data")
            html = out_html.read_text(encoding="utf-8")

            # Sidebar order: Início first under Visão, before Catálogo and Auditoria
            idx_home = html.index('id="tab-home"')
            idx_cat = html.index('id="tab-catalog"')
            idx_audit = html.index('id="tab-audit"')
            self.assertLess(idx_home, idx_cat)
            self.assertLess(idx_cat, idx_audit)

            # Extract Home, Audit, and sidebar footer blocks
            home_match = re.search(r'<main class="content" id="view-home">(.*?)</main>', html, re.S)
            audit_match = re.search(
                r'<main class="content" id="view-audit"[^>]*>(.*?)</main>', html, re.S
            )
            foot_match = re.search(r'<div class="sidebar-foot">(.*?)</div>', html, re.S)
            self.assertIsNotNone(home_match)
            self.assertIsNotNone(audit_match)
            self.assertIsNotNone(foot_match)
            home_html = home_match.group(1)
            audit_html = audit_match.group(1)
            foot_html = foot_match.group(1)

            # Home headings, plain-language disclaimer, and CTA hash anchors
            self.assertRegex(home_html, r"<h1>.+?</h1>")
            self.assertIn("O que este projeto faz", home_html)
            self.assertIn("O que é Lean?", home_html)
            intro_match = re.search(
                r"<h2>O que este projeto faz</h2>(.*?)<h2>O que é Lean\?</h2>",
                home_html,
                re.S,
            )
            self.assertIsNotNone(intro_match)
            self.assertIn("Lean 4", intro_match.group(1))
            self.assertIn("O que é um achado?", home_html)
            self.assertIn("não decide se uma lei é válida ou inválida", home_html)
            self.assertIn("não substitui decisão judicial", home_html)
            self.assertIn('id="home-cta-catalog" href="#catalogo"', home_html)
            self.assertIn('id="home-cta-audit" href="#auditoria"', home_html)
            self.assertNotIn("BrLaw", home_html)

            # Glossary and methodology live once inside Home, not in Audit footer
            self.assertEqual(html.count('id="glossary"'), 1)
            self.assertIn('id="glossary"', home_html)
            self.assertIn("O que significa cada categoria", home_html)
            self.assertIn("LC 95/1998", home_html)
            self.assertIn("LC 107/2001", home_html)
            self.assertIn("LexML URN", home_html)
            self.assertIn("decide +kernel", home_html)
            self.assertNotIn('id="glossary"', audit_html)
            self.assertNotIn("<footer", audit_html)

            # Minimal sidebar footer: source + repo links only, no explanatory block
            self.assertIn("SAPL Câmara Municipal", foot_html)
            self.assertIn("GitHub", foot_html)
            self.assertNotIn("Padrão:", foot_html)
            self.assertNotIn("Prova:", foot_html)
            self.assertNotIn("LC 95/1998", foot_html)
            self.assertNotIn("decide +kernel", foot_html)

            # Routing and search/shortcut guards
            self.assertIn("parseHashRoute", html)
            self.assertIn("navigateHash", html)
            self.assertIn('base === "inicio"', html)
            self.assertIn('base === "catalogo"', html)
            self.assertIn('if (activeView === "home") return;', html)

            node = shutil.which("node")
            if node:
                m = re.search(r"<script>\n(.*?)\n  </script>", html, re.S)
                self.assertIsNotNone(m)
                js_file = root / "dashboard.js"
                js_file.write_text(m.group(1), encoding="utf-8")
                res = subprocess.run([node, "--check", str(js_file)], capture_output=True, text=True)
                self.assertEqual(res.returncode, 0, res.stderr)

    def test_back_from_catalog_closes_law_modal(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data_dir = root / "data" / "mcr"
            (data_dir / "txt").mkdir(parents=True)
            res_dir = root / "resultados"
            res_dir.mkdir(parents=True)
            docs_dir = root / "docs"

            catalog = [
                {
                    "urn": "urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2020-02-10;100",
                    "source_id": 101,
                    "tipo_sigla": "LO",
                    "numero": "100",
                    "ano": 2020,
                    "data": "2020-02-10",
                    "ementa": "Lei de teste.",
                    "url_norma": "https://example.org/norma/101",
                    "url_pdf": None,
                },
            ]
            (data_dir / "catalog.json").write_text(json.dumps(catalog), encoding="utf-8")
            (data_dir / "txt" / "101.txt").write_text("Art. 1º Texto da lei.", encoding="utf-8")
            (res_dir / "achados.json").write_text("[]", encoding="utf-8")
            (res_dir / "resumo.json").write_text(
                json.dumps(
                    {
                        "normas_no_catalogo": 1,
                        "normas_com_texto": 1,
                        "normas_revogadas_detectadas": 0,
                        "total_achados": 0,
                        "revogadas": {},
                    }
                ),
                encoding="utf-8",
            )

            out_html = docs_dir / "index.html"
            generate_site(res_dir, out_html, data_dir=data_dir)
            html = out_html.read_text(encoding="utf-8")

            data_match = re.search(
                r'<script id="law-data" type="application/json">(.*?)</script>', html, re.S
            )
            script_match = re.search(r"<script>\n(.*?)\n  </script>", html, re.S)
            self.assertIsNotNone(data_match)
            self.assertIsNotNone(script_match)

            laws_json = (docs_dir / "laws.json").read_text(encoding="utf-8")
            txt_2020_json = (docs_dir / "txt" / "2020.json").read_text(encoding="utf-8")

            harness = root / "test_back_modal.mjs"
            harness.write_text(
                f"""
import assert from "node:assert/strict";
import vm from "node:vm";

const elements = new Map();
function makeEl(id) {{
  const listeners = new Map();
  const classes = new Set();
  const attrs = new Map();
  const el = {{
    id,
    style: {{ display: "" }},
    value: "",
    textContent: "",
    innerHTML: "",
    open: false,
    disabled: false,
    placeholder: "",
    parentElement: {{ clientWidth: 600 }},
    classList: {{
      toggle(name, force) {{
        if (force) classes.add(name);
        else classes.delete(name);
      }},
      contains(name) {{ return classes.has(name); }},
    }},
    addEventListener(type, fn) {{
      if (!listeners.has(type)) listeners.set(type, []);
      listeners.get(type).push(fn);
    }},
    dispatchEvent(type, ev = {{}}) {{
      for (const fn of listeners.get(type) || []) fn(ev);
    }},
    querySelectorAll() {{ return []; }},
    setAttribute(k, v) {{ attrs.set(k, v); }},
    getAttribute(k) {{ return attrs.get(k) || null; }},
    removeAttribute(k) {{ attrs.delete(k); }},
    getBoundingClientRect() {{ return {{ width: 600 }}; }},
    blur() {{}},
    focus() {{}},
    showModal() {{ el.open = true; }},
    close() {{
      if (!el.open) return;
      el.open = false;
      el.dispatchEvent("close");
    }},
  }};
  return el;
}}

function getEl(id) {{
  if (!elements.has(id)) elements.set(id, makeEl(id));
  return elements.get(id);
}}

getEl("law-data").textContent = {json.dumps(data_match.group(1))};

const winListeners = new Map();
const docListeners = new Map();
const locationObj = {{ hash: "" }};
const sandbox = {{
  console,
  URLSearchParams,
  setTimeout,
  clearTimeout,
  location: locationObj,
  history: {{ replaceState(_s, _t, url) {{ locationObj.hash = url; }} }},
  document: {{
    activeElement: null,
    getElementById: getEl,
    addEventListener(type, fn) {{
      if (!docListeners.has(type)) docListeners.set(type, []);
      docListeners.get(type).push(fn);
    }},
  }},
  window: {{
    addEventListener(type, fn) {{
      if (!winListeners.has(type)) winListeners.set(type, []);
      winListeners.get(type).push(fn);
    }},
  }},
  fetch: async (url) => {{
    if (url === "laws.json") {{
      return {{ ok: true, json: async () => JSON.parse({json.dumps(laws_json)}) }};
    }}
    if (url === "txt/2020.json") {{
      return {{ ok: true, json: async () => JSON.parse({json.dumps(txt_2020_json)}) }};
    }}
    return {{ ok: false, status: 404, json: async () => ({{}}) }};
  }},
}};

vm.runInNewContext({json.dumps(script_match.group(1))}, sandbox);

function fireHash(nextHash) {{
  locationObj.hash = nextHash;
  for (const fn of winListeners.get("hashchange") || []) fn();
}}

// 1. Starts on Início
assert.equal(getEl("view-home").style.display, "");
assert.equal(getEl("view-catalog").style.display, "none");
assert.equal(getEl("law-modal").open, false);

// 2. Follow catalog link
fireHash("#catalogo");
assert.equal(getEl("view-catalog").style.display, "");
await sandbox.loadCatalog();

// 3. Open law dialog
await sandbox.openLawModal(101, {{ fromCatalog: true }});
assert.equal(getEl("law-modal").open, true);

// 4. Press browser Back to Início
fireHash("");
assert.equal(getEl("view-home").style.display, "");
assert.equal(getEl("view-catalog").style.display, "none");
assert.equal(getEl("law-modal").open, false);
""",
                encoding="utf-8",
            )
            res = subprocess.run([node, str(harness)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr or res.stdout)

    def test_audit_charts_grid_and_wrapping_labels(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            res_dir = root / "resultados"
            res_dir.mkdir(parents=True)
            (res_dir / "achados.json").write_text("[]", encoding="utf-8")
            (res_dir / "resumo.json").write_text(
                json.dumps(
                    {
                        "normas_no_catalogo": 10,
                        "normas_com_texto": 8,
                        "normas_revogadas_detectadas": 0,
                        "total_achados": 0,
                        "revogadas": {},
                    }
                ),
                encoding="utf-8",
            )

            out_html = root / "index.html"
            generate_site(res_dir, out_html)
            html = out_html.read_text(encoding="utf-8")

            self.assertEqual(html.count('<section class="charts-grid">'), 1)
            self.assertNotIn('<section class="grid-2">', html)

            grid_match = re.search(r'<section class="charts-grid">(.*?)</section>', html, re.S)
            self.assertIsNotNone(grid_match)
            grid_html = grid_match.group(1)

            cat_pos = grid_html.find('id="cat-chart"')
            stack_pos = grid_html.find('<div class="charts-stack">')
            year_pos = grid_html.find('id="year-chart"')
            ext_pos = grid_html.find('id="extraction-chart"')
            self.assertTrue(0 < cat_pos < stack_pos < year_pos < ext_pos)
            self.assertIn("Leis publicadas e achados por ano", grid_html)
            self.assertNotIn("laws-year-chart", html)
            self.assertNotIn("laws-year-meta", html)
            self.assertNotIn("renderLawsByYearChart", html)
            self.assertNotIn("renderBarChart", html)

            # Tooltip must live outside clipping .panel containers (after </main> / .shell)
            tooltip_pos = html.find('id="year-tooltip"')
            shell_end_pos = html.find('id="law-modal"')
            self.assertTrue(0 < grid_match.end() < tooltip_pos < shell_end_pos)

            grid_css = re.search(r"\.charts-grid\s*\{([^}]*)\}", html)
            self.assertIsNotNone(grid_css)
            self.assertIn("align-items: stretch;", grid_css.group(1))
            self.assertNotIn("align-items: start;", grid_css.group(1))

            stack_css = re.search(r"\.charts-stack\s*\{([^}]*)\}", html)
            self.assertIsNotNone(stack_css)
            self.assertIn("display: flex;", stack_css.group(1))
            self.assertIn("flex-direction: column;", stack_css.group(1))
            self.assertIn("height: 100%;", stack_css.group(1))

            year_panel_css = re.search(r"\.year-panel\s*\{([^}]*)\}", html)
            self.assertIsNotNone(year_panel_css)
            self.assertIn("flex: 1;", year_panel_css.group(1))

            stats_css = re.search(r"\.stats\s*\{([^}]*)\}", html)
            self.assertIsNotNone(stats_css)
            self.assertIn("align-items: stretch;", stats_css.group(1))

            home_grid_css = re.search(r"\.home-grid\s*\{([^}]*)\}", html)
            self.assertIsNotNone(home_grid_css)
            self.assertIn("align-items: stretch;", home_grid_css.group(1))

            media_960 = re.search(r"@media\s*\(max-width:\s*960px\)\s*\{(.*?)\n    \}", html, re.S)
            self.assertIsNotNone(media_960)
            self.assertRegex(
                media_960.group(1),
                r"\.charts-grid[^{]*\{\s*grid-template-columns:\s*minmax\(0,\s*1fr\);",
            )

            cat_row_css = re.search(r"\.cat-row\s*\{([^}]*)\}", html)
            self.assertIsNotNone(cat_row_css)
            self.assertNotIn("150px", cat_row_css.group(1))
            self.assertIn("minmax(0, 3fr)", cat_row_css.group(1))
            self.assertIn("minmax(0, 2fr)", cat_row_css.group(1))

            cat_name_css = re.search(r"\.cat-name\s*\{([^}]*)\}", html)
            self.assertIsNotNone(cat_name_css)
            self.assertIn("overflow-wrap: anywhere;", cat_name_css.group(1))
            self.assertNotIn("white-space: nowrap", cat_name_css.group(1))
            self.assertNotIn("overflow: hidden", cat_name_css.group(1))
            self.assertNotIn("text-overflow: ellipsis", cat_name_css.group(1))

            media_480 = re.search(r"@media\s*\(max-width:\s*480px\)\s*\{(.*?)\n    \}", html, re.S)
            self.assertIsNotNone(media_480)
            self.assertIn("grid-column: 1 / -1; grid-row: 2;", media_480.group(1))

            node = shutil.which("node")
            if node:
                m = re.search(r"<script>\n(.*?)\n  </script>", html, re.S)
                self.assertIsNotNone(m)
                js_file = root / "dashboard.js"
                js_file.write_text(m.group(1), encoding="utf-8")
                res = subprocess.run([node, "--check", str(js_file)], capture_output=True, text=True)
                self.assertEqual(res.returncode, 0, res.stderr)

    def test_combined_year_chart_behavior(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            res_dir = root / "resultados"
            res_dir.mkdir(parents=True)
            achados = [
                {
                    "id": "A1",
                    "categoria": "citacao_lei_revogada",
                    "norma_origem": "LO 10/2020",
                    "norma_alvo": "LO 1/2000",
                    "url_origem": "https://example.org/10",
                    "url_alvo": "https://example.org/1",
                    "ano": 2020,
                    "tipo": "LO",
                    "tema": "administrativo",
                    "detalhe": "Detalhe 2020 A",
                    "trecho": "",
                    "teorema": "t1",
                },
                {
                    "id": "A2",
                    "categoria": "citacao_lei_revogada",
                    "norma_origem": "LO 11/2020",
                    "norma_alvo": "LO 1/2000",
                    "url_origem": "https://example.org/11",
                    "url_alvo": "https://example.org/1",
                    "ano": 2020,
                    "tipo": "LO",
                    "tema": "administrativo",
                    "detalhe": "Detalhe 2020 B",
                    "trecho": "",
                    "teorema": "t2",
                },
                {
                    "id": "A3",
                    "categoria": "citacao_lei_revogada",
                    "norma_origem": "LO 12/2022",
                    "norma_alvo": "LO 1/2000",
                    "url_origem": "https://example.org/12",
                    "url_alvo": "https://example.org/1",
                    "ano": 2022,
                    "tipo": "LO",
                    "tema": "administrativo",
                    "detalhe": "Detalhe 2022",
                    "trecho": "",
                    "teorema": "t3",
                },
                {
                    "id": "A0",
                    "categoria": "citacao_lei_revogada",
                    "norma_origem": "LO 0/0",
                    "norma_alvo": "LO 1/2000",
                    "url_origem": "https://example.org/0",
                    "url_alvo": "https://example.org/1",
                    "ano": 0,
                    "tipo": "LO",
                    "tema": "administrativo",
                    "detalhe": "Ano invalido",
                    "trecho": "",
                    "teorema": "t0",
                },
            ]
            resumo_full = {
                "normas_no_catalogo": 20,
                "normas_com_texto": 18,
                "normas_revogadas_detectadas": 1,
                "total_achados": len(achados),
                "revogadas": {},
                "normas_por_ano": {"2021": 5, "2019": 4, "2020": 8, "0": 99},
            }
            (res_dir / "achados.json").write_text(json.dumps(achados), encoding="utf-8")
            (res_dir / "resumo.json").write_text(json.dumps(resumo_full), encoding="utf-8")

            out_html = root / "index.html"
            generate_site(res_dir, out_html)
            html = out_html.read_text(encoding="utf-8")

            data_match = re.search(
                r'<script id="law-data" type="application/json">(.*?)</script>', html, re.S
            )
            script_match = re.search(r"<script>\n(.*?)\n  </script>", html, re.S)
            self.assertIsNotNone(data_match)
            self.assertIsNotNone(script_match)

            harness = root / "test_year_chart.mjs"
            harness.write_text(
                f"""
import assert from "node:assert/strict";
import vm from "node:vm";

function runDashboard(payloadObj) {{
  const elements = new Map();
  let focusedEl = null;

  function parseYearGroups(html, svgEl) {{
    const groups = [];
    const re = /<g class="([^"]*)" data-ano="(\\d+)" data-index="(\\d+)" tabindex="([^"]*)"/g;
    let m;
    while ((m = re.exec(html)) !== null) {{
      const classes = new Set(m[1].split(/\\s+/).filter(Boolean));
      const attrs = new Map([
        ["data-ano", m[2]],
        ["data-index", m[3]],
        ["tabindex", m[4]],
      ]);
      const listeners = new Map();
      const g = {{
        dataset: {{ ano: m[2], index: m[3] }},
        classList: {{
          add(c) {{ classes.add(c); }},
          remove(c) {{ classes.delete(c); }},
          contains(c) {{ return classes.has(c); }},
        }},
        addEventListener(type, fn) {{
          if (!listeners.has(type)) listeners.set(type, []);
          listeners.get(type).push(fn);
        }},
        dispatchEvent(type, ev = {{}}) {{
          for (const fn of listeners.get(type) || []) fn(ev);
        }},
        setAttribute(k, v) {{ attrs.set(k, String(v)); }},
        getAttribute(k) {{ return attrs.get(k) ?? null; }},
        getBoundingClientRect() {{ return {{ left: 100 + groups.length * 40, top: 200, width: 32, height: 150 }}; }},
        focus() {{
          focusedEl = g;
          sandbox.document.activeElement = g;
          g.dispatchEvent("focus");
        }},
        _svg: svgEl,
      }};
      groups.push(g);
    }}
    return groups;
  }}

  function makeEl(id) {{
    const listeners = new Map();
    const classes = new Set();
    const attrs = new Map();
    let _innerHTML = "";
    let _groups = [];
    const el = {{
      id,
      style: {{ display: "", left: "", top: "" }},
      hidden: id === "year-tooltip",
      value: "",
      textContent: "",
      get innerHTML() {{ return _innerHTML; }},
      set innerHTML(v) {{
        _innerHTML = String(v);
        if (id === "year-chart") _groups = parseYearGroups(_innerHTML, el);
      }},
      open: false,
      disabled: false,
      placeholder: "",
      parentElement: {{ clientWidth: 640, clientHeight: 240 }},
      classList: {{
        add(name) {{ classes.add(name); }},
        remove(name) {{ classes.delete(name); }},
        toggle(name, force) {{
          if (force) classes.add(name);
          else classes.delete(name);
        }},
        contains(name) {{ return classes.has(name); }},
      }},
      addEventListener(type, fn) {{
        if (!listeners.has(type)) listeners.set(type, []);
        listeners.get(type).push(fn);
      }},
      dispatchEvent(type, ev = {{}}) {{
        for (const fn of listeners.get(type) || []) fn(ev);
      }},
      querySelectorAll(sel) {{
        if (id === "year-chart" && sel === ".year-group") return _groups;
        return [];
      }},
      querySelector(sel) {{
        if (id === "year-chart") {{
          const m = sel.match(/data-ano="(\\d+)"/);
          if (m) return _groups.find(g => g.dataset.ano === m[1]) || null;
        }}
        return null;
      }},
      contains(node) {{
        if (id === "year-chart") return node === el || _groups.includes(node);
        return node === el;
      }},
      setAttribute(k, v) {{ attrs.set(k, String(v)); }},
      getAttribute(k) {{ return attrs.get(k) ?? null; }},
      removeAttribute(k) {{ attrs.delete(k); }},
      getBoundingClientRect() {{
        if (id === "year-tooltip") return {{ width: 220, height: 100 }};
        return {{ width: 640, height: 240, left: 40, top: 80 }};
      }},
      blur() {{}},
      focus() {{ focusedEl = el; }},
      showModal() {{ el.open = true; }},
      close() {{ el.open = false; }},
    }};
    return el;
  }}

  function getEl(id) {{
    if (!elements.has(id)) elements.set(id, makeEl(id));
    return elements.get(id);
  }}

  getEl("law-data").textContent = JSON.stringify(payloadObj);

  const winListeners = new Map();
  const docListeners = new Map();
  const locationObj = {{ hash: "#auditoria" }};
  const sandbox = {{
    console,
    URLSearchParams,
    setTimeout,
    clearTimeout,
    location: locationObj,
    history: {{ replaceState(_s, _t, url) {{ locationObj.hash = url; }} }},
    document: {{
      activeElement: null,
      getElementById: getEl,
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
      addEventListener(type, fn) {{
        if (!winListeners.has(type)) winListeners.set(type, []);
        winListeners.get(type).push(fn);
      }},
      dispatchEvent(type, ev = {{}}) {{
        for (const fn of winListeners.get(type) || []) fn(ev);
      }},
    }},
    fetch: async () => ({{ ok: false, status: 404, json: async () => ({{}}) }}),
  }};

  const ctx = vm.createContext(sandbox);
  vm.runInContext({json.dumps(script_match.group(1))}, ctx);
  const getAno = () => vm.runInContext("state.ano", ctx);
  return {{ sandbox, getEl, getAno, getFocused: () => focusedEl }};
}}

const basePayload = JSON.parse({json.dumps(data_match.group(1))});
const plain = v => JSON.parse(JSON.stringify(v));

// 1. Sorted numeric union of positive years, absent entries are 0, filters do not alter series
{{
  const {{ sandbox, getEl, getAno }} = runDashboard(basePayload);
  const data = sandbox.buildYearTimelineData();
  assert.deepEqual(plain(data.years), [2019, 2020, 2021, 2022]);
  assert.equal(data.hasLawsSeries, true);
  assert.deepEqual(plain(data.points), [
    {{ year: 2019, leis: 4, achados: 0 }},
    {{ year: 2020, leis: 8, achados: 2 }},
    {{ year: 2021, leis: 5, achados: 0 }},
    {{ year: 2022, leis: 0, achados: 1 }},
  ]);
  assert.equal(getEl("year-meta").textContent, "2019–2022");
  assert.match(getEl("year-legend").innerHTML, /Leis publicadas/);
  assert.match(getEl("year-legend").innerHTML, /Achados/);

  // Tooltip formatting + ratio guard
  const tip2020 = sandbox.formatYearTooltip(data.points[1], true);
  assert.equal(tip2020.leisText, "8");
  assert.equal(tip2020.achadosText, "2");
  assert.equal(tip2020.ratioText, "0,25");
  assert.match(tip2020.html, /Achados por lei publicada/);

  // Zero catalog denominator omits ratio
  const tip2022 = sandbox.formatYearTooltip(data.points[3], true);
  assert.equal(tip2022.leisText, "0");
  assert.equal(tip2022.achadosText, "1");
  assert.equal(tip2022.ratioText, null);
  assert.doesNotMatch(tip2022.html, /Achados por lei publicada/);

  // Hover opens tooltip; Escape dismisses without clearing filter
  const svg = getEl("year-chart");
  let groups = svg.querySelectorAll(".year-group");
  assert.equal(groups.length, 4);

  // Clicking catalog-only year (2019) shows tooltip without filtering
  groups[0].dispatchEvent("click");
  assert.equal(getAno(), 0);
  assert.equal(getEl("year-tooltip").hidden, false);
  assert.match(getEl("year-tooltip").innerHTML, /2019/);

  // Clicking year with findings (2020) toggles state.ano filter
  groups[1].dispatchEvent("click");
  assert.equal(getAno(), 2020);
  assert.equal(sandbox.buildYearTimelineData().years.length, 4);
  groups = svg.querySelectorAll(".year-group");
  assert.equal(groups[1].classList.contains("is-selected"), true);
  assert.equal(groups[0].classList.contains("is-dimmed"), true);

  // Hover + Escape dismisses tooltip while keeping active year filter
  groups[1].dispatchEvent("mouseenter", {{ clientX: 250, clientY: 300 }});
  assert.equal(getEl("year-tooltip").hidden, false);
  sandbox.document.dispatchEvent("keydown", {{ key: "Escape", preventDefault() {{}} }});
  assert.equal(getEl("year-tooltip").hidden, true);
  assert.equal(getAno(), 2020);

  // Keyboard navigation: ArrowRight / ArrowLeft / Home / End and Enter/Space toggle
  groups[1].dispatchEvent("keydown", {{ key: "ArrowRight", preventDefault() {{}} }});
  assert.equal(sandbox.document.activeElement.dataset.ano, "2021");
  groups[2].dispatchEvent("keydown", {{ key: "ArrowLeft", preventDefault() {{}} }});
  assert.equal(sandbox.document.activeElement.dataset.ano, "2020");
  groups[1].dispatchEvent("keydown", {{ key: "End", preventDefault() {{}} }});
  assert.equal(sandbox.document.activeElement.dataset.ano, "2022");
  groups[3].dispatchEvent("keydown", {{ key: "Home", preventDefault() {{}} }});
  assert.equal(sandbox.document.activeElement.dataset.ano, "2019");
  groups[0].dispatchEvent("keydown", {{ key: "ArrowRight", preventDefault() {{}} }});
  assert.equal(sandbox.document.activeElement.dataset.ano, "2020");

  // Pressing Enter on 2020 toggles filter off
  groups[1].dispatchEvent("keydown", {{ key: "Enter", preventDefault() {{}} }});
  assert.equal(getAno(), 0);

  // Pressing Space on 2022 toggles filter on
  groups = svg.querySelectorAll(".year-group");
  groups[3].dispatchEvent("keydown", {{ key: " ", preventDefault() {{}} }});
  assert.equal(getAno(), 2022);

  // Touchstart -> click on a year with findings applies filter AND keeps tooltip visible with counts/ratio
  groups = svg.querySelectorAll(".year-group");
  groups[1].dispatchEvent("touchstart");
  groups[1].dispatchEvent("click");
  assert.equal(getAno(), 2020);
  assert.equal(getEl("year-tooltip").hidden, false);
  assert.match(getEl("year-tooltip").innerHTML, /2020/);
  assert.match(getEl("year-tooltip").innerHTML, /0,25/);

  // Resize preserves focused year on the replacement group so next arrow key keeps navigating years
  groups = svg.querySelectorAll(".year-group");
  groups[2].focus();
  const oldFocused = sandbox.document.activeElement;
  assert.equal(oldFocused.dataset.ano, "2021");
  sandbox.window.dispatchEvent("resize");
  const resizedGroups = svg.querySelectorAll(".year-group");
  assert.equal(sandbox.document.activeElement, resizedGroups[2]);
  assert.notEqual(sandbox.document.activeElement, oldFocused);
  sandbox.document.activeElement.dispatchEvent("keydown", {{ key: "ArrowRight", preventDefault() {{}} }});
  assert.equal(sandbox.document.activeElement, resizedGroups[3]);
  assert.equal(sandbox.document.activeElement.dataset.ano, "2022");
}}

// 2. Absent catalog series marks unavailable and omits ratio
{{
  const noCatalog = structuredClone(basePayload);
  delete noCatalog.resumo.normas_por_ano;
  const {{ sandbox, getEl }} = runDashboard(noCatalog);
  const data = sandbox.buildYearTimelineData();
  assert.equal(data.hasLawsSeries, false);
  assert.deepEqual(plain(data.years), [2020, 2022]);
  assert.match(getEl("year-legend").innerHTML, /indisponível/i);
  const tip = sandbox.formatYearTooltip(data.points[0], false);
  assert.equal(tip.leisText, "Indisponível");
  assert.equal(tip.ratioText, null);
  assert.doesNotMatch(tip.html, /Achados por lei publicada/);
}}

// 3. Empty union shows 'Sem dados por ano'
{{
  const emptyPayload = structuredClone(basePayload);
  emptyPayload.rows = [];
  emptyPayload.resumo.normas_por_ano = {{}};
  const {{ getEl }} = runDashboard(emptyPayload);
  assert.match(getEl("year-chart").innerHTML, /Sem dados por ano/);
  assert.equal(getEl("year-meta").textContent, "");
}}
""",
                encoding="utf-8",
            )
            res = subprocess.run([node, str(harness)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr or res.stdout)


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
            self.assertIn(
                "BrLaw.Evidencia.RegraSobreDadosExtraidos",
                lean_code,
            )
            self.assertIn("(BrLaw.Regras.faixaOrdenada 8000 3000 = false) := by decide +kernel", lean_code)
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

    def test_charging_basis_qualifiers_not_collapsed(self) -> None:
        lc_animal = self._meta(200, "LC", "200", 2020, "2020-05-10")
        lc_evento = self._meta(201, "LC", "201", 2021, "2021-06-15")
        lc_animal_conflict = self._meta(202, "LC", "202", 2022, "2022-07-20")

        text_animal = (
            "Art. 5º Proibição de maus-tratos.\n"
            "Art. 6º Pela infração ao art. 5º desta Lei, aplicável ao proprietário, "
            "multa de 10 a 20 UFM por animal.\n"
        )
        text_evento = (
            "Art. 1º Pela infração ao art. 5º da Lei Complementar nº 200/2020, aplicável ao proprietário, "
            "multa de 30 a 40 UFM por evento.\n"
        )
        text_animal_conflict = (
            "Art. 1º Pela infração ao art. 5º da Lei Complementar nº 200/2020, aplicável ao proprietário, "
            "multa de 30 a 40 UFM por animal.\n"
        )

        p_animal = parse_norma_text(text_animal)
        p_evento = parse_norma_text(text_evento)
        p_animal_conflict = parse_norma_text(text_animal_conflict)
        p_unidade = parse_norma_text("Art. 1º Multa de 10 a 20 UFM por unidade.\n")

        self.assertEqual(p_animal.faixas_multa[0].qualifiers, ["por_animal"])
        self.assertEqual(p_evento.faixas_multa[0].qualifiers, ["por_evento"])
        self.assertEqual(p_unidade.faixas_multa[0].qualifiers, ["por_unidade"])

        achados_diff, summary_diff = analyze_corpus(
            [lc_animal, lc_evento],
            {lc_animal.urn: p_animal, lc_evento.urn: p_evento},
        )
        inc_diff = [a for a in achados_diff if a.categoria == "multa_faixas_incompativeis"]
        self.assertEqual(inc_diff, [])
        diff_ranges = summary_diff["faixas_multa"]["ranges"]
        self.assertEqual(len(diff_ranges), 2)
        self.assertTrue(all(r["operative"] for r in diff_ranges))
        self.assertEqual(summary_diff["faixas_multa"]["checked_pairs"], 0)
        self.assertEqual(summary_diff["faixas_multa"]["incompatible_pairs"], 0)

        achados_same, summary_same = analyze_corpus(
            [lc_animal, lc_animal_conflict],
            {lc_animal.urn: p_animal, lc_animal_conflict.urn: p_animal_conflict},
        )
        inc_same = [a for a in achados_same if a.categoria == "multa_faixas_incompativeis"]
        self.assertEqual(len(inc_same), 1)
        same_ranges = summary_same["faixas_multa"]["ranges"]
        self.assertEqual(len(same_ranges), 2)
        self.assertTrue(all(r["operative"] for r in same_ranges))
        self.assertEqual(summary_same["faixas_multa"]["checked_pairs"], 1)
        self.assertEqual(summary_same["faixas_multa"]["incompatible_pairs"], 1)

    def test_repealed_child_paragraph_does_not_suppress_caput_inversion(self) -> None:
        lc = self._meta(210, "LC", "210", 2020, "2020-05-10")
        text = "Art. 1º Multa de 80 a 30 UFM.\n§ 1º (Revogado).\n"
        parsed = parse_norma_text(text)

        self.assertFalse(parsed.artigos[0].revogado)
        self.assertFalse(parsed.artigo_ocorrencias[0].revogado)
        self.assertEqual(parsed.artigos[0].paragrafos_revogados, [100])

        achados, summary = analyze_corpus([lc], {lc.urn: parsed})
        inv = [a for a in achados if a.categoria == "multa_faixa_invertida"]
        self.assertEqual(len(inv), 1)
        self.assertEqual(inv[0].artigo, 100)
        self.assertEqual(inv[0].paragrafo, 0)
        self.assertEqual(inv[0].payload["inciso"], 0)
        self.assertEqual(summary["faixas_multa"]["inverted_ranges"], 1)

    def test_repealed_sibling_inciso_does_not_suppress_active_inciso(self) -> None:
        lc = self._meta(211, "LC", "211", 2020, "2020-05-10")
        text = (
            "Art. 1º Disposições gerais sobre a fiscalização municipal de posturas e "
            "aplicação de penalidades administrativas previstas nesta Lei Complementar.\n"
            "§ 1º Para fins de aplicação das penalidades administrativas previstas neste capítulo, "
            "observar-se-ão os seguintes valores de multa conforme a infração apurada pela fiscalização municipal:\n"
            "I - Multa de 80 a 30 UFM.\n"
            "II - Multa de 90 a 20 UFM (Revogado).\n"
        )
        parsed = parse_norma_text(text)

        self.assertEqual(len(parsed.faixas_multa), 2)
        self.assertFalse(parsed.faixas_multa[0].revogado)
        self.assertTrue(parsed.faixas_multa[1].revogado)

        achados, summary = analyze_corpus([lc], {lc.urn: parsed})
        inv = [a for a in achados if a.categoria == "multa_faixa_invertida"]
        self.assertEqual(len(inv), 1)
        self.assertEqual(inv[0].artigo, 100)
        self.assertEqual(inv[0].paragrafo, 100)
        self.assertEqual(inv[0].payload["inciso"], 100)
        ranges = summary["faixas_multa"]["ranges"]
        self.assertEqual(summary["faixas_multa"]["total_ranges"], 2)
        self.assertEqual([r["operative"] for r in ranges], [True, False])
        self.assertEqual(summary["faixas_multa"]["inverted_ranges"], 1)

    def test_wrapped_reference_does_not_hide_article_repeal(self) -> None:
        lc = self._meta(212, "LC", "212", 2020, "2020-05-10")
        text = (
            "Art. 1º Conforme disposto no\n"
            "§ 2º desta Lei. (Revogado).\n"
            "I - Multa de 80 a 30 UFM.\n"
        )
        parsed = parse_norma_text(text)

        self.assertTrue(parsed.artigos[0].revogado)
        self.assertTrue(parsed.artigo_ocorrencias[0].revogado)
        self.assertEqual(len(parsed.faixas_multa), 1)
        self.assertTrue(parsed.faixas_multa[0].revogado)

        achados, summary = analyze_corpus([lc], {lc.urn: parsed})
        inv = [a for a in achados if a.categoria == "multa_faixa_invertida"]
        self.assertEqual(inv, [])
        self.assertEqual(summary["faixas_multa"]["inverted_ranges"], 0)
        self.assertEqual([r["operative"] for r in summary["faixas_multa"]["ranges"]], [False])

    def test_repealed_suffixed_alinea_does_not_suppress_active_inciso(self) -> None:
        lc = self._meta(213, "LC", "213", 2020, "2020-05-10")
        text = (
            "Art. 1º Das penalidades:\n"
            "I - Multa de 80 a 30 UFM.\n"
            "a-A) Multa de 90 a 20 UFM (Revogado).\n"
        )
        parsed = parse_norma_text(text)

        self.assertEqual(len(parsed.faixas_multa), 2)
        self.assertFalse(parsed.faixas_multa[0].revogado)
        self.assertTrue(parsed.faixas_multa[1].revogado)

        achados, summary = analyze_corpus([lc], {lc.urn: parsed})
        inv = [a for a in achados if a.categoria == "multa_faixa_invertida"]
        self.assertEqual(len(inv), 1)
        self.assertEqual(inv[0].artigo, 100)
        self.assertEqual(inv[0].paragrafo, 0)
        self.assertEqual(inv[0].payload["inciso"], 100)
        ranges = summary["faixas_multa"]["ranges"]
        self.assertEqual(summary["faixas_multa"]["total_ranges"], 2)
        self.assertEqual([r["operative"] for r in ranges], [True, False])
        self.assertEqual(summary["faixas_multa"]["inverted_ranges"], 1)

    def test_wrapped_alinea_reference_does_not_hide_parent_repeal(self) -> None:
        lc_art = self._meta(214, "LC", "214", 2020, "2020-05-10")
        text_art = (
            "Art. 1º Conforme disposto na alínea\n"
            "a) do inciso II desta Lei. (Revogado).\n"
            "I - Multa de 80 a 30 UFM.\n"
        )
        parsed_art = parse_norma_text(text_art)
        self.assertTrue(parsed_art.artigos[0].revogado)
        self.assertTrue(parsed_art.artigo_ocorrencias[0].revogado)
        self.assertEqual(len(parsed_art.faixas_multa), 1)
        self.assertTrue(parsed_art.faixas_multa[0].revogado)

        achados_art, summary_art = analyze_corpus([lc_art], {lc_art.urn: parsed_art})
        self.assertEqual([a for a in achados_art if a.categoria == "multa_faixa_invertida"], [])
        self.assertEqual(summary_art["faixas_multa"]["inverted_ranges"], 0)
        self.assertEqual([r["operative"] for r in summary_art["faixas_multa"]["ranges"]], [False])

        lc_inc = self._meta(215, "LC", "215", 2020, "2020-05-10")
        text_inc = (
            "Art. 1º Das penalidades:\n"
            "I - Conforme disposto na alínea\n"
            "a) do inciso II desta Lei. (Revogado).\n"
            "b) Multa de 80 a 30 UFM.\n"
        )
        parsed_inc = parse_norma_text(text_inc)
        self.assertFalse(parsed_inc.artigos[0].revogado)
        self.assertEqual(len(parsed_inc.faixas_multa), 1)
        self.assertTrue(parsed_inc.faixas_multa[0].revogado)

        achados_inc, summary_inc = analyze_corpus([lc_inc], {lc_inc.urn: parsed_inc})
        self.assertEqual([a for a in achados_inc if a.categoria == "multa_faixa_invertida"], [])
        self.assertEqual(summary_inc["faixas_multa"]["inverted_ranges"], 0)
        self.assertEqual([r["operative"] for r in summary_inc["faixas_multa"]["ranges"]], [False])


class TestCatalogDateNumeralsAndDashboard(unittest.TestCase):
    def test_catalog_date_plumbing_dashboard_copy_and_brl_controls(self) -> None:
        lo_1993 = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1993-10-01;301",
            source_id=301,
            tipo_id=1,
            tipo_sigla="LO",
            tipo_descricao="Lei Ordinária",
            numero="301",
            ano=1993,
            data="1993-10-01",
            data_publicacao="1993-10-02",
            ementa="Crédito em cruzeiros reais.",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/301",
            url_pdf=None,
        )
        lo_1966 = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:1966-06-15;302",
            source_id=302,
            tipo_id=1,
            tipo_sigla="LO",
            tipo_descricao="Lei Ordinária",
            numero="302",
            ano=1966,
            data="1966-06-15",
            data_publicacao="1966-06-16",
            ementa="Crédito em cruzeiros antigos.",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/302",
            url_pdf=None,
        )
        lo_brl = NormaMeta(
            urn="urn:lex:br;parana;marechal.candido.rondon:municipal:lei:2025-05-01;303",
            source_id=303,
            tipo_id=1,
            tipo_sigla="LO",
            tipo_descricao="Lei Ordinária",
            numero="303",
            ano=2025,
            data="2025-05-01",
            data_publicacao="2025-05-02",
            ementa="Controle de orçamento e multa em BRL.",
            url_norma="https://sapl.marechalcandidorondon.pr.leg.br/norma/303",
            url_pdf=None,
        )

        text_1993 = "Art. 1º Fica aberto crédito de CR$ 200.000,00 (cem mil cruzeiros reais)."
        text_1966 = "Art. 1º Fica aberto crédito de CR$ 200.000 (cem mil cruzeiros)."
        text_brl = (
            "Art. 1º Fica aberto crédito adicional suplementar no valor de R$ 500.00.\n"
            "3.3.90.30 Material de Consumo R$ 200.00\n"
            "Art. 2º Multa de R$ 50.00 a R$ 10.00 por infração.\n"
        )

        catalog = [lo_1993, lo_1966, lo_brl]
        texts = {lo_1993.urn: text_1993, lo_1966.urn: text_1966, lo_brl.urn: text_brl}
        parsed_by_urn = {
            meta.urn: parse_norma_text(texts[meta.urn], norma_data=meta.data)
            for meta in catalog
        }

        # Dot-decimal BRL must not leak into budget totals or fine ranges
        self.assertEqual(parsed_by_urn[lo_brl.urn].creditos_orcamentarios, [])
        self.assertEqual(parsed_by_urn[lo_brl.urn].faixas_multa, [])

        achados, summary = analyze_corpus(catalog, parsed_by_urn)
        nums = [a for a in achados if a.categoria == "numeral_extenso_divergente"]
        self.assertEqual(len(nums), 2)
        by_urn = {a.urn_origem: a for a in nums}
        self.assertEqual(by_urn[lo_1993.urn].payload["moeda"], "CR$")
        self.assertIn("CR$ 200.000,00", by_urn[lo_1993.urn].detalhe)
        self.assertEqual(by_urn[lo_1966.urn].payload["moeda"], "Cr$")
        self.assertIn("Cr$ 200.000,00", by_urn[lo_1966.urn].detalhe)

        self.assertIn("valor monetário ou percentual", CATEGORY_META["numeral_extenso_divergente"][2])
        self.assertNotIn("em reais", CATEGORY_META["numeral_extenso_divergente"][2])

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "resultados"
            write_results(achados, summary, out_dir)
            generate_site(out_dir, root / "docs" / "index.html")
            html = (root / "docs" / "index.html").read_text(encoding="utf-8")
            self.assertIn("valor monetário ou percentual", html)
            self.assertIn("CR$ 200.000,00", html)
            self.assertIn("Cr$ 200.000,00", html)


if __name__ == "__main__":
    unittest.main()
