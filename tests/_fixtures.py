"""Shared test fixture helpers for BrLaw pipeline unit tests."""

from __future__ import annotations

import json
import re
from html.parser import HTMLParser
from pathlib import Path

from scripts.analyze import analyze_corpus
from scripts.parse_norma import parse_norma_text
from scripts.sources.sapl import NormaMeta
from scripts.urn import build_urn


def _resolve_site_asset_path(out_html: Path, url: str) -> tuple[Path, str]:
    m = re.fullmatch(r"\./([^?#]+)\?v=([0-9a-f]{8})", url)
    if not m:
        raise AssertionError(
            f"Expected relative versioned URL './<path>?v=<8hex>', got {url!r}"
        )
    return out_html.parent / m.group(1), m.group(2)


def _parse_data_js_payload(data_js: str) -> dict:
    m = re.fullmatch(
        r"globalThis\.MCR_SITE_DATA\s*=\s*JSON\.parse\((.+)\);\s*",
        data_js,
        re.S,
    )
    if not m:
        raise AssertionError(f"Unexpected data.js format: {data_js[:120]!r}")
    return json.loads(json.loads(m.group(1)))


def _load_generated_site(out_html: Path) -> dict:
    html = out_html.read_text(encoding="utf-8")
    css_m = re.search(r'<link\s+rel="stylesheet"\s+href="([^"]+)"\s*/?>', html)
    if not css_m:
        raise AssertionError("Missing stylesheet link in generated HTML")
    assets_m = re.search(
        r'<script\s+id="site-assets"\s+type="application/json">(.*?)</script>',
        html,
        re.S,
    )
    if not assets_m:
        raise AssertionError("Missing site-assets JSON script in generated HTML")
    script_srcs = re.findall(r'<script\s+src="([^"]+)"></script>', html)
    if len(script_srcs) != 2:
        raise AssertionError(
            f"Expected 2 external classic scripts (data.js, app.js), got {script_srcs!r}"
        )
    css_url = css_m.group(1)
    data_url, app_url = script_srcs

    css_path, css_hash = _resolve_site_asset_path(out_html, css_url)
    data_path, data_hash = _resolve_site_asset_path(out_html, data_url)
    app_path, app_hash = _resolve_site_asset_path(out_html, app_url)

    styles_css = css_path.read_text(encoding="utf-8")
    data_js = data_path.read_text(encoding="utf-8")
    app_js = app_path.read_text(encoding="utf-8")
    asset_urls_raw = assets_m.group(1)
    return {
        "html": html,
        "styles_css": styles_css,
        "data_js": data_js,
        "app_js": app_js,
        "payload": _parse_data_js_payload(data_js),
        "asset_urls": json.loads(asset_urls_raw),
        "asset_urls_raw": asset_urls_raw,
        "styles_url": css_url,
        "data_url": data_url,
        "app_url": app_url,
        "styles_path": css_path,
        "data_path": data_path,
        "app_path": app_path,
        "styles_hash": css_hash,
        "data_hash": data_hash,
        "app_hash": app_hash,
    }


def _normalize_html_ws(fragment: str) -> str:
    return re.sub(r"\s+(/?>)", r"\1", re.sub(r"\s+", " ", fragment)).strip()


def _extract_css_block(css: str, header_pattern: str) -> str | None:
    m = re.search(rf"{header_pattern}\s*\{{", css)
    if not m:
        return None
    depth = 1
    pos = m.end()
    n = len(css)
    while pos < n and depth > 0:
        if css[pos] == "{":
            depth += 1
        elif css[pos] == "}":
            depth -= 1
        pos += 1
    return css[m.end() : pos - 1] if depth == 0 else None


EXPECTED_CATEGORIES = {
    "anterioridade_e_irretroatividade_tributaria",
    "revogacao_duplicada",
    "publicacao_anterior_sancao",
    "vigencia_anterior_sancao",
    "clausula_revogacao_generica",
    "delegacao_decreto_reserva_legal",
    "hierarquia_normativa",
    "colisao_normativa_simultanea",
    "quorum_insuficiente",
    "paragrafo_unico_com_numerado",
    "credito_adicional_soma_incorreta",
    "credito_adicional_sem_fonte_ou_ilimitado",
    "numeral_extenso_divergente",
    "multa_faixa_invertida",
    "multa_faixas_incompativeis",
    "numeracao_duplicada",
    "formatacao_artigo_lc95",
    "salto_numeracao_artigo",
    "paragrafo_unico_numerado",
    "paragrafo_duplicado",
    "salto_numeracao_paragrafo",
    "inciso_duplicado",
    "salto_numeracao_inciso",
    "alinea_duplicada",
    "salto_numeracao_alinea",
    "data_impossivel",
    "prazo_vencido_na_publicacao",
    "palavra_repetida",
    "remissao_futura",
    "remissao_norma_revogada",
    "remissao_artigo_inexistente",
    "remissao_artigo_revogado",
    "despesa_pessoal_periodo_eleitoral_lrf",
    "remissao_dispositivo_duplicado",
    "vinculacao_salario_minimo",
    "anexo_normativo_ausente",
    "comando_alterador_divergente",
}

_TIPO_INFO = {
    "LO": (1, "Lei Ordinária"),
    "LC": (2, "Lei Complementar"),
    "LOM": (3, "Lei Orgânica"),
    "ELO": (11, "Emenda à Lei Orgânica"),
    "DL": (12, "Decreto Legislativo"),
}


def _make_meta(
    source_id: int,
    tipo_sigla: str,
    numero: str,
    data: str,
    *,
    data_publicacao: str | None = None,
    ementa: str | None = None,
    materia_id: int | None = None,
) -> NormaMeta:
    tipo_id, tipo_desc = _TIPO_INFO[tipo_sigla]
    ano = int(data[:4])
    return NormaMeta(
        urn=build_urn(
            "M",
            tipo_sigla,
            data,
            numero,
            estado="Paraná",
            municipio="Marechal Cândido Rondon",
        ),
        source_id=source_id,
        tipo_id=tipo_id,
        tipo_sigla=tipo_sigla,
        tipo_descricao=tipo_desc,
        numero=numero,
        ano=ano,
        data=data,
        data_publicacao=data_publicacao,
        ementa=ementa or f"Ementa {tipo_sigla} {numero}/{ano}",
        url_norma=f"https://sapl.marechalcandidorondon.pr.leg.br/norma/{source_id}",
        url_pdf=None,
        materia_id=materia_id,
    )


def _run_fixture(
    entries: list[tuple[NormaMeta, str]],
    *,
    quorum_config: dict | None = None,
    votacoes: list[dict] | None = None,
):
    catalog = [m for m, _ in entries]
    parsed = {m.urn: parse_norma_text(txt) for m, txt in entries}
    return analyze_corpus(
        catalog, parsed, quorum_config=quorum_config, votacoes=votacoes
    )


