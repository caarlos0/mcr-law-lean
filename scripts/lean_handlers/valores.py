"""Lean category handlers for the Valores family (BrLaw.Evidencia.Valores / BrLaw.Regras.Valores)."""

from __future__ import annotations

from scripts.analyze import (
    decode_catalog_date_field_strict,
    decode_deadline_strict,
    decode_fixed_vigencia_clause_strict,
    decode_repeated_word_pair_strict,
    decode_signature_date_strict,
    decode_written_date_strict,
    is_supported_credit_block_strict,
    is_supported_fine_range_strict,
    is_supported_numeral_quote_strict,
)
from scripts.lean_handlers.common import (
    _MOEDA_LEAN,
    _UNIDADE_MULTA_LEAN,
    _VALID_UNIDADES_NUMERAL,
    CategoryHandler,
    _check_ev_kind,
    _check_same_source,
    _escape_lean_str,
    _find_unique_ev,
    _fonte_trecho_lit,
    _validate_text_source_locator,
)


def _validate_data_impossivel(
    item: dict, payload: dict, evidencias: list[dict], item_id: str
) -> None:
    if len(evidencias) != 1:
        raise ValueError(
            f"Verified claim {item_id} expected 1 evidence, got {len(evidencias)}"
        )
    ev0 = _find_unique_ev(evidencias, "data_citada", item_id)
    _check_ev_kind(ev0, "texto_extraido", "", item_id)
    quote = str(ev0.get("trecho_exato") or "")
    expected = (int(payload["dia"]), int(payload["mes"]), int(payload["ano"]))
    decoded = decode_written_date_strict(quote)
    if decoded != expected:
        raise ValueError(
            f"Verified claim {item_id} source quote {quote!r} decodes to {decoded}, expected {expected}"
        )


def _render_verified_data_impossivel(
    lines: list[str],
    item: dict,
    thm: str,
    payload: dict,
    evidencias: list[dict],
    by_papel: dict[str, dict],
) -> None:
    ev_lit = _fonte_trecho_lit(evidencias[0])
    lines.append(f"def {thm}_evidencia : BrLaw.Evidencia.FonteTrecho := {ev_lit}")
    lines.append(
        f"theorem {thm} : BrLaw.Evidencia.DataExtraidaConfere {thm}_evidencia "
        f"{payload['dia']} {payload['mes']} {payload['ano']} := by decide +kernel"
    )


def _render_unverified_data_impossivel(
    lines: list[str], item: dict, thm: str, payload: dict
) -> str:
    return f"BrLaw.Texto.dataValida {payload['dia']} {payload['mes']} {payload['ano']} = false"


def _validate_publicacao_anterior_sancao(
    item: dict, payload: dict, evidencias: list[dict], item_id: str
) -> None:
    if len(evidencias) != 2:
        raise ValueError(
            f"Verified claim {item_id} expected 2 evidences, got {len(evidencias)}"
        )
    ev_sancao = _find_unique_ev(evidencias, "metadado_sancao", item_id)
    ev_pub = _find_unique_ev(evidencias, "metadado_publicacao", item_id)
    _check_ev_kind(ev_sancao, "catalogo_sapl", "/data", item_id)
    _check_ev_kind(ev_pub, "catalogo_sapl", "/data_publicacao", item_id)
    _check_same_source(ev_sancao, ev_pub, True, item_id)
    d_sancao = decode_catalog_date_field_strict("data", str(ev_sancao["trecho_exato"]))
    d_pub = decode_catalog_date_field_strict(
        "data_publicacao", str(ev_pub["trecho_exato"])
    )
    if d_sancao != int(payload["data_sancao"]) or d_pub != int(
        payload["data_publicacao"]
    ):
        raise ValueError(
            f"Verified claim {item_id} catalog dates ({d_sancao}, {d_pub}) do not match payload"
        )


