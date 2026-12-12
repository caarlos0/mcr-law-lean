"""Cross-norm double-repeal and simultaneous normative collision detectors."""

from __future__ import annotations

from datetime import date, timedelta

from scripts.analyze import (
    Achado,
    _catalog_meta_verifiable,
    _decoded_key_matches_meta,
    _iso_to_int,
    _norm_key,
    catalog_field_evidence,
    catalog_record_evidence,
    decode_repeal_clause_strict,
    text_span_evidence,
)
from scripts.analyzers.context import CorpusContext
from scripts.parse_norma import ParsedNorma, TextSpan
from scripts.sources.sapl import NormaMeta
from scripts.text_utils import valid_iso_date_int as _valid_iso_date_int

_TARGET_TIPO_CODE = {"LO": 1, "LC": 2, "LOM": 3, "ELO": 4, "DL": 5}


def _dispositivo_scope_rank(disp: str) -> tuple[int, str]:
    if not disp.startswith("art."):
        return (0, disp)
    return (1 + disp.count(":"), disp)


def _resolve_target_ref(
    by_key: dict[tuple[str, str, int], NormaMeta],
    target_tipo: str,
    target_numero: str,
    target_ano: int,
) -> tuple[str, int, str, str, str]:
    t_key = _norm_key(target_tipo, target_numero, target_ano)
    t_meta = by_key.get(t_key)
    if t_meta is not None and t_meta.source_id > 0:
        return (
            t_meta.urn,
            t_meta.source_id,
            t_meta.urn,
            f"{t_meta.tipo_sigla} {t_meta.numero}/{t_meta.ano}",
            t_meta.url_norma,
        )
    num_digits = int("".join(ch for ch in target_numero if ch.isdigit()) or "0")
    tipo_code = _TARGET_TIPO_CODE.get(target_tipo, 9)
    synth_id = target_ano * 1_000_000 + num_digits * 10 + tipo_code
    canon_key = f"{target_tipo}:{target_numero}/{target_ano}"
    return (
        canon_key,
        synth_id,
        "",
        f"{target_tipo} {target_numero}/{target_ano}",
        "",
    )


def _resolve_effective_date(
    meta_eff: NormaMeta, parsed_eff: ParsedNorma
) -> tuple[int, str, str] | None:
    """Resolve operative commencement date as (YYYYMMDD, iso, source_kind) or None."""
    modo = parsed_eff.vigencia_modo
    if modo == "data_explicita" and parsed_eff.vigencia_data:
        d_int = _valid_iso_date_int(parsed_eff.vigencia_data)
        if d_int > 0:
            return d_int, parsed_eff.vigencia_data, "texto"
        return None
    if modo == "na_publicacao" and meta_eff.data_publicacao:
        d_int = _valid_iso_date_int(meta_eff.data_publicacao)
        if d_int > 0:
            return d_int, meta_eff.data_publicacao, "data_publicacao"
        return None
    if (
        modo == "dias_pos_publicacao"
        and parsed_eff.vigencia_dias is not None
        and meta_eff.data_publicacao
    ):
        pub_int = _valid_iso_date_int(meta_eff.data_publicacao)
        if pub_int > 0:
            try:
                eff_dt = date.fromisoformat(meta_eff.data_publicacao[:10]) + timedelta(
                    days=parsed_eff.vigencia_dias
                )
                eff_iso = eff_dt.isoformat()
                return _valid_iso_date_int(eff_iso), eff_iso, "data_publicacao"
            except ValueError:
                return None
    return None