def _build_negative_control_cases() -> list[dict]:
    lc_target = _make_meta(10, "LC", "10", "2010-05-10", data_publicacao="2010-05-11")
    lc_rep1 = _make_meta(20, "LC", "20", "2015-03-01", data_publicacao="2015-03-02")
    lc_rep2 = _make_meta(30, "LC", "30", "2018-06-15", data_publicacao="2018-06-16")
    lc_rep_same_day = _make_meta(
        31, "LC", "31", "2015-03-01", data_publicacao="2015-03-02"
    )

    lc_well_parsed = _make_meta(
        40, "LC", "40", "2020-03-01", data_publicacao="2020-03-02"
    )
    text_well_parsed = (
        "Art. 1º Primeira regra.\n"
        "Art. 2º Segunda regra.\n"
        "Art. 3º Esta lei entra em vigor na data de sua publicação.\n"
    )

    lo_future_target = _make_meta(
        50, "LO", "5400", "2022-01-20", data_publicacao="2022-01-21"
    )
    lo_past_target = _make_meta(
        51, "LO", "4900", "2017-01-20", data_publicacao="2017-01-21"
    )

    return [
        {
            "name": "revogacao_duplicada",
            "categoria": "revogacao_duplicada",
            "lean_token": "BrLaw.Evidencia.RevogacaoDuplicadaConfere",
            "bad": [
                (lc_target, "Art. 1º Norma base.\n"),
                (lc_rep1, "Art. 1º Fica revogada a Lei Complementar nº 10/2010.\n"),
                (lc_rep2, "Art. 1º Fica revogada a Lei Complementar nº 10/2010.\n"),
            ],
            "clean": [
                [
                    (lc_target, "Art. 1º Norma base.\n"),
                    (lc_rep1, "Art. 1º Fica revogada a Lei Complementar nº 10/2010.\n"),
                    (lc_rep2, "Art. 1º Disposição sem nova revogação.\n"),
                ],
                [
                    (lc_target, "Art. 1º Norma base.\n"),
                    (lc_rep1, "Art. 1º Fica revogada a Lei Complementar nº 10/2010.\n"),
                    (
                        lc_rep_same_day,
                        "Art. 1º Fica revogada a Lei Complementar nº 10/2010.\n",
                    ),
                ],
                [
                    (lc_target, "Art. 1º Norma base.\n"),
                    (
                        lc_rep1,
                        "Art. 1º Fica revogada a Lei Complementar nº 10/2010.\n"
                        "Art. 2º Fica revogada a Lei Complementar nº 10/2010.\n",
                    ),
                ],
            ],
            "expect": {
                "norma_origem": "LC 30/2018",
                "norma_alvo": "LC 10/2010",
                "payload_subset": {
                    "primeira": 20150301,
                    "segunda": 20180615,
                    "base_data": "sancaoCatalogo",
                },
            },
        },
        {
            "name": "publicacao_anterior_sancao",
            "categoria": "publicacao_anterior_sancao",
            "lean_token": "BrLaw.Evidencia.PublicacaoAnteriorSancaoExtraidaConfere",
            "bad": [
                (
                    _make_meta(
                        100, "LO", "100", "2018-06-15", data_publicacao="2018-06-10"
                    ),
                    "Art. 1º Regra.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(
                            100, "LO", "100", "2018-06-15", data_publicacao="2018-06-15"
                        ),
                        "Art. 1º Regra.\n",
                    )
                ],
                [
                    (
                        _make_meta(
                            100, "LO", "100", "2018-06-15", data_publicacao=None
                        ),
                        "Art. 1º Regra.\n",
                    )
                ],
            ],
            "expect": {
                "norma_origem": "LO 100/2018",
                "payload": {"data_sancao": 20180615, "data_publicacao": 20180610},
            },
        },
        {
            "name": "vigencia_anterior_sancao",
            "categoria": "vigencia_anterior_sancao",
            "lean_token": "BrLaw.Evidencia.VigenciaAnteriorSancaoExtraidaConfere",
            "bad": [
                (
                    _make_meta(105, "LO", "105", "2016-02-18", data_publicacao=None),
                    (
                        "Art. 1º Regra.\n"
                        "Art. 2º Esta Lei entrará em vigor em 1º de fevereiro de 2016.\n"
                        "Gabinete do Prefeito, em 18 de fevereiro de 2016.\n"
                    ),
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(
                            105, "LO", "105", "2013-05-11", data_publicacao=None
                        ),
                        (
                            "Art. 1º Regra.\n"
                            "Art. 2º Esta Lei entra em vigor no dia 1º de maio de 2013.\n"
                            "Gabinete do Prefeito, em 22 de abril de 2013.\n"
                        ),
                    )
                ],
                [
                    (
                        _make_meta(
                            105, "LO", "105", "2016-02-18", data_publicacao=None
                        ),
                        (
                            "Art. 1º Regra.\n"
                            "Art. 2º Esta Lei entra em vigor na data de sua publicação, "
                            "retroagindo seus efeitos a 1º de fevereiro de 2016.\n"
                            "Gabinete do Prefeito, em 18 de fevereiro de 2016.\n"
                        ),
                    )
                ],
                [
                    (
                        _make_meta(
                            105, "LO", "105", "2016-02-18", data_publicacao=None
                        ),
                        (
                            "Art. 1º Regra.\n"
                            "Art. 2º Esta Lei entrará em vigor em 1º de fevereiro de 2016, "
                            "com efeitos retroativos.\n"
                            "Gabinete do Prefeito, em 18 de fevereiro de 2016.\n"
                        ),
                    )
                ],
            ],
            "expect": {
                "norma_origem": "LO 105/2016",
                "payload": {
                    "data_vigencia": 20160201,
                    "data_sancao_catalogo": 20160218,
                    "data_assinatura_texto": 20160218,
                    "declara_retroatividade": False,
                },
            },
        },
        {
            "name": "clausula_revogacao_generica",
            "categoria": "clausula_revogacao_generica",
            "lean_token": "BrLaw.Evidencia.ClausulaRevogacaoGenericaConfere",
            "bad": [
                (
                    _make_meta(
                        101, "LO", "101", "2001-04-27", data_publicacao="2001-04-28"
                    ),
                    "Art. 1º Disposição.\nArt. 2º Revogam-se as disposições em contrário.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(
                            101, "LO", "101", "2001-04-26", data_publicacao="2001-04-27"
                        ),
                        "Art. 1º Disposição.\nArt. 2º Revogam-se as disposições em contrário.\n",
                    )
                ],
                [
                    (
                        _make_meta(
                            101, "LO", "101", "2001-04-27", data_publicacao="2001-04-28"
                        ),
                        "Art. 1º Disposição.\nArt. 2º Esta lei entra em vigor na data de sua publicação.\n",
                    )
                ],
            ],
            "expect": {
                "norma_origem": "LO 101/2001",
                "payload": {"data_norma": 20010427},
            },
        },
        {
            "name": "anterioridade_e_irretroatividade_tributaria",
            "categoria": "anterioridade_e_irretroatividade_tributaria",
            "lean_token": "BrLaw.Evidencia.AnterioridadeTributariaConfere",
            "bad": [
                (
                    _make_meta(
                        102,
                        "LC",
                        "102",
                        "2019-10-15",
                        data_publicacao="2019-10-16",
                        ementa="Institui a taxa de fiscalização municipal.",
                    ),
                    "Art. 1º Fica instituída a taxa de fiscalização municipal no valor de R$ 100,00.\n"
                    "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(
                            102,
                            "LC",
                            "102",
                            "2019-09-01",
                            data_publicacao="2019-09-02",
                            ementa="Institui a taxa de fiscalização municipal.",
                        ),
                        "Art. 1º Fica instituída a taxa de fiscalização municipal no valor de R$ 100,00.\n"
                        "Art. 2º Esta Lei entra em vigor em 1º de janeiro de 2020.\n",
                    )
                ],
                [
                    (
                        _make_meta(
                            102,
                            "LO",
                            "102",
                            "2015-12-23",
                            data_publicacao="2015-12-23",
                            ementa="Atualiza a Planta Genérica de Valores do IPTU.",
                        ),
                        "Art. 1º Fica atualizada a base de cálculo do IPTU conforme a Planta Genérica de Valores.\n"
                        "Art. 2º Esta Lei entra em vigor em 1º de janeiro de 2016.\n",
                    )
                ],
                [
                    (
                        _make_meta(
                            102,
                            "LC",
                            "102",
                            "2020-12-08",
                            data_publicacao="2020-12-10",
                            ementa="Concede isenção da taxa de licença de publicidade.",
                        ),
                        "Art. 1º Fica concedida isenção da taxa de licença de publicidade; a taxa não se aplica às entidades beneficentes.\n"
                        "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n",
                    )
                ],
            ],
            "expect": {
                "norma_origem": "LC 102/2019",
                "payload_subset": {
                    "publicacao": [2019, 10, 16],
                    "efeitos": [2019, 10, 16],
                    "especie": "taxa",
                    "onera_contribuinte": True,
                },
            },
        },
        {
            "name": "hierarquia_normativa_revogacao",
            "categoria": "hierarquia_normativa",
            "lean_token": "BrLaw.Regras.podeAlterar",
            "bad": [
                (lc_target, "Art. 1º Norma complementar.\n"),
                (
                    _make_meta(
                        200, "LO", "200", "2018-06-15", data_publicacao="2018-06-16"
                    ),
                    "Art. 1º Fica revogada a Lei Complementar nº 10/2010.\n",
                ),
            ],
            "clean": [
                [
                    (lc_target, "Art. 1º Norma complementar.\n"),
                    (
                        _make_meta(
                            200, "LC", "200", "2018-06-15", data_publicacao="2018-06-16"
                        ),
                        "Art. 1º Fica revogada a Lei Complementar nº 10/2010.\n",
                    ),
                ]
            ],
            "expect": {
                "norma_origem": "LO 200/2018",
                "norma_alvo": "LC 10/2010",
                "detalhe_contains": "revogar",
                "payload": {"origem": "leiOrdinaria", "alvo": "leiComplementar"},
            },
        },
        {
            "name": "hierarquia_normativa_alteracao",
            "categoria": "hierarquia_normativa",
            "lean_token": "BrLaw.Regras.podeAlterar",
            "bad": [
                (lc_target, "Art. 1º Norma complementar.\n"),
                (
                    _make_meta(
                        201, "LO", "201", "2018-06-15", data_publicacao="2018-06-16"
                    ),
                    "Art. 1º Altera a Lei Complementar nº 10/2010.\n",
                ),
            ],
            "clean": [
                [
                    (lc_target, "Art. 1º Norma complementar.\n"),
                    (
                        _make_meta(
                            201, "LC", "201", "2018-06-15", data_publicacao="2018-06-16"
                        ),
                        "Art. 1º Altera a Lei Complementar nº 10/2010.\n",
                    ),
                ]
            ],
            "expect": {
                "norma_origem": "LO 201/2018",
                "norma_alvo": "LC 10/2010",
                "detalhe_contains": "alterar",
                "payload": {"origem": "leiOrdinaria", "alvo": "leiComplementar"},
            },
        },
        {
            "name": "paragrafo_unico_com_numerado",
            "categoria": "paragrafo_unico_com_numerado",
            "lean_token": "BrLaw.Evidencia.CoexistenciaParagrafoUnicoConfere",
            "bad": [
                (
                    _make_meta(
                        300, "LO", "300", "2020-04-10", data_publicacao="2020-04-11"
                    ),
                    "Art. 1º Regra geral.\nParágrafo único. Detalhe único.\n§ 1º Primeiro parágrafo.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(
                            300, "LO", "300", "2020-04-10", data_publicacao="2020-04-11"
                        ),
                        "Art. 1º Regra geral.\nParágrafo único. Detalhe único.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 300/2020",
                "artigo": 100,
                "payload": {"paragrafos": [1, 100]},
            },
        },
        {
            "name": "credito_adicional_soma_incorreta",
            "categoria": "credito_adicional_soma_incorreta",
            "lean_token": "BrLaw.Evidencia.CreditoAdicionalSomaIncorretaExtraidaConfere",
            "bad": [
                (
                    _make_meta(
                        400, "LO", "400", "2020-05-10", data_publicacao="2020-05-11"
                    ),
                    "Art. 1º Fica aberto crédito adicional suplementar no valor de R$ 100.000,00:\n"
                    "3.3.90.30.0000 - Material de Consumo R$ 40.000,00\n"
                    "3.3.90.39.0000 - Serviços R$ 50.000,00\n"
                    "TOTAL R$ 100.000,00\n"
                    "Art. 2º Vigência.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(
                            400, "LO", "400", "2020-05-10", data_publicacao="2020-05-11"
                        ),
                        "Art. 1º Fica aberto crédito adicional suplementar no valor de R$ 100.000,00:\n"
                        "3.3.90.30.0000 - Material de Consumo R$ 40.000,00\n"
                        "3.3.90.39.0000 - Serviços R$ 60.000,00\n"
                        "TOTAL R$ 100.000,00\n"
                        "Art. 2º Vigência.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 400/2020",
                "payload": {"declarado": 10000000, "parcelas": [4000000, 5000000]},
            },
        },
        {
            "name": "credito_adicional_sem_fonte_ou_ilimitado",
            "categoria": "credito_adicional_sem_fonte_ou_ilimitado",
            "lean_token": "BrLaw.Regras.creditoIlegal",
            "bad": [
                (
                    _make_meta(
                        401, "LO", "401", "2020-05-10", data_publicacao="2020-05-11"
                    ),
                    "Art. 1º Fica o Poder Executivo autorizado a abrir créditos suplementares para "
                    "atender às despesas decorrentes da implantação deste Plano.\n"
                    "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(
                            401, "LO", "401", "2020-05-10", data_publicacao="2020-05-11"
                        ),
                        "Art. 1º Fica o Poder Executivo autorizado a abrir crédito adicional "
                        "suplementar no valor de até R$ 100.000,00 (cem mil reais).\n"
                        "Art. 2º Servirá de recurso para a cobertura do crédito de que trata o "
                        "artigo anterior, na forma do art. 43, § 1º, inciso III, da Lei Federal "
                        "nº 4.320/1964, a redução parcial da seguinte dotação:\n"
                        "3.3.90.30.0000 - Material de Consumo R$ 100.000,00\n"
                        "Art. 3º Esta Lei entra em vigor na data de sua publicação.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 401/2020",
                "payload": {
                    "eh_loa": False,
                    "eh_extraordinario": False,
                    "teto_centavos": None,
                    "fonte": "ausente",
                    "cobertura_centavos": None,
                },
            },
        },
        {
            "name": "numeral_extenso_divergente",
            "categoria": "numeral_extenso_divergente",
            "lean_token": "BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere",
            "bad": [
                (
                    _make_meta(
                        450, "LO", "450", "2023-08-10", data_publicacao="2023-08-11"
                    ),
                    "Art. 1º Fica autorizado o repasse de R$ 1.500,00 (dois mil reais).\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(
                            450, "LO", "450", "2023-08-10", data_publicacao="2023-08-11"
                        ),
                        "Art. 1º Fica autorizado o repasse de R$ 1.500,00 (um mil e quinhentos reais).\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 450/2023",
                "payload_subset": {
                    "unidade": "centavos",
                    "numerico": 150000,
                    "por_extenso": 200000,
                },
            },
        },
        {
            "name": "numeracao_duplicada",
            "categoria": "numeracao_duplicada",
            "lean_token": "BrLaw.Evidencia.DuplicadoExtraidoConfere",
            "bad": [
                (
                    _make_meta(
                        500, "LO", "500", "2021-07-01", data_publicacao="2021-07-02"
                    ),
                    "Art. 1º Primeira disposição.\n"
                    "Art. 2º Segunda disposição inicial.\n"
                    "Art. 2º Segunda disposição repetida com outro texto.\n"
                    "Art. 3º Terceira disposição.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(
                            500, "LO", "500", "2021-07-01", data_publicacao="2021-07-02"
                        ),
                        "Art. 1º Primeira disposição.\n"
                        "Art. 2º Segunda disposição inicial.\n"
                        "Art. 3º Terceira disposição.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 500/2021",
                "artigo": 200,
                "payload_subset": {"duplicados": [200]},
            },
        },
        {
            "name": "data_impossivel",
            "categoria": "data_impossivel",
            "lean_token": "BrLaw.Evidencia.DataExtraidaConfere",
            "bad": [
                (
                    _make_meta(
                        600, "LO", "600", "2024-03-01", data_publicacao="2024-03-02"
                    ),
                    "Art. 1º O relatório será entregue até 31 de abril de 2024.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(
                            600, "LO", "600", "2024-03-01", data_publicacao="2024-03-02"
                        ),
                        "Art. 1º O relatório será entregue até 30 de abril de 2024.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 600/2024",
                "payload": {"dia": 31, "mes": 4, "ano": 2024},
            },
        },
        {
            "name": "prazo_vencido_na_publicacao",
            "categoria": "prazo_vencido_na_publicacao",
            "lean_token": "BrLaw.Evidencia.PrazoVencidoExtraidoConfere",
            "bad": [
                (
                    _make_meta(
                        700, "LO", "700", "2024-05-10", data_publicacao="2024-05-11"
                    ),
                    "Art. 1º O conselho deverá apresentar até 10 de maio de 2024.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(
                            700, "LO", "700", "2024-05-10", data_publicacao="2024-05-10"
                        ),
                        "Art. 1º O conselho deverá apresentar até 10 de maio de 2024.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 700/2024",
                "payload": {"prazo": 20240510, "publicacao": 20240511},
            },
        },
        {
            "name": "palavra_repetida",
            "categoria": "palavra_repetida",
            "lean_token": "BrLaw.Evidencia.PalavraRepetidaExtraidaConfere",
            "bad": [
                (
                    _make_meta(
                        800, "LO", "800", "2024-06-01", data_publicacao="2024-06-02"
                    ),
                    "Art. 1º O conselho conselho deliberará mensalmente.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(
                            800, "LO", "800", "2024-06-01", data_publicacao="2024-06-02"
                        ),
                        "Art. 1º O conselho deliberará mensalmente.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 800/2024",
                "payload": {"palavras": ["conselho", "conselho"]},
            },
        },
        {
            "name": "remissao_futura",
            "categoria": "remissao_futura",
            "lean_token": "BrLaw.Evidencia.RemissaoFuturaConfere",
            "bad": [
                (
                    _make_meta(
                        900, "LO", "900", "2018-06-15", data_publicacao="2018-06-16"
                    ),
                    "Art. 1º Aplica-se a Lei nº 5400/2022.\n",
                ),
                (lo_future_target, "Art. 1º Norma posterior.\n"),
            ],
            "clean": [
                [
                    (
                        _make_meta(
                            900, "LO", "900", "2018-06-15", data_publicacao="2018-06-16"
                        ),
                        "Art. 1º Aplica-se a Lei nº 4900/2017.\n",
                    ),
                    (lo_past_target, "Art. 1º Norma anterior.\n"),
                ]
            ],
            "expect": {
                "norma_origem": "LO 900/2018",
                "norma_alvo": "LO 5400/2022",
                "payload_subset": {"data_origem": 20180615, "data_alvo": 20220120},
            },
        },
        {
            "name": "remissao_norma_revogada",
            "categoria": "remissao_norma_revogada",
            "lean_token": "BrLaw.Evidencia.RemissaoNormaRevogadaConfere",
            "bad": [
                (lc_target, "Art. 1º Norma antiga.\n"),
                (
                    lc_rep1,
                    "Art. 1º Fica revogada, na íntegra, a Lei Complementar nº 10/2010.\n",
                ),
                (
                    _make_meta(
                        910, "LC", "910", "2020-08-10", data_publicacao="2020-08-11"
                    ),
                    "Art. 1º Aplica-se o art. 1º da Lei Complementar nº 10/2010.\n",
                ),
            ],
            "clean": [
                [
                    (lc_target, "Art. 1º Norma vigente.\n"),
                    (lc_rep1, "Art. 1º Sem revogação.\n"),
                    (
                        _make_meta(
                            910, "LC", "910", "2020-08-10", data_publicacao="2020-08-11"
                        ),
                        "Art. 1º Aplica-se o art. 1º da Lei Complementar nº 10/2010.\n",
                    ),
                ]
            ],
            "expect": {
                "norma_origem": "LC 910/2020",
                "norma_alvo": "LC 10/2010",
                "payload_subset": {"revogada": True, "esperado": "normaRevogada"},
            },
        },
        {
            "name": "remissao_artigo_inexistente_out_of_bounds",
            "categoria": "remissao_artigo_inexistente",
            "lean_token": ".artigoInexistente",
            "bad": [
                (lc_well_parsed, text_well_parsed),
                (
                    _make_meta(
                        920, "LC", "920", "2024-06-15", data_publicacao="2024-06-16"
                    ),
                    "Art. 1º Aplica-se o art. 99 da Lei Complementar nº 40/2020.\n",
                ),
            ],
            "clean": [
                [
                    (lc_well_parsed, text_well_parsed),
                    (
                        _make_meta(
                            920, "LC", "920", "2024-06-15", data_publicacao="2024-06-16"
                        ),
                        "Art. 1º Aplica-se o art. 3º da Lei Complementar nº 40/2020.\n",
                    ),
                ]
            ],
            "expect": {
                "norma_origem": "LC 920/2024",
                "norma_alvo": "LC 40/2020",
                "artigo": 9900,
                "payload_subset": {"esperado": "artigoInexistente"},
            },
        },
        {
            "name": "remissao_artigo_inexistente_missing_suffix",
            "categoria": "remissao_artigo_inexistente",
            "lean_token": ".artigoInexistente",
            "bad": [
                (lc_well_parsed, text_well_parsed),
                (
                    _make_meta(
                        921, "LC", "921", "2024-06-15", data_publicacao="2024-06-16"
                    ),
                    "Art. 1º Aplica-se o art. 2º-A da Lei Complementar nº 40/2020.\n",
                ),
            ],
            "clean": [
                [
                    (lc_well_parsed, text_well_parsed),
                    (
                        _make_meta(
                            921, "LC", "921", "2024-06-15", data_publicacao="2024-06-16"
                        ),
                        "Art. 1º Aplica-se o art. 2º da Lei Complementar nº 40/2020.\n",
                    ),
                ]
            ],
            "expect": {
                "norma_origem": "LC 921/2024",
                "norma_alvo": "LC 40/2020",
                "artigo": 201,
                "payload_subset": {"esperado": "artigoInexistente"},
            },
        },
        {
            "name": "remissao_artigo_revogado_inline_marker",
            "categoria": "remissao_artigo_revogado",
            "lean_token": ".artigoRevogado",
            "bad": [
                (
                    lc_target,
                    "Art. 1º Primeira regra.\n"
                    "Art. 2º (Revogado)\n"
                    "Art. 3º Esta lei entra em vigor na data de sua publicação.\n",
                ),
                (
                    _make_meta(
                        930, "LC", "930", "2024-06-15", data_publicacao="2024-06-16"
                    ),
                    "Art. 1º Aplica-se o art. 2º da Lei Complementar nº 10/2010.\n",
                ),
            ],
            "clean": [
                [
                    (
                        lc_target,
                        "Art. 1º Primeira regra.\n"
                        "Art. 2º Segunda regra vigente.\n"
                        "Art. 3º Esta lei entra em vigor na data de sua publicação.\n",
                    ),
                    (
                        _make_meta(
                            930, "LC", "930", "2024-06-15", data_publicacao="2024-06-16"
                        ),
                        "Art. 1º Aplica-se o art. 2º da Lei Complementar nº 10/2010.\n",
                    ),
                ]
            ],
            "expect": {
                "norma_origem": "LC 930/2024",
                "norma_alvo": "LC 10/2010",
                "artigo": 200,
                "payload_subset": {"esperado": "artigoRevogado"},
            },
        },
        {
            "name": "remissao_artigo_revogado_external_repeal",
            "categoria": "remissao_artigo_revogado",
            "lean_token": "BrLaw.Evidencia.RemissaoArtigoRevogadoConfere",
            "bad": [
                (
                    lc_target,
                    "Art. 1º Primeira regra.\n"
                    "Art. 2º Segunda regra.\n"
                    "Art. 3º Esta lei entra em vigor na data de sua publicação.\n",
                ),
                (
                    lc_rep1,
                    "Art. 1º Fica revogado o art. 2º da Lei Complementar nº 10/2010.\n",
                ),
                (
                    _make_meta(
                        931, "LC", "931", "2024-06-15", data_publicacao="2024-06-16"
                    ),
                    "Art. 1º Aplica-se o art. 2º da Lei Complementar nº 10/2010.\n",
                ),
            ],
            "clean": [
                [
                    (
                        lc_target,
                        "Art. 1º Primeira regra.\n"
                        "Art. 2º Segunda regra.\n"
                        "Art. 3º Esta lei entra em vigor na data de sua publicação.\n",
                    ),
                    (lc_rep1, "Art. 1º Disposição sem revogação de artigo.\n"),
                    (
                        _make_meta(
                            931, "LC", "931", "2024-06-15", data_publicacao="2024-06-16"
                        ),
                        "Art. 1º Aplica-se o art. 2º da Lei Complementar nº 10/2010.\n",
                    ),
                ]
            ],
            "expect": {
                "norma_origem": "LC 931/2024",
                "norma_alvo": "LC 10/2010",
                "artigo": 200,
                "payload_subset": {"esperado": "artigoRevogado"},
            },
        },
        {
            "name": "remissao_dispositivo_duplicado",
            "categoria": "remissao_dispositivo_duplicado",
            "lean_token": "BrLaw.Evidencia.RemissaoDispositivoDuplicadoConfere",
            "bad": [
                (
                    _make_meta(
                        935, "LO", "935", "2024-06-15", data_publicacao="2024-06-16"
                    ),
                    "Art. 1º Aplica-se o disposto no art. 2º desta Lei.\n"
                    "Art. 2º Primeira regra.\n"
                    "Art. 2º Segunda regra.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(
                            935, "LO", "935", "2024-06-15", data_publicacao="2024-06-16"
                        ),
                        "Art. 1º Aplica-se o disposto no art. 2º desta Lei.\n"
                        "Art. 2º Primeira regra.\n"
                        "Art. 3º Segunda regra.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 935/2024",
                "norma_alvo": "LO 935/2024",
                "payload_subset": {"modo": "interna_explicita"},
            },
        },
        {
            "name": "formatacao_artigo_lc95",
            "categoria": "formatacao_artigo_lc95",
            "lean_token": "BrLaw.Evidencia.ArtigoFormatacaoLC95Confere",
            "bad": [
                (
                    _make_meta(
                        940, "LO", "940", "2020-06-01", data_publicacao="2020-06-02"
                    ),
                    "Art. 1º Um.\nArt. 10º Dez com ordinal indevido.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(
                            940, "LO", "940", "2020-06-01", data_publicacao="2020-06-02"
                        ),
                        "Art. 1º Um.\nArt. 10. Dez com cardinal correto.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 940/2020",
                "payload": {
                    "numero": 10,
                    "usa_prefixo_art": True,
                    "usa_ordinal": True,
                    "data_sancao": 20200601,
                },
            },
        },
        {
            "name": "salto_numeracao_artigo",
            "categoria": "salto_numeracao_artigo",
            "lean_token": "BrLaw.Evidencia.SaltoExtraidoConfere",
            "bad": [
                (
                    _make_meta(
                        941, "LO", "941", "2020-06-01", data_publicacao="2020-06-02"
                    ),
                    "Art. 1º Primeiro.\nArt. 2º Segundo.\nArt. 4º Quarto.\nArt. 5º Esta lei entra em vigor na data de sua publicação.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(
                            941, "LO", "941", "2020-06-01", data_publicacao="2020-06-02"
                        ),
                        "Art. 1º Primeiro.\nArt. 2º Segundo.\nArt. 3º Terceiro.\nArt. 4º Esta lei entra em vigor na data de sua publicação.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 941/2020",
                "payload_subset": {"anterior": 200, "posterior": 400},
            },
        },
        {
            "name": "paragrafo_unico_numerado",
            "categoria": "paragrafo_unico_numerado",
            "lean_token": "BrLaw.Evidencia.ParagrafoUnicoNumeradoConfere",
            "bad": [
                (
                    _make_meta(
                        942, "LO", "942", "2020-06-01", data_publicacao="2020-06-02"
                    ),
                    "Art. 1º Regra.\n§ 1º Único parágrafo numerado.\nArt. 2º Vigência.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(
                            942, "LO", "942", "2020-06-01", data_publicacao="2020-06-02"
                        ),
                        "Art. 1º Regra.\nParágrafo único. Único parágrafo correto.\nArt. 2º Vigência.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 942/2020",
                "artigo": 100,
                "payload": {"ativos": [100], "revogados": []},
            },
        },
        {
            "name": "paragrafo_duplicado",
            "categoria": "paragrafo_duplicado",
            "lean_token": "BrLaw.Evidencia.DuplicadoExtraidoConfere",
            "bad": [
                (
                    _make_meta(
                        943, "LO", "943", "2020-06-01", data_publicacao="2020-06-02"
                    ),
                    "Art. 1º Regra.\n§ 1º Primeiro.\n§ 2º Segundo A.\n§ 2º Segundo B.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(
                            943, "LO", "943", "2020-06-01", data_publicacao="2020-06-02"
                        ),
                        "Art. 1º Regra.\n§ 1º Primeiro.\n§ 2º Segundo.\n§ 3º Terceiro.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 943/2020",
                "artigo": 100,
                "payload_subset": {"duplicados": [200]},
            },
        },
        {
            "name": "salto_numeracao_paragrafo",
            "categoria": "salto_numeracao_paragrafo",
            "lean_token": "BrLaw.Evidencia.SaltoExtraidoConfere",
            "bad": [
                (
                    _make_meta(
                        944, "LO", "944", "2020-06-01", data_publicacao="2020-06-02"
                    ),
                    "Art. 1º Regra.\n§ 1º Primeiro.\n§ 3º Terceiro.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(
                            944, "LO", "944", "2020-06-01", data_publicacao="2020-06-02"
                        ),
                        "Art. 1º Regra.\n§ 1º Primeiro.\n§ 2º Segundo.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 944/2020",
                "artigo": 100,
                "payload_subset": {"anterior": 100, "posterior": 300},
            },
        },
        {
            "name": "inciso_duplicado",
            "categoria": "inciso_duplicado",
            "lean_token": "BrLaw.Evidencia.DuplicadoExtraidoConfere",
            "bad": [
                (
                    _make_meta(
                        945, "LO", "945", "2020-06-01", data_publicacao="2020-06-02"
                    ),
                    "Art. 1º Regra:\nI - primeiro;\nII - segundo A;\nII - segundo B.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(
                            945, "LO", "945", "2020-06-01", data_publicacao="2020-06-02"
                        ),
                        "Art. 1º Regra:\nI - primeiro;\nII - segundo;\nIII - terceiro.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 945/2020",
                "artigo": 100,
                "payload_subset": {"duplicados": [200]},
            },
        },
        {
            "name": "salto_numeracao_inciso",
            "categoria": "salto_numeracao_inciso",
            "lean_token": "BrLaw.Evidencia.SaltoExtraidoConfere",
            "bad": [
                (
                    _make_meta(
                        946, "LO", "946", "2020-06-01", data_publicacao="2020-06-02"
                    ),
                    "Art. 1º Regra:\nI - primeiro;\nIII - terceiro.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(
                            946, "LO", "946", "2020-06-01", data_publicacao="2020-06-02"
                        ),
                        "Art. 1º Regra:\nI - primeiro;\nII - segundo.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 946/2020",
                "artigo": 100,
                "payload_subset": {"anterior": 100, "posterior": 300},
            },
        },
        {
            "name": "alinea_duplicada",
            "categoria": "alinea_duplicada",
            "lean_token": "BrLaw.Evidencia.DuplicadoExtraidoConfere",
            "bad": [
                (
                    _make_meta(
                        947, "LO", "947", "2020-06-01", data_publicacao="2020-06-02"
                    ),
                    "Art. 1º Regra:\nI - primeiro:\na) item A;\nb) item B1;\nb) item B2.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(
                            947, "LO", "947", "2020-06-01", data_publicacao="2020-06-02"
                        ),
                        "Art. 1º Regra:\nI - primeiro:\na) item A;\nb) item B;\nc) item C.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 947/2020",
                "artigo": 100,
                "payload_subset": {"duplicados": [200]},
            },
        },
        {
            "name": "salto_numeracao_alinea",
            "categoria": "salto_numeracao_alinea",
            "lean_token": "BrLaw.Evidencia.SaltoExtraidoConfere",
            "bad": [
                (
                    _make_meta(
                        948, "LO", "948", "2020-06-01", data_publicacao="2020-06-02"
                    ),
                    "Art. 1º Regra:\nI - primeiro:\na) item A;\nc) item C.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(
                            948, "LO", "948", "2020-06-01", data_publicacao="2020-06-02"
                        ),
                        "Art. 1º Regra:\nI - primeiro:\na) item A;\nb) item B.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LO 948/2020",
                "artigo": 100,
                "payload_subset": {"anterior": 100, "posterior": 300},
            },
        },
        {
            "name": "multa_faixa_invertida",
            "categoria": "multa_faixa_invertida",
            "lean_token": "BrLaw.Evidencia.FaixaMultaInvertidaExtraidaConfere",
            "bad": [
                (
                    _make_meta(
                        949, "LC", "949", "2020-06-01", data_publicacao="2020-06-02"
                    ),
                    "Art. 1º Pela infração ao art. 1º desta Lei, aplicável ao proprietário, multa de 80 a 30 UFM.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(
                            949, "LC", "949", "2020-06-01", data_publicacao="2020-06-02"
                        ),
                        "Art. 1º Pela infração ao art. 1º desta Lei, aplicável ao proprietário, multa de 30 a 80 UFM.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LC 949/2020",
                "artigo": 100,
                "payload_subset": {"min_value": 8000, "max_value": 3000},
            },
        },
        {
            "name": "multa_faixas_incompativeis",
            "categoria": "multa_faixas_incompativeis",
            "lean_token": "BrLaw.Regras.faixasCompativeis 1000 2000 3000 6000 = false",
            "bad": [
                (
                    _make_meta(
                        950, "LC", "950", "2020-06-01", data_publicacao="2020-06-02"
                    ),
                    "Art. 5º Proibição geral.\nParágrafo único. Pela infração ao art. 5º desta Lei, aplicável ao proprietário, multa de 10 a 20 UFM.\n",
                ),
                (
                    _make_meta(
                        951, "LC", "951", "2021-06-01", data_publicacao="2021-06-02"
                    ),
                    "Art. 1º Pela infração ao art. 5º da Lei Complementar nº 950/2020, aplicável ao proprietário, multa de 30 a 60 UFM.\n",
                ),
            ],
            "clean": [
                [
                    (
                        _make_meta(
                            950, "LC", "950", "2020-06-01", data_publicacao="2020-06-02"
                        ),
                        "Art. 5º Proibição geral.\nParágrafo único. Pela infração ao art. 5º desta Lei, aplicável ao proprietário, multa de 10 a 20 UFM.\n",
                    ),
                    (
                        _make_meta(
                            951, "LC", "951", "2021-06-01", data_publicacao="2021-06-02"
                        ),
                        "Art. 1º Pela infração ao art. 5º da Lei Complementar nº 950/2020, aplicável ao proprietário, multa de 20 a 25 UFM.\n",
                    ),
                ]
            ],
            "expect": {
                "norma_origem": "LC 950/2020",
                "payload_subset": {"lo1": 1000, "hi1": 2000, "lo2": 3000, "hi2": 6000},
            },
        },
        {
            "name": "colisao_normativa_simultanea_mesma_data",
            "categoria": "colisao_normativa_simultanea",
            "lean_token": "BrLaw.Regras.colisaoMesmaData",
            "bad": [
                (lc_target, "Art. 10. Dispositivo original.\n"),
                (
                    _make_meta(
                        960, "LO", "5251", "2021-06-29", data_publicacao="2021-06-29"
                    ),
                    "Art. 1º Fica alterado o art. 10 da Lei Complementar nº 10/2010.\n"
                    "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n",
                ),
                (
                    _make_meta(
                        961, "LC", "129", "2021-06-29", data_publicacao="2021-06-29"
                    ),
                    "Art. 1º Fica alterado o art. 10 da Lei Complementar nº 10/2010.\n"
                    "Art. 2º Esta Lei Complementar entra em vigor na data de sua publicação.\n",
                ),
            ],
            "clean": [
                # Same effective date, different articles -> no collision
                [
                    (lc_target, "Art. 10. Original.\nArt. 11. Original.\n"),
                    (
                        _make_meta(
                            960, "LC", "128", "2021-06-29", data_publicacao="2021-06-29"
                        ),
                        "Art. 1º Fica alterado o art. 10 da Lei Complementar nº 10/2010.\n"
                        "Art. 2º Esta Lei Complementar entra em vigor na data de sua publicação.\n",
                    ),
                    (
                        _make_meta(
                            961, "LC", "129", "2021-06-29", data_publicacao="2021-06-29"
                        ),
                        "Art. 1º Fica alterado o art. 11 da Lei Complementar nº 10/2010.\n"
                        "Art. 2º Esta Lei Complementar entra em vigor na data de sua publicação.\n",
                    ),
                ],
                # Same sanction date, different publication/effective dates -> chronological succession (LINDB)
                [
                    (lc_target, "Art. 10. Original.\n"),
                    (
                        _make_meta(
                            960, "LC", "128", "2021-06-29", data_publicacao="2021-06-29"
                        ),
                        "Art. 1º Fica alterado o art. 10 da Lei Complementar nº 10/2010.\n"
                        "Art. 2º Esta Lei Complementar entra em vigor na data de sua publicação.\n",
                    ),
                    (
                        _make_meta(
                            961, "LC", "129", "2021-06-29", data_publicacao="2021-06-30"
                        ),
                        "Art. 1º Fica alterado o art. 10 da Lei Complementar nº 10/2010.\n"
                        "Art. 2º Esta Lei Complementar entra em vigor na data de sua publicação.\n",
                    ),
                ],
                # Same effective date, same article, but second norm expressly repeals the first
                [
                    (lc_target, "Art. 10. Original.\n"),
                    (
                        _make_meta(
                            960, "LC", "128", "2021-06-29", data_publicacao="2021-06-29"
                        ),
                        "Art. 1º Fica alterado o art. 10 da Lei Complementar nº 10/2010.\n"
                        "Art. 2º Esta Lei Complementar entra em vigor na data de sua publicação.\n",
                    ),
                    (
                        _make_meta(
                            961, "LC", "129", "2021-06-29", data_publicacao="2021-06-29"
                        ),
                        "Art. 1º Fica alterado o art. 10 da Lei Complementar nº 10/2010.\n"
                        "Art. 2º Fica revogada a Lei Complementar nº 128/2021.\n"
                        "Art. 3º Esta Lei Complementar entra em vigor na data de sua publicação.\n",
                    ),
                ],
                # Same effective date, disjoint plural alíneas under the same inciso -> no collision
                [
                    (lc_target, "Art. 10. Original.\n"),
                    (
                        _make_meta(
                            960, "LC", "128", "2021-06-29", data_publicacao="2021-06-29"
                        ),
                        "Art. 1º Ficam alteradas as alíneas a e b do inciso III do art. 10 da Lei Complementar nº 10/2010.\n"
                        "Art. 2º Esta Lei Complementar entra em vigor na data de sua publicação.\n",
                    ),
                    (
                        _make_meta(
                            961, "LC", "129", "2021-06-29", data_publicacao="2021-06-29"
                        ),
                        "Art. 1º Ficam alteradas as alíneas c e d do inciso III do art. 10 da Lei Complementar nº 10/2010.\n"
                        "Art. 2º Esta Lei Complementar entra em vigor na data de sua publicação.\n",
                    ),
                ],
            ],
            "expect": {
                "norma_origem": "LO 5251/2021",
                "norma_alvo": "LC 10/2010",
                "payload_subset": {"modo": "mesma_data"},
            },
        },
        {
            "name": "colisao_normativa_simultanea_mesmo_ato",
            "categoria": "colisao_normativa_simultanea",
            "lean_token": "BrLaw.Regras.autocontradicaoMesmoAto",
            "bad": [
                (lc_target, "Art. 10. Dispositivo original.\n"),
                (
                    _make_meta(
                        962, "LC", "130", "2021-07-01", data_publicacao="2021-07-02"
                    ),
                    "Art. 1º Fica alterado o art. 10 da Lei Complementar nº 10/2010.\n"
                    "Art. 2º Fica revogado o art. 10 da Lei Complementar nº 10/2010.\n",
                ),
            ],
            "clean": [
                # Alter caput of art. 10 and repeal inciso III of art. 10 -> distinct structural levels
                [
                    (lc_target, "Art. 10. Dispositivo original.\n"),
                    (
                        _make_meta(
                            962, "LC", "130", "2021-07-01", data_publicacao="2021-07-02"
                        ),
                        "Art. 1º Fica alterado o caput do art. 10 da Lei Complementar nº 10/2010.\n"
                        "Art. 2º Fica revogado o inciso III do art. 10 da Lei Complementar nº 10/2010.\n",
                    ),
                ]
            ],
            "expect": {
                "norma_origem": "LC 130/2021",
                "norma_alvo": "LC 10/2010",
                "payload_subset": {"modo": "mesmo_ato"},
            },
        },
        {
            "name": "quorum_insuficiente",
            "categoria": "quorum_insuficiente",
            "lean_token": "BrLaw.Quorum.QuorumInsuficienteConfere",
            "quorum_config": {
                "membros": 13,
                "regras_por_tipo": {"LC": "maioriaAbsoluta"},
            },
            "votacoes_bad": [
                {
                    "id": 8101,
                    "materia": 9801,
                    "numero_votos_sim": 6,
                    "numero_votos_nao": 5,
                    "numero_votos_abstencoes": 1,
                    "resultado_nome": "Aprovado",
                    "resultado_natureza": "A",
                }
            ],
            "votacoes_clean": [
                [
                    {
                        "id": 8102,
                        "materia": 9801,
                        "numero_votos_sim": 7,
                        "numero_votos_nao": 5,
                        "numero_votos_abstencoes": 1,
                        "resultado_nome": "Aprovado",
                        "resultado_natureza": "A",
                    }
                ]
            ],
            "bad": [
                (
                    _make_meta(
                        952,
                        "LC",
                        "952",
                        "2024-06-01",
                        data_publicacao="2024-06-02",
                        materia_id=9801,
                    ),
                    "Art. 1º Disposição válida.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(
                            952,
                            "LC",
                            "952",
                            "2024-06-01",
                            data_publicacao="2024-06-02",
                            materia_id=9801,
                        ),
                        "Art. 1º Disposição válida.\n",
                    )
                ]
            ],
            "expect": {
                "norma_origem": "LC 952/2024",
                "payload_subset": {
                    "regra": "maioriaAbsoluta",
                    "membros": 13,
                    "sim": 6,
                    "nao": 5,
                    "abstencoes": 1,
                },
            },
        },
        {
            "name": "despesa_pessoal_periodo_eleitoral_lrf",
            "categoria": "despesa_pessoal_periodo_eleitoral_lrf",
            "lean_token": "BrLaw.Evidencia.DespesaPessoalPeriodoEleitoralLrfConfere",
            "bad": [
                (
                    _make_meta(
                        953,
                        "LO",
                        "953",
                        "2016-07-15",
                        ementa="Fixa subsídios do Prefeito.",
                    ),
                    "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
                    "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 26.000,00.\n"
                    "Gabinete, em 15 de julho de 2016.\n",
                ),
                (
                    _make_meta(
                        954,
                        "LO",
                        "954",
                        "2020-10-08",
                        ementa="Define os subsídios do Prefeito.",
                    ),
                    "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
                    "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 26.535,60.\n"
                    "Art. 2º Esta Lei produz efeitos a partir de 1º de janeiro de 2021.\n"
                    "Gabinete, em 08 de outubro de 2020.\n",
                ),
            ],
            "clean": [
                [
                    (
                        _make_meta(
                            953,
                            "LO",
                            "953",
                            "2016-07-15",
                            ementa="Fixa subsídios do Prefeito.",
                        ),
                        "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
                        "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 26.000,00.\n"
                        "Gabinete, em 15 de julho de 2016.\n",
                    ),
                    (
                        _make_meta(
                            954,
                            "LO",
                            "954",
                            "2020-10-08",
                            ementa="Define os subsídios do Prefeito.",
                        ),
                        "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
                        "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 25.000,00.\n"
                        "Art. 2º Esta Lei produz efeitos a partir de 1º de janeiro de 2021.\n"
                        "Gabinete, em 08 de outubro de 2020.\n",
                    ),
                ],
                [
                    (
                        _make_meta(
                            953,
                            "LO",
                            "953",
                            "2016-07-15",
                            ementa="Fixa subsídios do Prefeito.",
                        ),
                        "A Câmara aprovou e eu, Prefeito, sanciono a seguinte LEI:\n"
                        "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 26.000,00.\n"
                        "Gabinete, em 15 de julho de 2016.\n",
                    ),
                    (
                        _make_meta(
                            954,
                            "LO",
                            "954",
                            "2020-10-08",
                            ementa="Define os subsídios do Prefeito.",
                        ),
                        "PROJETO DE LEI nº 101/2020.\n"
                        "Art. 1º O subsídio do Prefeito Municipal fica fixado em R$ 26.535,60.\n",
                    ),
                ],
            ],
            "expect": {
                "norma_origem": "LO 954/2020",
                "norma_alvo": "LO 953/2016",
                "payload_subset": {
                    "cargo": "prefeito",
                    "data_sancao": 20201008,
                    "data_eficacia": 20210101,
                    "valor_anterior": 2600000,
                    "valor_novo": 2653560,
                    "regime": "pos_lc173",
                },
            },
        },
        {
            "name": "vinculacao_salario_minimo",
            "categoria": "vinculacao_salario_minimo",
            "lean_token": "BrLaw.Evidencia.VinculacaoSalarioMinimoConfere",
            "bad": [
                (
                    _make_meta(
                        953, "LO", "953", "2023-03-16", data_publicacao="2023-03-17"
                    ),
                    "Art. 1º Fica instituída bolsa de estágio estipulada em valor equivalente a 85% (oitenta e cinco por cento) do salário mínimo nacional vigente.\n",
                )
            ],
            "clean": [
                # Pre-CF/88 law (1988-10-04) is excluded from post-CF/88 prohibition
                [
                    (
                        _make_meta(
                            953, "LO", "953", "1988-10-04", data_publicacao="1988-10-05"
                        ),
                        "Art. 1º Fica instituída bolsa de estágio no valor de 85% do salário mínimo vigente.\n",
                    )
                ],
                # Constitutional income / poverty eligibility criterion
                [
                    (
                        _make_meta(
                            953, "LO", "953", "2023-03-16", data_publicacao="2023-03-17"
                        ),
                        "Art. 1º Terão direito à isenção de taxa as famílias com renda familiar mensal de até 3 (três) salários mínimos.\n",
                    )
                ],
                # Constitutional minimum-wage salary floor guarantee
                [
                    (
                        _make_meta(
                            953, "LO", "953", "2023-03-16", data_publicacao="2023-03-17"
                        ),
                        "Art. 1º Nenhum servidor municipal perceberá vencimento inferior ao salário mínimo nacional.\n",
                    )
                ],
                # Constitutional RPV ceiling (ADCT art. 87)
                [
                    (
                        _make_meta(
                            953, "LO", "953", "2023-03-16", data_publicacao="2023-03-17"
                        ),
                        "Art. 1º Os débitos judiciais de até 10 (dez) salários mínimos serão pagos mediante Requisição de Pequeno Valor (RPV).\n",
                    )
                ],
                # Administrative fine in multiples of the minimum wage (permitted by STF Tema 1.244)
                [
                    (
                        _make_meta(
                            953, "LO", "953", "2023-03-16", data_publicacao="2023-03-17"
                        ),
                        "Art. 1º A infração sujeita o infrator a multa de 5 (cinco) salários mínimos vigentes.\n",
                    )
                ],
                # Expressly negated minimum-wage indexation (including 'não tem como base de cálculo')
                [
                    (
                        _make_meta(
                            953, "LO", "953", "2023-03-16", data_publicacao="2023-03-17"
                        ),
                        "Art. 1º O adicional de insalubridade não será calculado com base no salário mínimo.\n",
                    )
                ],
                [
                    (
                        _make_meta(
                            953, "LO", "953", "2023-03-16", data_publicacao="2023-03-17"
                        ),
                        "Art. 1º O adicional de insalubridade não tem como base de cálculo o salário mínimo.\n",
                    )
                ],
                [
                    (
                        _make_meta(
                            953, "LO", "953", "2023-03-16", data_publicacao="2023-03-17"
                        ),
                        "Art. 1º O auxílio será pago em valor fixo, sem qualquer vinculação ao salário mínimo.\n",
                    )
                ],
                # Valid non-SM municipal index (UFM)
                [
                    (
                        _make_meta(
                            953, "LO", "953", "2023-03-16", data_publicacao="2023-03-17"
                        ),
                        "Art. 1º A infração sujeita o infrator a multa de 10 (dez) UFM.\n",
                    )
                ],
            ],
            "expect": {
                "norma_origem": "LO 953/2023",
                "artigo": 100,
                "payload": {
                    "data_norma": 20230316,
                    "uso": "indexadorAuxilioBolsaTaxa",
                    "multiplicador_bps": 8500,
                },
            },
        },
        {
            "name": "anexo_normativo_ausente",
            "categoria": "anexo_normativo_ausente",
            "lean_token": "AnexoNormativoAusenteConfere",
            "bad": [
                (
                    _make_meta(
                        953, "LO", "953", "2024-06-10", data_publicacao="2024-06-11"
                    ),
                    "Art. 1º Os valores de diárias constam no Anexo I da presente Lei.\n"
                    "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
                    "Gabinete do Prefeito do Município de Marechal Cândido Rondon, em 10 de junho de 2024.\n"
                    "FULANO DE TAL\nPrefeito\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(
                            953, "LO", "953", "2024-06-10", data_publicacao="2024-06-11"
                        ),
                        "Art. 1º Os valores de diárias constam no Anexo I da presente Lei.\n"
                        "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
                        "Gabinete do Prefeito do Município de Marechal Cândido Rondon, em 10 de junho de 2024.\n"
                        "FULANO DE TAL\nPrefeito\n\nANEXO I\nTABELA DE DIÁRIAS\n",
                    )
                ],
                [
                    (
                        _make_meta(
                            953, "LO", "953", "2024-06-10", data_publicacao="2024-06-11"
                        ),
                        "Art. 1º Os valores de diárias constam no Anexo I da presente Lei.\n"
                        "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
                        "Gabinete do Prefeito do Município de Marechal Cândido Rondon, em 10 de junho de 2024.\n"
                        "FULANO DE TAL\nPrefeito\n(Segue / Fls. 03)\n",
                    )
                ],
                [
                    (
                        _make_meta(
                            953, "LO", "953", "2024-06-10", data_publicacao="2024-06-11"
                        ),
                        "Art. 1º Os valores seguem o Anexo I da Lei nº 4.320/1964.\n"
                        "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n"
                        "Gabinete do Prefeito do Município de Marechal Cândido Rondon, em 10 de junho de 2024.\n"
                        "FULANO DE TAL\nPrefeito\n",
                    )
                ],
            ],
            "expect": {
                "norma_origem": "LO 953/2024",
                "artigo": 1,
                "detalhe_contains": "ANEXO I",
                "payload_subset": {"anexo": "ANEXO I"},
            },
        },
        {
            "name": "delegacao_decreto_reserva_legal",
            "categoria": "delegacao_decreto_reserva_legal",
            "lean_token": "DelegacaoDecretoReservaLegalConfere",
            "bad": [
                (
                    _make_meta(
                        953, "LO", "953", "2023-10-05", data_publicacao="2023-10-10"
                    ),
                    "Art. 1º Disposição válida.\n"
                    "Art. 2º A fixação do valor da multa será definida pelo Poder Executivo através de Decreto.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(
                            953, "LO", "953", "2023-10-05", data_publicacao="2023-10-10"
                        ),
                        "Art. 1º A infração sujeita o infrator à multa de 10 a 100 UFM.\n"
                        "Art. 2º O Poder Executivo regulamentará esta Lei por Decreto no prazo de 90 dias.\n",
                    )
                ],
                [
                    (
                        _make_meta(
                            954, "LO", "954", "2023-10-05", data_publicacao="2023-10-10"
                        ),
                        "Art. 1º A atualização monetária da Tabela de Valores por m² do IPTU será feita por Decreto, limitada à variação do INPC.\n",
                    )
                ],
            ],
            "expect": {
                "norma_origem": "LO 953/2023",
                "payload": {
                    "materia": "fixacaoMultaSemFaixa",
                    "instrumento": "decreto",
                    "possui_limite_inflacao_ou_faixa_legal": False,
                },
            },
        },
        {
            "name": "comando_alterador_divergente",
            "categoria": "comando_alterador_divergente",
            "lean_token": "ComandoAlteradorDivergenteConfere",
            "bad": [
                (
                    _make_meta(
                        953, "LC", "953", "2025-05-01", data_publicacao="2025-05-02"
                    ),
                    "Art. 1º O Art. 122 da Lei Complementar nº 154/2024 passa a vigorar com a seguinte redação:\n"
                    "“Art. 88. Ao ocupante do cargo de Diretor fica assegurada gratificação.”\n"
                    "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n",
                )
            ],
            "clean": [
                [
                    (
                        _make_meta(
                            953, "LC", "953", "2025-05-01", data_publicacao="2025-05-02"
                        ),
                        "Art. 1º O Art. 122 da Lei Complementar nº 154/2024 passa a vigorar com a seguinte redação:\n"
                        "“Art. 122. Ao ocupante do cargo de Diretor fica assegurada gratificação.”\n"
                        "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n",
                    )
                ],
                [
                    (
                        _make_meta(
                            953, "LC", "953", "2025-05-01", data_publicacao="2025-05-02"
                        ),
                        "Art. 1º Os arts. 122 e 123 da Lei Complementar nº 154/2024 passam a vigorar com a seguinte redação:\n"
                        "“Art. 88. Ao ocupante do cargo de Diretor fica assegurada gratificação.”\n"
                        "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n",
                    )
                ],
                [
                    (
                        _make_meta(
                            953, "LC", "953", "2025-05-01", data_publicacao="2025-05-02"
                        ),
                        "Art. 1º O Art. 122 da Lei Complementar nº 154/2024 passa a vigorar com a seguinte redação:\n"
                        "Texto sem cabeçalho de artigo transcrito.\n"
                        "Art. 2º Esta Lei entra em vigor na data de sua publicação.\n",
                    )
                ],
            ],
            "expect": {
                "norma_origem": "LC 953/2025",
                "artigo": 12200,
                "payload_subset": {"art_comando": 12200, "art_transcrito": 8800},
            },
        },
    ]


class _HeadParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.html_lang: str | None = None
        self.in_head = False
        self.in_title = False
        self.titles: list[str] = []
        self._title_chunks: list[str] = []
        self.metas: list[dict[str, str | None]] = []
        self.links: list[dict[str, str | None]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        if tag == "html":
            self.html_lang = attr_map.get("lang")
        elif tag == "head":
            self.in_head = True
        elif self.in_head:
            if tag == "title":
                self.in_title = True
                self._title_chunks = []
            elif tag == "meta":
                self.metas.append(attr_map)
            elif tag == "link":
                self.links.append(attr_map)

    def handle_endtag(self, tag: str) -> None:
        if tag == "head":
            self.in_head = False
        elif tag == "title" and self.in_title:
            self.in_title = False
            self.titles.append("".join(self._title_chunks))

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self._title_chunks.append(data)