def _render_verified_publicacao_anterior_sancao(
    lines: list[str],
    item: dict,
    thm: str,
    payload: dict,
    evidencias: list[dict],
    by_papel: dict[str, dict],
) -> None:
    ev_sancao = _find_unique_ev(evidencias, "metadado_sancao", item["id"])
    ev_pub = _find_unique_ev(evidencias, "metadado_publicacao", item["id"])
    lines.append(
        f"def {thm}_evidencia_sancao : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_sancao)}"
    )
    lines.append(
        f"def {thm}_evidencia_publicacao : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_pub)}"
    )
    lines.append(
        f"theorem {thm} : BrLaw.Evidencia.PublicacaoAnteriorSancaoExtraidaConfere "
        f"{thm}_evidencia_sancao {thm}_evidencia_publicacao "
        f"{payload['data_sancao']} {payload['data_publicacao']} := by decide +kernel"
    )


def _render_unverified_publicacao_anterior_sancao(
    lines: list[str], item: dict, thm: str, payload: dict
) -> str:
    return (
        f"BrLaw.Regras.publicacaoAnteriorSancao "
        f"{payload['data_sancao']} {payload['data_publicacao']} = true"
    )


def _validate_vigencia_anterior_sancao(
    item: dict, payload: dict, evidencias: list[dict], item_id: str
) -> None:
    if len(evidencias) != 3:
        raise ValueError(
            f"Verified claim {item_id} expected 3 evidences, got {len(evidencias)}"
        )
    ev_vig = _find_unique_ev(evidencias, "clausula_vigencia", item_id)
    ev_ass = _find_unique_ev(evidencias, "data_assinatura_texto", item_id)
    ev_san = _find_unique_ev(evidencias, "data_sancao_catalogo", item_id)
    _check_ev_kind(ev_vig, "texto_extraido", "", item_id)
    _check_ev_kind(ev_ass, "texto_extraido", "", item_id)
    _check_ev_kind(ev_san, "catalogo_sapl", "/data", item_id)
    _check_same_source(ev_vig, ev_ass, True, item_id)
    _check_same_source(ev_vig, ev_san, False, item_id)
    decoded_vig = decode_fixed_vigencia_clause_strict(str(ev_vig["trecho_exato"]))
    d_ass = decode_signature_date_strict(str(ev_ass["trecho_exato"]))
    d_san = decode_catalog_date_field_strict("data", str(ev_san["trecho_exato"]))
    expected_vig = payload.get("data_vigencia")
    expected_san = payload.get("data_sancao_catalogo")
    expected_ass = payload.get("data_assinatura_texto")
    expected_retro = payload.get("declara_retroatividade")
    if (
        type(expected_vig) is not int
        or type(expected_san) is not int
        or type(expected_ass) is not int
        or type(expected_retro) is not bool
        or decoded_vig != (expected_vig, expected_retro)
        or d_ass != expected_ass
        or d_san != expected_san
    ):
        raise ValueError(
            f"Verified claim {item_id} vigência/assinatura/sanção ({decoded_vig}, {d_ass}, {d_san}) do not match payload"
        )
    if expected_retro or not (
        expected_vig < expected_san and expected_vig < expected_ass
    ):
        raise ValueError(
            f"Verified claim {item_id} does not satisfy vigenciaAnteriorSancao"
        )


def _render_verified_vigencia_anterior_sancao(
    lines: list[str],
    item: dict,
    thm: str,
    payload: dict,
    evidencias: list[dict],
    by_papel: dict[str, dict],
) -> None:
    ev_vig = _find_unique_ev(evidencias, "clausula_vigencia", item["id"])
    ev_ass = _find_unique_ev(evidencias, "data_assinatura_texto", item["id"])
    ev_san = _find_unique_ev(evidencias, "data_sancao_catalogo", item["id"])
    retro = "true" if payload["declara_retroatividade"] else "false"
    lines.append(
        f"def {thm}_evidencia_vigencia : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_vig)}"
    )
    lines.append(
        f"def {thm}_evidencia_assinatura : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_ass)}"
    )
    lines.append(
        f"def {thm}_evidencia_sancao : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_san)}"
    )
    lines.append(
        f"theorem {thm} : BrLaw.Evidencia.VigenciaAnteriorSancaoExtraidaConfere "
        f"{thm}_evidencia_vigencia {thm}_evidencia_assinatura {thm}_evidencia_sancao "
        f"⟨{payload['data_vigencia']}, {payload['data_sancao_catalogo']}, "
        f"{payload['data_assinatura_texto']}, {retro}⟩ := by decide +kernel"
    )