def analyze_repeals_and_collisions(ctx: CorpusContext, achados: list[Achado]) -> None:
    """Detect double whole-norm repeals and simultaneous normative collisions."""
    catalog = ctx.catalog
    parsed_by_urn = ctx.parsed_by_urn
    by_key = ctx.by_key

    # 1b. Double repeals: a norm repealed in whole by two laws on strictly different dates
    for target_urn, events in ctx.revogada_norma_eventos.items():
        by_repealer: dict[str, tuple[int, NormaMeta, str, TextSpan | None, bool]] = {}
        for ev_date, ev_meta, ev_snip, ev_span, ev_proven in events:
            if ev_date > 0 and ev_meta.urn not in by_repealer:
                by_repealer[ev_meta.urn] = (
                    ev_date,
                    ev_meta,
                    ev_snip,
                    ev_span,
                    ev_proven,
                )
        ordered = sorted(by_repealer.values(), key=lambda x: (x[0], x[1].urn))
        if len(ordered) >= 2:
            first_date, first_meta, _, first_span, first_proven = ordered[0]
            target_meta = next((m for m in catalog if m.urn == target_urn), None)
            if target_meta is None:
                continue
            label_alvo = (
                f"{target_meta.tipo_sigla} {target_meta.numero}/{target_meta.ano}"
            )
            label_first = (
                f"{first_meta.tipo_sigla} {first_meta.numero}/{first_meta.ano}"
            )
            for sec_date, sec_meta, sec_snip, sec_span, sec_proven in ordered[1:]:
                if first_date < sec_date:
                    label_sec = (
                        f"{sec_meta.tipo_sigla} {sec_meta.numero}/{sec_meta.ano}"
                    )
                    evidencias = [
                        *catalog_record_evidence(target_meta, "cat_alvo"),
                        text_span_evidence(
                            first_meta,
                            parsed_by_urn[first_meta.urn],
                            first_span,
                            "primeira_revogacao",
                        ),
                        *catalog_record_evidence(first_meta, "cat_rev1"),
                        text_span_evidence(
                            sec_meta,
                            parsed_by_urn[sec_meta.urn],
                            sec_span,
                            "segunda_revogacao",
                        ),
                        *catalog_record_evidence(sec_meta, "cat_rev2"),
                    ]
                    dec1 = (
                        decode_repeal_clause_strict(first_span.trecho_exato)
                        if (first_span and first_proven)
                        else None
                    )
                    dec2 = (
                        decode_repeal_clause_strict(sec_span.trecho_exato)
                        if (sec_span and sec_proven)
                        else None
                    )
                    extracao_mode = "nao_verificada"
                    extracao_motivo = ""
                    if not (
                        ctx.is_unique_key(target_meta)
                        and ctx.is_unique_key(first_meta)
                        and ctx.is_unique_key(sec_meta)
                    ):
                        extracao_motivo = "chave_catalogo_ambigua"
                    elif not (
                        _catalog_meta_verifiable(target_meta)
                        and _catalog_meta_verifiable(first_meta)
                        and _catalog_meta_verifiable(sec_meta)
                    ):
                        extracao_motivo = "catalogo_incompleto_ou_invalido"
                    elif (
                        first_meta.urn == sec_meta.urn
                        or first_meta.urn == target_meta.urn
                        or sec_meta.urn == target_meta.urn
                    ):
                        extracao_motivo = "emissor_invalido"
                    elif (
                        dec1 is None
                        or dec2 is None
                        or dec1["artigo"] != 0
                        or dec2["artigo"] != 0
                        or not _decoded_key_matches_meta(dec1, target_meta)
                        or not _decoded_key_matches_meta(dec2, target_meta)
                    ):
                        extracao_motivo = "clausula_revogacao_nao_decodificavel"
                    elif (
                        _valid_iso_date_int(first_meta.data) != first_date
                        or _valid_iso_date_int(sec_meta.data) != sec_date
                    ):
                        extracao_motivo = "data_invalida"
                    else:
                        extracao_mode = "verificada_no_kernel"
                    achados.append(
                        Achado(
                            prefixo="rev_dup",
                            categoria="revogacao_duplicada",
                            grau="certo",
                            urn_origem=sec_meta.urn,
                            norma_origem=label_sec,
                            url_origem=sec_meta.url_norma,
                            urn_alvo=target_meta.urn,
                            norma_alvo=label_alvo,
                            url_alvo=target_meta.url_norma,
                            artigo=0,
                            paragrafo=0,
                            detalhe=f"{label_alvo} já revogada por {label_first} ({first_date}) e revogada novamente em {sec_date}",
                            trecho=sec_snip,
                            payload={
                                "primeira": first_date,
                                "segunda": sec_date,
                                "base_data": "sancaoCatalogo",
                            },
                            evidencias=evidencias,
                            extracao=extracao_mode,
                            extracao_motivo=extracao_motivo,
                        )
                    )

    # 1b2. Simultaneous normative collision (LINDB art. 2º, § 1º; LC 95/1998 arts. 9º e 12)
    whole_repeals_by_norm: dict[str, set[str]] = {}
    for m_rev in catalog:
        p_rev = parsed_by_urn.get(m_rev.urn)
        if not p_rev:
            continue
        targets_rev: set[str] = set()
        for rev in p_rev.revogacoes:
            if rev.artigo != 0:
                continue
            t_rev = by_key.get(
                _norm_key(rev.target_tipo, rev.target_numero, rev.target_ano)
            )
            if t_rev and t_rev.urn != m_rev.urn:
                targets_rev.add(t_rev.urn)
        if targets_rev:
            whole_repeals_by_norm[m_rev.urn] = targets_rev

    same_day_buckets: dict[
        tuple[int, str, str],
        list[tuple[NormaMeta, ParsedNorma, object, int, str, str, str, str, str]],
    ] = {}
    for m_act in catalog:
        p_act = parsed_by_urn.get(m_act.urn)
        if not p_act or p_act.has_consolidated_history or not p_act.acoes_dispositivo:
            continue
        if m_act.source_id <= 0:
            continue
        eff_res = _resolve_effective_date(m_act, p_act)
        d_vig = eff_res[0] if eff_res is not None else 0
        vig_iso = eff_res[1] if eff_res is not None else ""
        vig_src = eff_res[2] if eff_res is not None else ""
        d_fallback = d_vig if d_vig > 0 else _iso_to_int(m_act.data)
        self_key = _norm_key(m_act.tipo_sigla, m_act.numero, m_act.ano)
        intra_by_dev: dict[
            tuple[str, str], dict[str, tuple[object, int, str, str, str]]
        ] = {}
        for acao in p_act.acoes_dispositivo:
            if (
                _norm_key(acao.target_tipo, acao.target_numero, acao.target_ano)
                == self_key
            ):
                continue
            target_key_str, alvo_id, alvo_urn, alvo_label, alvo_url = (
                _resolve_target_ref(
                    by_key, acao.target_tipo, acao.target_numero, acao.target_ano
                )
            )
            if alvo_id <= 0 or alvo_urn == m_act.urn:
                continue
            if d_vig > 0:
                same_day_buckets.setdefault(
                    (d_vig, target_key_str, acao.dispositivo), []
                ).append(
                    (
                        m_act,
                        p_act,
                        acao,
                        alvo_id,
                        alvo_urn,
                        alvo_label,
                        alvo_url,
                        vig_iso,
                        vig_src,
                    )
                )
            intra_by_dev.setdefault((target_key_str, acao.dispositivo), {}).setdefault(
                acao.op, (acao, alvo_id, alvo_urn, alvo_label, alvo_url)
            )

        # Mode 2: intra-norm self-contradiction (same norm alters and repeals the exact same device)
        for (_, disp), ops_map in sorted(intra_by_dev.items()):
            if "altera" in ops_map and "revoga" in ops_map:
                acao_alt, alvo_id, alvo_urn, alvo_label, alvo_url = ops_map["altera"]
                acao_rev, _, _, _, _ = ops_map["revoga"]
                label_m = f"{m_act.tipo_sigla} {m_act.numero}/{m_act.ano}"
                evidencias = [
                    text_span_evidence(m_act, p_act, acao_alt.span, "acao_altera"),
                    text_span_evidence(m_act, p_act, acao_rev.span, "acao_revoga"),
                ]
                achados.append(
                    Achado(
                        prefixo="col_sim",
                        categoria="colisao_normativa_simultanea",
                        grau="certo",
                        urn_origem=m_act.urn,
                        norma_origem=label_m,
                        url_origem=m_act.url_norma,
                        urn_alvo=alvo_urn,
                        norma_alvo=alvo_label,
                        url_alvo=alvo_url,
                        artigo=acao_alt.artigo,
                        paragrafo=acao_alt.paragrafo,
                        detalhe=(
                            f"{label_m} simultaneamente altera e revoga {disp} de {alvo_label} "
                            f"no mesmo ato normativo (LC 95/1998 arts. 9º e 12)"
                        ),
                        trecho=f"Altera: {acao_alt.snippet} || Revoga: {acao_rev.snippet}",
                        payload={
                            "modo": "mesmo_ato",
                            "a": {
                                "norma_id": m_act.source_id,
                                "data_vigencia": d_fallback,
                                "alvo_id": alvo_id,
                                "dispositivo": disp,
                                "op": "altera",
                                "revoga_outra": False,
                            },
                            "b": {
                                "norma_id": m_act.source_id,
                                "data_vigencia": d_fallback,
                                "alvo_id": alvo_id,
                                "dispositivo": disp,
                                "op": "revoga",
                                "revoga_outra": False,
                            },
                        },
                        evidencias=evidencias,
                        extracao="nao_verificada",
                    )
                )

    # Mode 1: same-effective-date collision across distinct norms on the same concrete target device
    pair_collisions: dict[
        tuple[str, str, str],
        list[
            tuple[
                str,
                int,
                str,
                NormaMeta,
                ParsedNorma,
                object,
                str,
                NormaMeta,
                ParsedNorma,
                object,
                str,
                int,
                str,
                str,
                str,
            ]
        ],
    ] = {}
    for (d_vig, target_key_str, disp), entries in sorted(same_day_buckets.items()):
        by_norm: dict[
            str, tuple[NormaMeta, ParsedNorma, object, int, str, str, str, str, str]
        ] = {}
        for entry in entries:
            m_e, _, a_e, _, _, _, _, _, _ = entry
            prev = by_norm.get(m_e.urn)
            if prev is None or (prev[2].op != "altera" and a_e.op == "altera"):
                by_norm[m_e.urn] = entry
        ordered_entries = sorted(
            by_norm.values(), key=lambda e: (e[0].source_id, e[0].urn)
        )
        if len(ordered_entries) < 2:
            continue
        for i in range(len(ordered_entries)):
            (
                m_a,
                p_a,
                a_a,
                alvo_id,
                alvo_urn,
                alvo_label,
                alvo_url,
                vig_iso_a,
                vig_src_a,
            ) = ordered_entries[i]
            for j in range(i + 1, len(ordered_entries)):
                m_b, p_b, a_b, _, _, _, _, _, vig_src_b = ordered_entries[j]
                if m_a.source_id == m_b.source_id:
                    continue
                if a_a.op != "altera" and a_b.op != "altera":
                    continue
                if m_b.urn in whole_repeals_by_norm.get(m_a.urn, ()):
                    continue
                if m_a.urn in whole_repeals_by_norm.get(m_b.urn, ()):
                    continue
                pair_collisions.setdefault(
                    (m_a.urn, m_b.urn, target_key_str), []
                ).append(
                    (
                        disp,
                        d_vig,
                        vig_iso_a,
                        m_a,
                        p_a,
                        a_a,
                        vig_src_a,
                        m_b,
                        p_b,
                        a_b,
                        vig_src_b,
                        alvo_id,
                        alvo_urn,
                        alvo_label,
                        alvo_url,
                    )
                )

    for _, items_pair in sorted(pair_collisions.items()):
        primary = min(items_pair, key=lambda it: _dispositivo_scope_rank(it[0]))
        (
            disp,
            d_vig,
            vig_iso,
            m_a,
            p_a,
            a_a,
            vig_src_a,
            m_b,
            p_b,
            a_b,
            vig_src_b,
            alvo_id,
            alvo_urn,
            alvo_label,
            alvo_url,
        ) = primary
        all_disps = sorted({it[0] for it in items_pair}, key=_dispositivo_scope_rank)
        disps_fmt = ", ".join(all_disps)
        label_a = f"{m_a.tipo_sigla} {m_a.numero}/{m_a.ano}"
        label_b = f"{m_b.tipo_sigla} {m_b.numero}/{m_b.ano}"
        evidencias = [
            text_span_evidence(m_a, p_a, a_a.span, "acao_norma_a"),
            text_span_evidence(m_b, p_b, a_b.span, "acao_norma_b"),
        ]
        if p_a.vigencia_span is not None:
            evidencias.append(
                text_span_evidence(m_a, p_a, p_a.vigencia_span, "clausula_vigencia_a")
            )
        if vig_src_a == "data_publicacao":
            evidencias.append(
                catalog_field_evidence(m_a, "data_publicacao", "data_publicacao_a")
            )
        if p_b.vigencia_span is not None:
            evidencias.append(
                text_span_evidence(m_b, p_b, p_b.vigencia_span, "clausula_vigencia_b")
            )
        if vig_src_b == "data_publicacao":
            evidencias.append(
                catalog_field_evidence(m_b, "data_publicacao", "data_publicacao_b")
            )
        achados.append(
            Achado(
                prefixo="col_sim",
                categoria="colisao_normativa_simultanea",
                grau="certo",
                urn_origem=m_a.urn,
                norma_origem=label_a,
                url_origem=m_a.url_norma,
                urn_alvo=alvo_urn,
                norma_alvo=alvo_label,
                url_alvo=alvo_url,
                artigo=a_a.artigo,
                paragrafo=a_a.paragrafo,
                detalhe=(
                    f"{label_a} e {label_b} entram em vigor na mesma data ({vig_iso}) e "
                    f"atuam simultaneamente sobre {disps_fmt} de {alvo_label} sem revogação expressa entre si "
                    f"(LINDB art. 2º, § 1º; LC 95/1998 arts. 9º e 12)"
                ),
                trecho=f"{label_a}: {a_a.snippet} || {label_b}: {a_b.snippet}",
                payload={
                    "modo": "mesma_data",
                    "a": {
                        "norma_id": m_a.source_id,
                        "data_vigencia": d_vig,
                        "alvo_id": alvo_id,
                        "dispositivo": disp,
                        "op": a_a.op,
                        "revoga_outra": False,
                    },
                    "b": {
                        "norma_id": m_b.source_id,
                        "data_vigencia": d_vig,
                        "alvo_id": alvo_id,
                        "dispositivo": disp,
                        "op": a_b.op,
                        "revoga_outra": False,
                    },
                },
                evidencias=evidencias,
                extracao="nao_verificada",
            )
        )
