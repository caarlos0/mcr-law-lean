"""Cross-reference and ambiguous duplicated-provision reference detectors."""

from __future__ import annotations

from scripts.analyze import (
    Achado,
    _article_header_span,
    _decoded_key_matches_meta,
    _iso_to_int,
    _norm_key,
    _valid_iso_date_int,
    catalog_record_evidence,
    decode_article_header_strict,
    decode_citation_strict,
    decode_device_citation_strict,
    decode_repeal_clause_strict,
    format_caminho_dispositivo,
    text_span_evidence,
    verify_remissao_dispositivo_duplicado_alvo_strict,
)
from scripts.analyzers.context import CorpusContext
from scripts.desig import decode_artigo
from scripts.parse_norma import ParsedArtigo, ParsedNorma, TextSpan
from scripts.sources.sapl import NormaMeta


def analyze_norma_remissoes(
    ctx: CorpusContext,
    meta: NormaMeta,
    parsed: ParsedNorma,
    label_origem: str,
    data_sancao_int: int | None,
    citing_repealed: bool,
    achados: list[Achado],
) -> None:
    """Detect forward citations, citations to repealed norms/articles, and missing target articles."""
    if citing_repealed:
        return
    by_key = ctx.by_key
    parsed_by_urn = ctx.parsed_by_urn
    revogada_norma = ctx.revogada_norma
    revogada_norma_eventos = ctx.revogada_norma_eventos
    revogado_artigo = ctx.revogado_artigo
    revogado_artigo_eventos = ctx.revogado_artigo_eventos
    data_corte = ctx.data_corte

    seen_rem_keys: set[tuple[str, int]] = set()
    self_repealed_targets: set[str] = set()
    for rem in parsed.remissoes:
        if rem.is_repeal_clause:
            t = by_key.get(
                _norm_key(rem.target_tipo, rem.target_numero, rem.target_ano)
            )
            if t:
                self_repealed_targets.add(t.urn)

    for rem in parsed.remissoes:
        if rem.is_repeal_clause:
            continue
        target = by_key.get(
            _norm_key(rem.target_tipo, rem.target_numero, rem.target_ano)
        )
        if not target or target.urn == meta.urn:
            continue
        rem_dedup = (target.urn, rem.artigo)
        if rem_dedup in seen_rem_keys:
            continue
        seen_rem_keys.add(rem_dedup)
        label_alvo = f"{target.tipo_sigla} {target.numero}/{target.ano}"
        target_parsed = parsed_by_urn.get(target.urn)

        # Forward citation: unamended law cites a norm enacted in a later year
        target_date_int = _iso_to_int(target.data)
        snip_low = rem.snippet.lower()
        is_editorial_note = any(
            k in snip_low
            for k in (
                "(revogad",
                "(alterad",
                "(acrescid",
                "(incluíd",
                "(incluid",
                "(redação",
                "(redacao",
            )
        )
        if (
            not parsed.has_consolidated_history
            and not is_editorial_note
            and target.ano > meta.ano
            and data_sancao_int
            and target_date_int
            and data_sancao_int < target_date_int
        ):
            evidencias = [
                text_span_evidence(meta, parsed, rem.span, "remissao_origem"),
                *catalog_record_evidence(meta, "cat_origem"),
                *catalog_record_evidence(target, "cat_alvo"),
            ]
            dec_cit = (
                decode_citation_strict(rem.span.trecho_exato) if rem.span else None
            )
            extracao_mode = "nao_verificada"
            extracao_motivo = ""
            if not ctx.is_unique_key(target):
                extracao_motivo = "chave_catalogo_ambigua"
            elif not (
                ctx.catalog_meta_verifiable(meta)
                and ctx.catalog_meta_verifiable(target)
            ):
                extracao_motivo = "catalogo_incompleto_ou_invalido"
            elif meta.urn == target.urn:
                extracao_motivo = "auto_remissao"
            elif (
                dec_cit is None
                or dec_cit["artigo"] != rem.artigo
                or dec_cit["paragrafo"] != rem.paragrafo
                or not _decoded_key_matches_meta(dec_cit, target)
            ):
                extracao_motivo = "citacao_nao_decodificavel_ou_conflito_data"
            elif (
                _valid_iso_date_int(meta.data) != data_sancao_int
                or _valid_iso_date_int(target.data) != target_date_int
            ):
                extracao_motivo = "data_invalida"
            else:
                extracao_mode = "verificada_no_kernel"
            achados.append(
                Achado(
                    prefixo="rem_fut",
                    categoria="remissao_futura",
                    grau="provavel",
                    urn_origem=meta.urn,
                    norma_origem=label_origem,
                    url_origem=meta.url_norma,
                    urn_alvo=target.urn,
                    norma_alvo=label_alvo,
                    url_alvo=target.url_norma,
                    artigo=rem.artigo,
                    paragrafo=rem.paragrafo,
                    detalhe=f"Norma de {data_sancao_int} cita norma posterior {label_alvo} ({target_date_int})",
                    trecho=rem.snippet,
                    payload={
                        "data_origem": data_sancao_int,
                        "data_alvo": target_date_int,
                        "artigo": rem.artigo,
                        "paragrafo": rem.paragrafo,
                    },
                    evidencias=evidencias,
                    extracao=extracao_mode,
                    extracao_motivo=extracao_motivo,
                )
            )

        if target.urn in revogada_norma:
            if (
                meta.urn in revogada_norma[target.urn]
                or target.urn in self_repealed_targets
            ):
                continue
            if (
                target_parsed is not None
                and target_parsed.self_revogada_ref is not None
                and target_parsed.self_revogada_ref
                == _norm_key(meta.tipo_sigla, meta.numero, meta.ano)
            ):
                continue
            if any(
                k in snip_low
                for k in ("revogad", "revoga ", "revoga-se", "revogam", "revogando")
            ):
                continue
            operative_evs = sorted(
                (
                    (ev_date, ev_meta, ev_span, ev_proven)
                    for ev_date, ev_meta, _, ev_span, ev_proven in revogada_norma_eventos.get(
                        target.urn, []
                    )
                    if ev_meta.urn != meta.urn
                    and ev_meta.urn != target.urn
                    and ev_span is not None
                    and ev_meta.urn in parsed_by_urn
                ),
                key=lambda x: (x[0] if x[0] > 0 else 99999999, x[1].urn),
            )
            evidencias = [text_span_evidence(meta, parsed, rem.span, "remissao_origem")]
            extracao_mode = "nao_verificada"
            extracao_motivo = ""
            resultado_temporal = "dataDesconhecida"
            rev_date_chosen = 0

            if operative_evs:
                rev_date_chosen, rev_meta, rev_span, rev_proven = operative_evs[0]
                evidencias.extend(catalog_record_evidence(meta, "cat_origem"))
                evidencias.extend(catalog_record_evidence(target, "cat_alvo"))
                evidencias.append(
                    text_span_evidence(
                        rev_meta,
                        parsed_by_urn[rev_meta.urn],
                        rev_span,
                        "revogacao_alvo",
                    )
                )
                evidencias.extend(catalog_record_evidence(rev_meta, "cat_revogadora"))
                orig_d = _valid_iso_date_int(meta.data)
                rev_d = _valid_iso_date_int(rev_meta.data)
                if orig_d is not None and rev_d is not None:
                    if rev_d > data_corte:
                        resultado_temporal = "revogadaAposCorte"
                    elif rev_d <= orig_d:
                        resultado_temporal = "jaQuebradaNaOrigem"
                    else:
                        resultado_temporal = "quebrouEmVida"
                dec_cit = (
                    decode_citation_strict(rem.span.trecho_exato) if rem.span else None
                )
                dec_rev = (
                    decode_repeal_clause_strict(rev_span.trecho_exato)
                    if rev_proven
                    else None
                )
                if not (ctx.is_unique_key(target) and ctx.is_unique_key(rev_meta)):
                    extracao_motivo = "chave_catalogo_ambigua"
                elif not (
                    ctx.catalog_meta_verifiable(meta)
                    and ctx.catalog_meta_verifiable(target)
                    and ctx.catalog_meta_verifiable(rev_meta)
                ):
                    extracao_motivo = "catalogo_incompleto_ou_invalido"
                elif resultado_temporal == "revogadaAposCorte":
                    extracao_motivo = "revogada_apos_corte"
                elif resultado_temporal not in ("jaQuebradaNaOrigem", "quebrouEmVida"):
                    extracao_motivo = "data_desconhecida"
                elif (
                    dec_cit is None
                    or dec_cit["artigo"] != rem.artigo
                    or dec_cit["paragrafo"] != rem.paragrafo
                    or not _decoded_key_matches_meta(dec_cit, target)
                ):
                    extracao_motivo = "citacao_nao_decodificavel_ou_conflito_data"
                elif (
                    dec_rev is None
                    or dec_rev["artigo"] != 0
                    or not _decoded_key_matches_meta(dec_rev, target)
                ):
                    extracao_motivo = "clausula_revogacao_nao_decodificavel"
                else:
                    extracao_mode = "verificada_no_kernel"
            else:
                extracao_motivo = "cabecalho_consolidado_sem_clausula_operativa"
                if target_parsed and target_parsed.self_revogada_span is not None:
                    evidencias.append(
                        text_span_evidence(
                            target,
                            target_parsed,
                            target_parsed.self_revogada_span,
                            "revogacao_alvo",
                        )
                    )
            achados.append(
                Achado(
                    prefixo="rem_norma_rev",
                    categoria="remissao_norma_revogada",
                    grau="provavel",
                    urn_origem=meta.urn,
                    norma_origem=label_origem,
                    url_origem=meta.url_norma,
                    urn_alvo=target.urn,
                    norma_alvo=label_alvo,
                    url_alvo=target.url_norma,
                    artigo=rem.artigo,
                    paragrafo=rem.paragrafo,
                    detalhe=f"Remissão à norma revogada {label_alvo}",
                    trecho=rem.snippet,
                    payload={
                        "revogada": True,
                        "artigos": [],
                        "verificavel": True,
                        "anexos_opacos": False,
                        "remissao": {
                            "artigo": rem.artigo,
                            "paragrafo": rem.paragrafo,
                            "inciso": 0,
                        },
                        "esperado": "normaRevogada",
                        "base_data": "sancaoCatalogo",
                        "data_corte": data_corte,
                        "resultado_temporal": resultado_temporal,
                        "data_revogacao": rev_date_chosen,
                    },
                    evidencias=evidencias,
                    extracao=extracao_mode,
                    extracao_motivo=extracao_motivo,
                )
            )
            continue

        if rem.artigo == 0 or not target_parsed or not target_parsed.artigos:
            continue

        art_map: dict[int, ParsedArtigo] = {a.desig: a for a in target_parsed.artigos}
        target_art = art_map.get(rem.artigo)
        art_revoked = (target.urn, rem.artigo) in revogado_artigo or (
            target_art is not None and target_art.revogado
        )

        art_records = [
            {
                "num": a.desig,
                "revogado": a.revogado or ((target.urn, a.desig) in revogado_artigo),
                "paragrafos": sorted(set(a.paragrafos)),
                "paragrafos_revogados": sorted(set(a.paragrafos_revogados)),
            }
            for a in sorted(target_parsed.artigos, key=lambda x: x.desig)
        ]

        max_art = max(art_map) if art_map else 0
        max_art_num = max_art // 100
        well_parsed = max_art_num >= 3 and len(art_map) >= max(
            3, int(max_art_num * 0.6)
        )
        is_out_of_bounds = rem.artigo > max_art
        is_missing_suffix = (rem.artigo % 100) != 0 and (
            (rem.artigo // 100) * 100
        ) in art_map
        rem_num = rem.artigo // 100
        is_ocr_ref_ordinal = (
            (rem.artigo % 100) == 0
            and rem_num >= 10
            and (rem_num % 10) in (0, 2, 8, 9)
            and ((rem_num // 10) * 100) in art_map
            and f"{rem_num}º" not in rem.snippet
            and f"{rem_num}°" not in rem.snippet
        )
        if (
            target_art is None
            and not target_parsed.anexos_opacos
            and target_parsed.has_closing_clause
            and well_parsed
            and not is_ocr_ref_ordinal
            and (is_out_of_bounds or is_missing_suffix)
        ):
            evidencias = [text_span_evidence(meta, parsed, rem.span, "remissao_origem")]
            last_art = max(target_parsed.artigos, key=lambda a: a.desig)
            if last_art.span is not None:
                evidencias.append(
                    text_span_evidence(
                        target, target_parsed, last_art.span, "ultimo_artigo_alvo"
                    )
                )
            achados.append(
                Achado(
                    prefixo="rem_art_inex",
                    categoria="remissao_artigo_inexistente",
                    grau="provavel",
                    urn_origem=meta.urn,
                    norma_origem=label_origem,
                    url_origem=meta.url_norma,
                    urn_alvo=target.urn,
                    norma_alvo=label_alvo,
                    url_alvo=target.url_norma,
                    artigo=rem.artigo,
                    paragrafo=rem.paragrafo,
                    detalhe=f"{decode_artigo(rem.artigo)} não encontrado em {label_alvo}",
                    trecho=rem.snippet,
                    payload={
                        "revogada": False,
                        "artigos": art_records,
                        "verificavel": True,
                        "anexos_opacos": False,
                        "remissao": {
                            "artigo": rem.artigo,
                            "paragrafo": rem.paragrafo,
                            "inciso": 0,
                        },
                        "esperado": "artigoInexistente",
                    },
                    evidencias=evidencias,
                    extracao="nao_verificada",
                    extracao_motivo="ausencia_sem_cobertura_integral_no_kernel",
                )
            )
        elif target_art is not None and art_revoked:
            operative_art_evs = sorted(
                (
                    (ev_date, ev_meta, ev_span, ev_proven)
                    for ev_date, ev_meta, ev_span, ev_proven in revogado_artigo_eventos.get(
                        (target.urn, rem.artigo), []
                    )
                    if ev_meta.urn != meta.urn
                    and ev_meta.urn != target.urn
                    and ev_span is not None
                    and ev_meta.urn in parsed_by_urn
                ),
                key=lambda x: (x[0] if x[0] > 0 else 99999999, x[1].urn),
            )
            target_art_head_span = _article_header_span(target_art.span)
            evidencias = [text_span_evidence(meta, parsed, rem.span, "remissao_origem")]
            if target_art_head_span is not None:
                evidencias.append(
                    text_span_evidence(
                        target,
                        target_parsed,
                        target_art_head_span,
                        "artigo_alvo_revogado",
                    )
                )
            elif target_art.span is not None:
                evidencias.append(
                    text_span_evidence(
                        target, target_parsed, target_art.span, "artigo_alvo_revogado"
                    )
                )
            extracao_mode = "nao_verificada"
            extracao_motivo = ""
            resultado_temporal = "dataDesconhecida"
            rev_art_date = 0

            if operative_art_evs:
                rev_art_date, rev_meta, rev_span, rev_proven = operative_art_evs[0]
                evidencias.extend(catalog_record_evidence(meta, "cat_origem"))
                evidencias.extend(catalog_record_evidence(target, "cat_alvo"))
                evidencias.append(
                    text_span_evidence(
                        rev_meta,
                        parsed_by_urn[rev_meta.urn],
                        rev_span,
                        "revogacao_artigo_alvo",
                    )
                )
                evidencias.extend(catalog_record_evidence(rev_meta, "cat_revogadora"))
                orig_d = _valid_iso_date_int(meta.data)
                rev_d = _valid_iso_date_int(rev_meta.data)
                if orig_d is not None and rev_d is not None:
                    if rev_d > data_corte:
                        resultado_temporal = "revogadaAposCorte"
                    elif rev_d <= orig_d:
                        resultado_temporal = "jaQuebradaNaOrigem"
                    else:
                        resultado_temporal = "quebrouEmVida"
                dec_cit = (
                    decode_citation_strict(rem.span.trecho_exato) if rem.span else None
                )
                dec_rev = (
                    decode_repeal_clause_strict(rev_span.trecho_exato)
                    if rev_proven
                    else None
                )
                dec_art = (
                    decode_article_header_strict(target_art_head_span.trecho_exato)
                    if target_art_head_span is not None
                    else None
                )
                if not (ctx.is_unique_key(target) and ctx.is_unique_key(rev_meta)):
                    extracao_motivo = "chave_catalogo_ambigua"
                elif not (
                    ctx.catalog_meta_verifiable(meta)
                    and ctx.catalog_meta_verifiable(target)
                    and ctx.catalog_meta_verifiable(rev_meta)
                ):
                    extracao_motivo = "catalogo_incompleto_ou_invalido"
                elif resultado_temporal == "revogadaAposCorte":
                    extracao_motivo = "revogada_apos_corte"
                elif resultado_temporal not in ("jaQuebradaNaOrigem", "quebrouEmVida"):
                    extracao_motivo = "data_desconhecida"
                elif dec_art != rem.artigo:
                    extracao_motivo = "cabecalho_artigo_nao_decodificavel"
                elif (
                    dec_cit is None
                    or dec_cit["artigo"] != rem.artigo
                    or dec_cit["paragrafo"] != rem.paragrafo
                    or not _decoded_key_matches_meta(dec_cit, target)
                ):
                    extracao_motivo = "citacao_nao_decodificavel_ou_conflito_data"
                elif (
                    dec_rev is None
                    or dec_rev["artigo"] != rem.artigo
                    or not _decoded_key_matches_meta(dec_rev, target)
                ):
                    extracao_motivo = "clausula_revogacao_artigo_nao_decodificavel"
                else:
                    extracao_mode = "verificada_no_kernel"
            else:
                extracao_motivo = "marcador_inline_sem_data"
            achados.append(
                Achado(
                    prefixo="rem_art_rev",
                    categoria="remissao_artigo_revogado",
                    grau="provavel",
                    urn_origem=meta.urn,
                    norma_origem=label_origem,
                    url_origem=meta.url_norma,
                    urn_alvo=target.urn,
                    norma_alvo=label_alvo,
                    url_alvo=target.url_norma,
                    artigo=rem.artigo,
                    paragrafo=rem.paragrafo,
                    detalhe=f"{decode_artigo(rem.artigo)} revogado em {label_alvo}",
                    trecho=rem.snippet,
                    payload={
                        "revogada": False,
                        "artigos": art_records,
                        "verificavel": True,
                        "anexos_opacos": False,
                        "remissao": {
                            "artigo": rem.artigo,
                            "paragrafo": rem.paragrafo,
                            "inciso": 0,
                        },
                        "esperado": "artigoRevogado",
                        "base_data": "sancaoCatalogo",
                        "data_corte": data_corte,
                        "resultado_temporal": resultado_temporal,
                        "data_revogacao": rev_art_date,
                    },
                    evidencias=evidencias,
                    extracao=extracao_mode,
                    extracao_motivo=extracao_motivo,
                )
            )


def analyze_remissao_dispositivo_duplicado(
    ctx: CorpusContext,
    achados: list[Achado],
) -> None:
    """Detect ambiguous references targeting duplicated provisions in clean norms."""
    catalog = ctx.catalog
    parsed_by_urn = ctx.parsed_by_urn
    by_key_all = ctx.by_key_all
    revogada_norma = ctx.revogada_norma
    revogado_artigo = ctx.revogado_artigo

    target_dup_index: dict[
        int, dict[tuple[int, int, int, int], tuple[int, int, TextSpan, TextSpan]]
    ] = {}
    for t_meta in catalog:
        t_parsed = parsed_by_urn.get(t_meta.urn)
        if (
            t_parsed is None
            or t_parsed.has_consolidated_history
            or t_parsed.has_duplicate_scan
            or t_parsed.has_ocr_noise
            or t_parsed.has_truncation
            or t_parsed.has_unparsed_artigo
            or t_parsed.self_revogada
            or t_meta.urn in revogada_norma
        ):
            continue
        scopes: dict[
            tuple[int, int, int, int], tuple[int, int, TextSpan, TextSpan]
        ] = {}
        art_groups: dict[int, list] = {}
        for occ in t_parsed.artigo_ocorrencias:
            art_groups.setdefault(occ.desig, []).append(occ)
        for art_d, occs in art_groups.items():
            if (t_meta.urn, art_d) in revogado_artigo:
                continue
            if len(occs) >= 2:
                if all(
                    not o.revogado
                    and not o.suspect_ocr
                    and not o.has_ocr_noise
                    and not o.has_truncation
                    and not o.has_amendment_block
                    and o.span is not None
                    for o in occs
                ):
                    o1, o2 = occs[0], occs[1]
                    if (
                        o1.span.inicio < o2.span.inicio
                        and o1.span.linha_inicio < o2.span.linha_inicio
                    ):
                        scopes[(art_d, 0, 0, 0)] = (
                            o1.span.inicio,
                            o2.span.fim,
                            o1.span,
                            o2.span,
                        )
                continue
            occ = occs[0]
            if (
                occ.revogado
                or occ.suspect_ocr
                or occ.has_ocr_noise
                or occ.has_truncation
                or occ.has_amendment_block
                or occ.span is None
            ):
                continue
            if not occ.has_unparsed_inciso:
                caput_inc_groups: dict[int, list] = {}
                for inc_o in occ.incisos:
                    caput_inc_groups.setdefault(inc_o.desig, []).append(inc_o)
                for inc_d, incs in caput_inc_groups.items():
                    if len(incs) >= 2:
                        if all(
                            not i.revogado
                            and not i.has_ocr_noise
                            and not i.has_truncation
                            and i.span is not None
                            for i in incs
                        ):
                            i1, i2 = incs[0], incs[1]
                            if (
                                i1.span.inicio < i2.span.inicio
                                and i1.span.linha_inicio < i2.span.linha_inicio
                            ):
                                scopes[(art_d, 0, inc_d, 0)] = (
                                    occ.span.inicio,
                                    i2.span.fim,
                                    i1.span,
                                    i2.span,
                                )
                        continue
                    inc_o = incs[0]
                    if (
                        inc_o.revogado
                        or inc_o.has_ocr_noise
                        or inc_o.has_truncation
                        or inc_o.has_unparsed_alinea
                        or inc_o.span is None
                    ):
                        continue
                    ali_groups: dict[int, list] = {}
                    for ali_o in inc_o.alineas:
                        ali_groups.setdefault(ali_o.desig, []).append(ali_o)
                    for ali_d, alis in ali_groups.items():
                        if len(alis) >= 2 and all(
                            not a.revogado and a.span is not None for a in alis
                        ):
                            a1, a2 = alis[0], alis[1]
                            if (
                                a1.span.inicio < a2.span.inicio
                                and a1.span.linha_inicio < a2.span.linha_inicio
                            ):
                                scopes[(art_d, 0, inc_d, ali_d)] = (
                                    occ.span.inicio,
                                    a2.span.fim,
                                    a1.span,
                                    a2.span,
                                )
            if not occ.has_unparsed_paragrafo:
                par_groups: dict[int, list] = {}
                for par_o in occ.paragrafos:
                    par_groups.setdefault(par_o.desig, []).append(par_o)
                for par_d, pars in par_groups.items():
                    if len(pars) >= 2:
                        if all(
                            not p.revogado
                            and not p.has_ocr_noise
                            and not p.has_truncation
                            and p.span is not None
                            for p in pars
                        ):
                            p1, p2 = pars[0], pars[1]
                            if (
                                p1.span.inicio < p2.span.inicio
                                and p1.span.linha_inicio < p2.span.linha_inicio
                            ):
                                scopes[(art_d, par_d, 0, 0)] = (
                                    occ.span.inicio,
                                    p2.span.fim,
                                    p1.span,
                                    p2.span,
                                )
                        continue
                    par_o = pars[0]
                    if (
                        par_o.revogado
                        or par_o.has_ocr_noise
                        or par_o.has_truncation
                        or par_o.has_unparsed_inciso
                        or par_o.span is None
                    ):
                        continue
                    inc_groups: dict[int, list] = {}
                    for inc_o in par_o.incisos:
                        inc_groups.setdefault(inc_o.desig, []).append(inc_o)
                    for inc_d, incs in inc_groups.items():
                        if len(incs) >= 2:
                            if all(
                                not i.revogado
                                and not i.has_ocr_noise
                                and not i.has_truncation
                                and i.span is not None
                                for i in incs
                            ):
                                i1, i2 = incs[0], incs[1]
                                if (
                                    i1.span.inicio < i2.span.inicio
                                    and i1.span.linha_inicio < i2.span.linha_inicio
                                ):
                                    scopes[(art_d, par_d, inc_d, 0)] = (
                                        occ.span.inicio,
                                        i2.span.fim,
                                        i1.span,
                                        i2.span,
                                    )
                            continue
                        inc_o = incs[0]
                        if (
                            inc_o.revogado
                            or inc_o.has_ocr_noise
                            or inc_o.has_truncation
                            or inc_o.has_unparsed_alinea
                            or inc_o.span is None
                        ):
                            continue
                        ali_groups = {}
                        for ali_o in inc_o.alineas:
                            ali_groups.setdefault(ali_o.desig, []).append(ali_o)
                        for ali_d, alis in ali_groups.items():
                            if len(alis) >= 2 and all(
                                not a.revogado and a.span is not None for a in alis
                            ):
                                a1, a2 = alis[0], alis[1]
                                if (
                                    a1.span.inicio < a2.span.inicio
                                    and a1.span.linha_inicio < a2.span.linha_inicio
                                ):
                                    scopes[(art_d, par_d, inc_d, ali_d)] = (
                                        occ.span.inicio,
                                        a2.span.fim,
                                        a1.span,
                                        a2.span,
                                    )
        if scopes:
            target_dup_index[t_meta.source_id] = scopes

    seen_rem_dup: set[tuple[int, int, int, int, int, int]] = set()
    for meta in catalog:
        parsed = parsed_by_urn.get(meta.urn)
        if (
            parsed is None
            or not parsed.remissoes_dispositivo
            or parsed.has_consolidated_history
            or parsed.has_duplicate_scan
            or parsed.has_ocr_noise
            or parsed.has_truncation
            or parsed.self_revogada
            or meta.urn in revogada_norma
        ):
            continue
        label_origem = f"{meta.tipo_sigla} {meta.numero}/{meta.ano}"
        meta_date_int = _valid_iso_date_int(meta.data)
        for rem in parsed.remissoes_dispositivo:
            if rem.span is None:
                continue
            dec_cit = decode_device_citation_strict(rem.span.trecho_exato)
            if (
                dec_cit is None
                or dec_cit["modo"] != rem.modo
                or dec_cit["artigo"] != rem.artigo
                or dec_cit["paragrafo"] != rem.paragrafo
                or dec_cit["inciso"] != rem.inciso
                or dec_cit["alinea"] != rem.alinea
            ):
                continue

            if rem.modo == "interna_explicita":
                target = meta
                ctx_mode = "interna_explicita"
            else:
                key_matches = by_key_all.get(
                    _norm_key(rem.target_tipo, rem.target_numero, rem.target_ano)
                )
                if not key_matches or len(key_matches) != 1:
                    continue
                target = key_matches[0]
                if not (
                    ctx.catalog_meta_verifiable(meta)
                    and ctx.catalog_meta_verifiable(target)
                ):
                    continue
                if not _decoded_key_matches_meta(dec_cit, target):
                    continue
                if target.urn == meta.urn:
                    if target.source_id != meta.source_id:
                        continue
                    ctx_mode = "interna_nomeada"
                else:
                    target_date_int = _valid_iso_date_int(target.data)
                    if (
                        meta_date_int is None
                        or target_date_int is None
                        or target_date_int > meta_date_int
                    ):
                        continue
                    ctx_mode = "externa"

            path_key = (rem.artigo, rem.paragrafo, rem.inciso, rem.alinea)
            dedup_key = (meta.source_id, target.source_id, *path_key)
            if dedup_key in seen_rem_dup:
                continue

            t_scopes = target_dup_index.get(target.source_id)
            if not t_scopes or path_key not in t_scopes:
                continue
            target_parsed = parsed_by_urn.get(target.urn)
            if target_parsed is None:
                continue

            slice_start, slice_end, span1, span2 = t_scopes[path_key]
            slice_sp = target_parsed.slice_span(slice_start, slice_end)
            if slice_sp is None:
                continue
            pos1 = span1.linha_inicio - slice_sp.linha_inicio
            pos2 = span2.linha_inicio - slice_sp.linha_inicio
            caminho_dict = {
                "artigo": rem.artigo,
                "paragrafo": rem.paragrafo,
                "inciso": rem.inciso,
                "alinea": rem.alinea,
            }
            if not verify_remissao_dispositivo_duplicado_alvo_strict(
                slice_sp.trecho_exato, caminho_dict, pos1, pos2
            ):
                continue

            seen_rem_dup.add(dedup_key)
            label_alvo = f"{target.tipo_sigla} {target.numero}/{target.ano}"
            caminho_fmt = format_caminho_dispositivo(
                rem.artigo, rem.paragrafo, rem.inciso, rem.alinea
            )
            linha1 = span1.linha_inicio
            linha2 = span2.linha_inicio
            evidencias = [
                text_span_evidence(meta, parsed, rem.span, "remissao_origem"),
                text_span_evidence(
                    target, target_parsed, slice_sp, "recorte_estrutural"
                ),
                text_span_evidence(target, target_parsed, span1, "alvo_ocorrencia_1"),
                text_span_evidence(target, target_parsed, span2, "alvo_ocorrencia_2"),
            ]
            if ctx_mode in ("interna_nomeada", "externa"):
                evidencias.extend(catalog_record_evidence(meta, "cat_origem"))
                evidencias.extend(catalog_record_evidence(target, "cat_alvo"))

            achados.append(
                Achado(
                    prefixo="rem_dup",
                    categoria="remissao_dispositivo_duplicado",
                    grau="provavel",
                    urn_origem=meta.urn,
                    norma_origem=label_origem,
                    url_origem=meta.url_norma,
                    urn_alvo=target.urn,
                    norma_alvo=label_alvo,
                    url_alvo=target.url_norma,
                    artigo=rem.artigo,
                    paragrafo=rem.paragrafo,
                    detalhe=(
                        f"Remissão ambígua a {caminho_fmt} em {label_alvo}: "
                        f"duas ocorrências no mesmo escopo (linhas {linha1} e {linha2})."
                    ),
                    trecho=rem.snippet,
                    payload={
                        "modo": ctx_mode,
                        "caminho": caminho_dict,
                        "pos1": pos1,
                        "pos2": pos2,
                        "linha1": linha1,
                        "linha2": linha2,
                        "source_id_origem": meta.source_id,
                        "source_id_alvo": target.source_id,
                    },
                    evidencias=evidencias,
                    extracao="verificada_no_kernel",
                )
            )