def _render_unverified_vigencia_anterior_sancao(
    lines: list[str], item: dict, thm: str, payload: dict
) -> str:
    retro = "true" if payload["declara_retroatividade"] else "false"
    return (
        f"BrLaw.Regras.vigenciaAnteriorSancao "
        f"⟨{payload['data_vigencia']}, {payload['data_sancao_catalogo']}, "
        f"{payload['data_assinatura_texto']}, {retro}⟩ = true"
    )


def _validate_prazo_vencido_na_publicacao(
    item: dict, payload: dict, evidencias: list[dict], item_id: str
) -> None:
    if len(evidencias) != 2:
        raise ValueError(
            f"Verified claim {item_id} expected 2 evidences, got {len(evidencias)}"
        )
    ev_prazo = _find_unique_ev(evidencias, "prazo_citado", item_id)
    ev_pub = _find_unique_ev(evidencias, "data_publicacao", item_id)
    _check_ev_kind(ev_prazo, "texto_extraido", "", item_id)
    _check_ev_kind(ev_pub, "catalogo_sapl", "/data_publicacao", item_id)
    _check_same_source(ev_prazo, ev_pub, False, item_id)
    d_prazo = decode_deadline_strict(str(ev_prazo["trecho_exato"]))
    d_pub = decode_catalog_date_field_strict(
        "data_publicacao", str(ev_pub["trecho_exato"])
    )
    if d_prazo != int(payload["prazo"]) or d_pub != int(payload["publicacao"]):
        raise ValueError(
            f"Verified claim {item_id} deadline/pub ({d_prazo}, {d_pub}) do not match payload"
        )


def _render_verified_prazo_vencido_na_publicacao(
    lines: list[str],
    item: dict,
    thm: str,
    payload: dict,
    evidencias: list[dict],
    by_papel: dict[str, dict],
) -> None:
    ev_prazo = _find_unique_ev(evidencias, "prazo_citado", item["id"])
    ev_pub = _find_unique_ev(evidencias, "data_publicacao", item["id"])
    lines.append(
        f"def {thm}_evidencia_prazo : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_prazo)}"
    )
    lines.append(
        f"def {thm}_evidencia_publicacao : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_pub)}"
    )
    lines.append(
        f"theorem {thm} : BrLaw.Evidencia.PrazoVencidoExtraidoConfere "
        f"{thm}_evidencia_prazo {thm}_evidencia_publicacao "
        f"{payload['prazo']} {payload['publicacao']} := by decide +kernel"
    )


def _render_unverified_prazo_vencido_na_publicacao(
    lines: list[str], item: dict, thm: str, payload: dict
) -> str:
    return f"BrLaw.Texto.prazoVencidoNaPublicacao {payload['prazo']} {payload['publicacao']} = true"


def _validate_numeral_extenso_divergente(
    item: dict, payload: dict, evidencias: list[dict], item_id: str
) -> None:
    ev_num = _find_unique_ev(evidencias, "numeral_extenso", item_id)
    _check_ev_kind(ev_num, "texto_extraido", "", item_id)
    data_evs = [ev for ev in evidencias if ev.get("papel") == "data_norma"]
    if len(data_evs) > 1 or len(evidencias) != 1 + len(data_evs):
        raise ValueError(f"Verified claim {item_id} has unexpected evidence roles")
    ev_data = data_evs[0] if data_evs else None
    if ev_data is not None:
        _check_ev_kind(ev_data, "catalogo_sapl", "/data", item_id)
        _check_same_source(ev_num, ev_data, False, item_id)
        if (
            decode_catalog_date_field_strict("data", str(ev_data["trecho_exato"]))
            is None
        ):
            raise ValueError(
                f"Verified claim {item_id} has invalid data_norma catalog date"
            )
    unidade = payload.get("unidade")
    if unidade not in _VALID_UNIDADES_NUMERAL:
        raise ValueError(
            f"Verified claim {item_id} has unsupported unidade {unidade!r}"
        )
    quote = str(ev_num["trecho_exato"])
    if not is_supported_numeral_quote_strict(quote):
        raise ValueError(
            f"Verified claim {item_id} quote is not kernel-decodable: {quote!r}"
        )
    if unidade == "centavos":
        if payload.get("moeda") not in _MOEDA_LEAN:
            raise ValueError(
                f"Verified claim {item_id} has unsupported moeda {payload.get('moeda')!r}"
            )
        if quote.startswith(("Cr$", "CR$")) and ev_data is None:
            raise ValueError(
                f"Verified claim {item_id} contextual currency requires data_norma evidence"
            )
    else:
        if payload.get("moeda") is not None or ev_data is not None:
            raise ValueError(
                f"Verified claim {item_id} percent claim cannot carry moeda/data_norma"
            )


def _render_verified_numeral_extenso_divergente(
    lines: list[str],
    item: dict,
    thm: str,
    payload: dict,
    evidencias: list[dict],
    by_papel: dict[str, dict],
) -> None:
    ev_num = _find_unique_ev(evidencias, "numeral_extenso", item["id"])
    data_evs = [ev for ev in evidencias if ev.get("papel") == "data_norma"]
    lines.append(
        f"def {thm}_evidencia : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_num)}"
    )
    if data_evs:
        lines.append(
            f"def {thm}_evidencia_data : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(data_evs[0])}"
        )
        ev_data_arg = f"(some {thm}_evidencia_data)"
    else:
        ev_data_arg = "none"
    if payload["unidade"] == "centavos":
        unidade_arg = f"(.centavos {_MOEDA_LEAN[payload.get('moeda')]})"
    else:
        unidade_arg = ".centesimosPercentuais"
    lines.append(
        f"theorem {thm} : BrLaw.Evidencia.NumeralExtensoDivergenteExtraidoConfere "
        f"{thm}_evidencia {ev_data_arg} {unidade_arg} "
        f"{payload['numerico']} {payload['por_extenso']} := by decide +kernel"
    )


def _render_unverified_numeral_extenso_divergente(
    lines: list[str], item: dict, thm: str, payload: dict
) -> str:
    return f"({payload['numerico']} : Nat) ≠ {payload['por_extenso']}"


def _validate_credito_adicional_soma_incorreta(
    item: dict, payload: dict, evidencias: list[dict], item_id: str
) -> None:
    ev_bloco = _find_unique_ev(evidencias, "bloco_credito", item_id)
    _check_ev_kind(ev_bloco, "texto_extraido", "", item_id)
    declarado = int(payload["declarado"])
    parcelas = [int(x) for x in payload["parcelas"]]
    if not is_supported_credit_block_strict(
        str(ev_bloco["trecho_exato"]), declarado, parcelas
    ):
        raise ValueError(
            f"Verified claim {item_id} bloco_credito does not match declared/parcelas"
        )


def _render_verified_credito_adicional_soma_incorreta(
    lines: list[str],
    item: dict,
    thm: str,
    payload: dict,
    evidencias: list[dict],
    by_papel: dict[str, dict],
) -> None:
    ev_bloco = _find_unique_ev(evidencias, "bloco_credito", item["id"])
    ps = ", ".join(str(x) for x in payload["parcelas"])
    lines.append(
        f"def {thm}_evidencia : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_bloco)}"
    )
    lines.append(
        f"theorem {thm} : BrLaw.Evidencia.CreditoAdicionalSomaIncorretaExtraidaConfere "
        f"{thm}_evidencia {payload['declarado']} [{ps}] := by decide +kernel"
    )


def _render_unverified_credito_adicional_soma_incorreta(
    lines: list[str], item: dict, thm: str, payload: dict
) -> str:
    ps = ", ".join(str(x) for x in payload["parcelas"])
    return f"BrLaw.Regras.somaConfere {payload['declarado']} [{ps}] = false"


def _render_unverified_credito_adicional_sem_fonte_ou_ilimitado(
    lines: list[str], item: dict, thm: str, payload: dict
) -> str:
    eh_loa = "true" if payload.get("eh_loa") else "false"
    eh_ext = "true" if payload.get("eh_extraordinario") else "false"
    teto = payload.get("teto_centavos")
    teto_lean = "none" if teto is None else f"(some {int(teto)})"
    fonte = payload.get("fonte")
    if fonte == "ausente":
        fonte_lean = ".ausente"
    elif fonte == "delegadaDecreto":
        fonte_lean = ".delegadaDecreto"
    elif fonte == "dotacaoGenerica":
        fonte_lean = ".dotacaoGenerica"
    elif fonte == "art43Especificada":
        cob_raw = payload.get("cobertura_centavos")
        cob = 0 if cob_raw is None else int(cob_raw)
        fonte_lean = f"(.art43Especificada {cob})"
    else:
        raise ValueError(
            f"FonteCredito desconhecida: {fonte!r} (achado {item.get('id', '?')})"
        )
    return (
        f"BrLaw.Regras.creditoIlegal "
        f"{{ ehLoa := {eh_loa}, ehExtraordinario := {eh_ext}, "
        f"tetoCentavos := {teto_lean}, fonte := {fonte_lean} }}"
    )


def _validate_multa_faixa_invertida(
    item: dict, payload: dict, evidencias: list[dict], item_id: str
) -> None:
    if len(evidencias) != 1:
        raise ValueError(
            f"Verified claim {item_id} expected 1 evidence, got {len(evidencias)}"
        )
    ev_faixa = _find_unique_ev(evidencias, "faixa_multa", item_id)
    _check_ev_kind(ev_faixa, "texto_extraido", "", item_id)
    if payload.get("unit") not in _UNIDADE_MULTA_LEAN:
        raise ValueError(
            f"Verified claim {item_id} has unsupported fine unit {payload.get('unit')!r}"
        )
    if not is_supported_fine_range_strict(str(ev_faixa["trecho_exato"])):
        raise ValueError(
            f"Verified claim {item_id} faixa_multa is not kernel-decodable"
        )


def _render_verified_multa_faixa_invertida(
    lines: list[str],
    item: dict,
    thm: str,
    payload: dict,
    evidencias: list[dict],
    by_papel: dict[str, dict],
) -> None:
    ev_faixa = _find_unique_ev(evidencias, "faixa_multa", item["id"])
    unit_lean = _UNIDADE_MULTA_LEAN[payload["unit"]]
    lines.append(
        f"def {thm}_evidencia : BrLaw.Evidencia.FonteTrecho := {_fonte_trecho_lit(ev_faixa)}"
    )
    lines.append(
        f"theorem {thm} : BrLaw.Evidencia.FaixaMultaInvertidaExtraidaConfere "
        f"{thm}_evidencia {payload['min_value']} {payload['max_value']} {unit_lean} "
        f":= by decide +kernel"
    )


def _render_unverified_multa_faixa_invertida(
    lines: list[str], item: dict, thm: str, payload: dict
) -> str:
    return f"BrLaw.Regras.faixaOrdenada {payload['min_value']} {payload['max_value']} = false"


def _render_unverified_multa_faixas_incompativeis(
    lines: list[str], item: dict, thm: str, payload: dict
) -> str:
    return (
        f"BrLaw.Regras.faixasCompativeis "
        f"{payload['lo1']} {payload['hi1']} {payload['lo2']} {payload['hi2']} = false"
    )


def _validate_palavra_repetida(
    item: dict, payload: dict, evidencias: list[dict], item_id: str
) -> None:
    ev0 = evidencias[0]
    if (
        ev0.get("tipo_fonte") != "texto_extraido"
        or ev0.get("papel") != "palavra_repetida"
    ):
        raise ValueError(
            f"Verified claim {item_id} has invalid palavra_repetida evidence"
        )
    _validate_text_source_locator(ev0, item, item_id, "palavra_repetida")
    quote = str(ev0.get("trecho_exato") or "")
    palavras = payload.get("palavras") or []
    if len(palavras) != 2 or not palavras[0] or palavras[0] != palavras[1]:
        raise ValueError(
            f"Verified claim {item_id} has invalid palavras payload: {palavras!r}"
        )
    decoded_pair = decode_repeated_word_pair_strict(quote)
    if decoded_pair != (str(palavras[0]), str(palavras[1])):
        raise ValueError(
            f"Verified claim {item_id} quote {quote!r} decodes to {decoded_pair}, expected {(palavras[0], palavras[1])}"
        )


def _render_verified_palavra_repetida(
    lines: list[str],
    item: dict,
    thm: str,
    payload: dict,
    evidencias: list[dict],
    by_papel: dict[str, dict],
) -> None:
    ev_lit = _fonte_trecho_lit(evidencias[0])
    p1 = _escape_lean_str(str(payload["palavras"][0]))
    p2 = _escape_lean_str(str(payload["palavras"][1]))
    lines.append(f"def {thm}_evidencia : BrLaw.Evidencia.FonteTrecho := {ev_lit}")
    lines.append(
        f"theorem {thm} : BrLaw.Evidencia.PalavraRepetidaExtraidaConfere {thm}_evidencia "
        f'"{p1}" "{p2}" := by decide +kernel'
    )


def _render_unverified_palavra_repetida(
    lines: list[str], item: dict, thm: str, payload: dict
) -> str:
    ws = ", ".join(f'"{_escape_lean_str(w)}"' for w in payload["palavras"])
    return f"BrLaw.Texto.palavrasRepetidas [{ws}] = [0]"


HANDLERS: dict[str, CategoryHandler] = {
    "data_impossivel": CategoryHandler(
        validate_verified=_validate_data_impossivel,
        render_verified=_render_verified_data_impossivel,
        render_unverified=_render_unverified_data_impossivel,
    ),
    "publicacao_anterior_sancao": CategoryHandler(
        validate_verified=_validate_publicacao_anterior_sancao,
        render_verified=_render_verified_publicacao_anterior_sancao,
        render_unverified=_render_unverified_publicacao_anterior_sancao,
    ),
    "vigencia_anterior_sancao": CategoryHandler(
        validate_verified=_validate_vigencia_anterior_sancao,
        render_verified=_render_verified_vigencia_anterior_sancao,
        render_unverified=_render_unverified_vigencia_anterior_sancao,
    ),
    "prazo_vencido_na_publicacao": CategoryHandler(
        validate_verified=_validate_prazo_vencido_na_publicacao,
        render_verified=_render_verified_prazo_vencido_na_publicacao,
        render_unverified=_render_unverified_prazo_vencido_na_publicacao,
    ),
    "numeral_extenso_divergente": CategoryHandler(
        validate_verified=_validate_numeral_extenso_divergente,
        render_verified=_render_verified_numeral_extenso_divergente,
        render_unverified=_render_unverified_numeral_extenso_divergente,
    ),
    "credito_adicional_soma_incorreta": CategoryHandler(
        validate_verified=_validate_credito_adicional_soma_incorreta,
        render_verified=_render_verified_credito_adicional_soma_incorreta,
        render_unverified=_render_unverified_credito_adicional_soma_incorreta,
    ),
    "credito_adicional_sem_fonte_ou_ilimitado": CategoryHandler(
        render_unverified=_render_unverified_credito_adicional_sem_fonte_ou_ilimitado,
    ),
    "multa_faixa_invertida": CategoryHandler(
        validate_verified=_validate_multa_faixa_invertida,
        render_verified=_render_verified_multa_faixa_invertida,
        render_unverified=_render_unverified_multa_faixa_invertida,
    ),
    "multa_faixas_incompativeis": CategoryHandler(
        render_unverified=_render_unverified_multa_faixas_incompativeis,
    ),
    "palavra_repetida": CategoryHandler(
        validate_verified=_validate_palavra_repetida,
        render_verified=_render_verified_palavra_repetida,
        render_unverified=_render_unverified_palavra_repetida,
    ),
}
