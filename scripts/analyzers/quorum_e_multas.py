"""Quorum shortfall and fine-range ordering/incompatibility detectors."""

from __future__ import annotations

from scripts.analyze import (
    Achado,
    _norm_key,
    catalog_record_evidence,
    is_supported_fine_range_strict,
    quorum_config_evidence,
    text_span_evidence,
    vote_record_evidence,
)
from scripts.analyzers.context import CorpusContext, _fmt_fine
from scripts.desig import decode_artigo
from scripts.parse_norma import TextSpan
from scripts.quorum import (
    RULE_LABELS,
    eligible_approved_shortfall_rounds,
    evaluate_corpus_quorum,
)


def analyze_quorum(
    ctx: CorpusContext,
    quorum_config: dict | None,
    votacoes: dict | list[dict] | None,
    incomplete_materia_ids: set[int] | None,
    votacoes_source: str | None,
    quorum_config_source: str | None,
    achados: list[Achado],
) -> dict | None:
    """Evaluate corpus quorum rules and emit quorum_insuficiente findings."""
    if quorum_config is None and votacoes is None:
        return None
    quorum_report = evaluate_corpus_quorum(
        ctx.catalog,
        quorum_config=quorum_config,
        votacoes=votacoes,
        incomplete_materia_ids=incomplete_materia_ids,
    )
    quorum_summary = quorum_report["resumo"]
    raw_vote_records: list[dict] = (
        [r for r in (votacoes.get("records") or []) if isinstance(r, dict)]
        if isinstance(votacoes, dict)
        else (
            [r for r in votacoes if isinstance(r, dict)]
            if isinstance(votacoes, list)
            else []
        )
    )
    vote_by_id: dict[int, dict] = {}
    vote_id_counts: dict[int, int] = {}
    for rec in raw_vote_records:
        vid = rec.get("id")
        if isinstance(vid, int) and not isinstance(vid, bool) and vid > 0:
            vote_id_counts[vid] = vote_id_counts.get(vid, 0) + 1
            vote_by_id[vid] = rec
    votacoes_label = votacoes_source or "votacoes.json"
    config_label = quorum_config_source or "quorum_config.json"

    for entry in quorum_report["registros"]:
        meta = ctx.by_urn.get(entry["urn"])
        if meta is None:
            continue
        regra_label = RULE_LABELS.get(entry["regra"], str(entry["regra"]))
        for rnd in eligible_approved_shortfall_rounds(entry):
            payload = {
                "regra": entry["regra"],
                "membros": entry["membros"],
                "sim": rnd["sim"],
                "nao": rnd["nao"],
                "abstencoes": rnd["abstencoes"],
                "limiar": entry["limiar"],
                "materia_id": entry["materia_id"],
                "votacao_id": rnd["votacao_id"],
            }
            if rnd.get("turno"):
                payload["turno"] = rnd["turno"]
            vid = rnd.get("votacao_id")
            has_unique_vote_id = (
                isinstance(vid, int)
                and not isinstance(vid, bool)
                and vid > 0
                and vote_id_counts.get(vid, 0) == 1
            )
            vote_rec = vote_by_id.get(vid) if has_unique_vote_id else None
            fallback_vote_rec = vote_rec
            if fallback_vote_rec is None:
                for rec in raw_vote_records:
                    raw_mid = (
                        rec["materia"] if "materia" in rec else rec.get("materia_id")
                    )
                    rec_sim = (
                        rec["numero_votos_sim"]
                        if "numero_votos_sim" in rec
                        else rec.get("sim")
                    )
                    rec_nao = (
                        rec["numero_votos_nao"]
                        if "numero_votos_nao" in rec
                        else rec.get("nao")
                    )
                    rec_abs = (
                        rec["numero_votos_abstencoes"]
                        if "numero_votos_abstencoes" in rec
                        else rec.get("abstencoes")
                    )
                    if (
                        raw_mid == entry["materia_id"]
                        and rec_sim == rnd["sim"]
                        and rec_nao == rnd["nao"]
                        and (rec_abs if rec_abs is not None else 0) == rnd["abstencoes"]
                    ):
                        fallback_vote_rec = rec
                        break
            extracao_mode = "nao_verificada"
            extracao_motivo = ""
            if not has_unique_vote_id or vote_rec is None:
                extracao_motivo = "votacao_sem_id_unico"
            elif quorum_config is None:
                extracao_motivo = "config_quorum_ausente"
            elif not ctx.catalog_meta_verifiable(meta):
                extracao_motivo = "catalogo_incompleto_ou_invalido"
            elif (
                not isinstance(entry.get("materia_id"), int) or entry["materia_id"] <= 0
            ):
                extracao_motivo = "materia_invalida"
            else:
                extracao_mode = "verificada_no_kernel"

            quorum_evidencias = [
                *catalog_record_evidence(meta, "cat_norma", include_materia=True),
            ]
            if fallback_vote_rec is not None:
                quorum_evidencias.append(
                    vote_record_evidence(
                        meta, fallback_vote_rec, votacoes_source=votacoes_label
                    )
                )
            if quorum_config is not None:
                quorum_evidencias.append(
                    quorum_config_evidence(
                        meta, quorum_config, config_source=config_label
                    )
                )
            achados.append(
                Achado(
                    prefixo="quorum",
                    categoria="quorum_insuficiente",
                    grau="certo",
                    urn_origem=meta.urn,
                    norma_origem=entry["norma"],
                    url_origem=meta.url_norma,
                    urn_alvo=meta.urn,
                    norma_alvo=entry["norma"],
                    url_alvo=meta.url_norma,
                    artigo=0,
                    paragrafo=0,
                    detalhe=(
                        f"Votação aprovada com {rnd['sim']} votos sim, abaixo do limiar de "
                        f"{entry['limiar']} ({regra_label}, {entry['membros']} membros)"
                    ),
                    trecho=(
                        f"SAPL ({rnd['resultado_sapl']}): sim={rnd['sim']}, "
                        f"nao={rnd['nao']}, abstencoes={rnd['abstencoes']} "
                        f"(matéria {entry['materia_id']}, votação {rnd['votacao_id']})"
                    ),
                    payload=payload,
                    evidencias=quorum_evidencias,
                    extracao=extracao_mode,
                    extracao_motivo=extracao_motivo,
                )
            )
    return quorum_summary


def analyze_fine_ranges(
    ctx: CorpusContext,
    achados: list[Achado],
) -> dict:
    """Detect inverted and mutually incompatible fine ranges and return audit summary."""
    catalog = ctx.catalog
    parsed_by_urn = ctx.parsed_by_urn
    by_key = ctx.by_key
    revogada_norma = ctx.revogada_norma
    revogado_artigo = ctx.revogado_artigo
    alterado_artigo = ctx.alterado_artigo

    fine_audit_ranges: list[dict] = []
    fine_audit_pairs: list[dict] = []
    ordered_candidates: list[dict] = []
    inverted_count = 0
    ordered_count = 0

    for meta in catalog:
        parsed = parsed_by_urn.get(meta.urn)
        if not parsed or not parsed.faixas_multa:
            continue
        label_origem = f"{meta.tipo_sigla} {meta.numero}/{meta.ano}"
        norm_repealed = meta.urn in revogada_norma
        norm_verifiable = not parsed.has_duplicate_scan

        for fr in parsed.faixas_multa:
            clause_repealed = (
                norm_repealed or fr.revogado or (meta.urn, fr.artigo) in revogado_artigo
            )
            clause_superseded = (meta.urn, fr.artigo) in alterado_artigo
            operative = (
                (not clause_repealed) and (not clause_superseded) and norm_verifiable
            )
            ordered = fr.min_value <= fr.max_value

            offense_key: tuple[str, int, int, int] | None = None
            offense_key_str: str | None = None
            if fr.offense_ref is not None:
                ref = fr.offense_ref
                if ref["scope"] == "self":
                    offense_key = (
                        meta.urn,
                        ref["artigo"],
                        ref["paragrafo"],
                        ref["inciso"],
                    )
                else:
                    target = by_key.get(
                        _norm_key(
                            ref["target_tipo"], ref["target_numero"], ref["target_ano"]
                        )
                    )
                    target_id = (
                        target.urn
                        if target is not None
                        else f"ext:{ref['target_tipo']}:{ref['target_numero']}/{ref['target_ano']}"
                    )
                    offense_key = (
                        target_id,
                        ref["artigo"],
                        ref["paragrafo"],
                        ref["inciso"],
                    )
                offense_key_str = f"{offense_key[0]}#art={offense_key[1]}&par={offense_key[2]}&inc={offense_key[3]}"

            rec = {
                "urn": meta.urn,
                "norma": label_origem,
                "url": meta.url_norma,
                "artigo": fr.artigo,
                "paragrafo": fr.paragrafo,
                "inciso": fr.inciso,
                "min_value": fr.min_value,
                "max_value": fr.max_value,
                "unit": fr.unit,
                "raw_min": fr.raw_min,
                "raw_max": fr.raw_max,
                "raw_range": fr.raw_range,
                "clause_start": fr.clause_start,
                "clause_end": fr.clause_end,
                "range_start": fr.range_start,
                "range_end": fr.range_end,
                "start_line": fr.start_line,
                "end_line": fr.end_line,
                "offense_key": offense_key_str,
                "liable_party": fr.liable_party,
                "qualifiers": list(fr.qualifiers),
                "operative": operative,
                "ordered": ordered,
                "snippet": fr.snippet,
            }
            fine_audit_ranges.append(rec)

            if not operative:
                continue

            fr_span = TextSpan(
                inicio=fr.range_start,
                fim=fr.range_end,
                trecho_exato=fr.raw_range,
                linha_inicio=fr.start_line,
                linha_fim=fr.end_line,
            )

            if not ordered:
                inverted_count += 1
                ev_faixa = text_span_evidence(meta, parsed, fr_span, "faixa_multa")
                fine_verified = fr.unit in (
                    "BRL",
                    "UFM",
                    "VR",
                ) and is_supported_fine_range_strict(ev_faixa.trecho_exato)
                achados.append(
                    Achado(
                        prefixo="multa_inv",
                        categoria="multa_faixa_invertida",
                        grau="certo",
                        urn_origem=meta.urn,
                        norma_origem=label_origem,
                        url_origem=meta.url_norma,
                        urn_alvo=meta.urn,
                        norma_alvo=label_origem,
                        url_alvo=meta.url_norma,
                        artigo=fr.artigo,
                        paragrafo=fr.paragrafo,
                        detalhe=(
                            f"Faixa de multa invertida em {decode_artigo(fr.artigo)}: "
                            f"mínimo ({_fmt_fine(fr.min_value, fr.unit)}) maior que máximo "
                            f"({_fmt_fine(fr.max_value, fr.unit)})"
                        ),
                        trecho=fr.snippet,
                        payload={
                            "min_value": fr.min_value,
                            "max_value": fr.max_value,
                            "unit": fr.unit,
                            "raw_min": fr.raw_min,
                            "raw_max": fr.raw_max,
                            "clause_start": fr.clause_start,
                            "clause_end": fr.clause_end,
                            "range_start": fr.range_start,
                            "range_end": fr.range_end,
                            "start_line": fr.start_line,
                            "end_line": fr.end_line,
                            "inciso": fr.inciso,
                        },
                        evidencias=[ev_faixa],
                        extracao="verificada_no_kernel"
                        if fine_verified
                        else "nao_verificada",
                    )
                )
                continue

            ordered_count += 1
            if offense_key is not None and fr.liable_party is not None:
                ordered_candidates.append(
                    {
                        "rec": rec,
                        "meta": meta,
                        "parsed": parsed,
                        "span": fr_span,
                        "offense_key": offense_key,
                        "match_key": (
                            offense_key,
                            fr.unit,
                            fr.liable_party,
                            tuple(sorted(set(fr.qualifiers))),
                        ),
                    }
                )

    grouped_candidates: dict[tuple, list[dict]] = {}
    for cand in ordered_candidates:
        grouped_candidates.setdefault(cand["match_key"], []).append(cand)

    compatible_pairs = 0
    incompatible_pairs = 0
    for group in grouped_candidates.values():
        if len(group) < 2:
            continue
        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                r1 = group[i]["rec"]
                r2 = group[j]["rec"]
                clause_id1 = (
                    r1["urn"],
                    r1["artigo"],
                    r1["paragrafo"],
                    r1["inciso"],
                    r1["clause_start"],
                )
                clause_id2 = (
                    r2["urn"],
                    r2["artigo"],
                    r2["paragrafo"],
                    r2["inciso"],
                    r2["clause_start"],
                )
                if clause_id1 == clause_id2:
                    continue
                lo1, hi1 = r1["min_value"], r1["max_value"]
                lo2, hi2 = r2["min_value"], r2["max_value"]
                compatible = max(lo1, lo2) <= min(hi1, hi2)
                pair_rec = {
                    "urn1": r1["urn"],
                    "norma1": r1["norma"],
                    "artigo1": r1["artigo"],
                    "paragrafo1": r1["paragrafo"],
                    "inciso1": r1["inciso"],
                    "lo1": lo1,
                    "hi1": hi1,
                    "range_start1": r1["range_start"],
                    "range_end1": r1["range_end"],
                    "start_line1": r1["start_line"],
                    "end_line1": r1["end_line"],
                    "urn2": r2["urn"],
                    "norma2": r2["norma"],
                    "artigo2": r2["artigo"],
                    "paragrafo2": r2["paragrafo"],
                    "inciso2": r2["inciso"],
                    "lo2": lo2,
                    "hi2": hi2,
                    "range_start2": r2["range_start"],
                    "range_end2": r2["range_end"],
                    "start_line2": r2["start_line"],
                    "end_line2": r2["end_line"],
                    "unit": r1["unit"],
                    "offense_key": r1["offense_key"],
                    "liable_party": r1["liable_party"],
                    "qualifiers": r1["qualifiers"],
                    "compatible": compatible,
                }
                fine_audit_pairs.append(pair_rec)
                if compatible:
                    compatible_pairs += 1
                else:
                    incompatible_pairs += 1
                    achados.append(
                        Achado(
                            prefixo="multa_inc",
                            categoria="multa_faixas_incompativeis",
                            grau="provavel",
                            urn_origem=r1["urn"],
                            norma_origem=r1["norma"],
                            url_origem=r1["url"],
                            urn_alvo=r2["urn"],
                            norma_alvo=r2["norma"],
                            url_alvo=r2["url"],
                            artigo=r1["artigo"],
                            paragrafo=r1["paragrafo"],
                            detalhe=(
                                f"Faixas de multa incompatíveis ({r1['unit']}, {r1['liable_party']}): "
                                f"{r1['norma']} ({decode_artigo(r1['artigo'])}) fixa "
                                f"{_fmt_fine(lo1, r1['unit'])} a {_fmt_fine(hi1, r1['unit'])}, "
                                f"enquanto {r2['norma']} ({decode_artigo(r2['artigo'])}) fixa "
                                f"{_fmt_fine(lo2, r2['unit'])} a {_fmt_fine(hi2, r2['unit'])}"
                            ),
                            trecho=f"{r1['snippet']} || {r2['snippet']}",
                            payload={
                                "lo1": lo1,
                                "hi1": hi1,
                                "lo2": lo2,
                                "hi2": hi2,
                                "unit": r1["unit"],
                                "offense_key": r1["offense_key"],
                                "liable_party": r1["liable_party"],
                                "qualifiers": r1["qualifiers"],
                                "range1": {
                                    "urn": r1["urn"],
                                    "artigo": r1["artigo"],
                                    "paragrafo": r1["paragrafo"],
                                    "inciso": r1["inciso"],
                                    "clause_start": r1["clause_start"],
                                    "clause_end": r1["clause_end"],
                                    "range_start": r1["range_start"],
                                    "range_end": r1["range_end"],
                                    "start_line": r1["start_line"],
                                    "end_line": r1["end_line"],
                                },
                                "range2": {
                                    "urn": r2["urn"],
                                    "artigo": r2["artigo"],
                                    "paragrafo": r2["paragrafo"],
                                    "inciso": r2["inciso"],
                                    "clause_start": r2["clause_start"],
                                    "clause_end": r2["clause_end"],
                                    "range_start": r2["range_start"],
                                    "range_end": r2["range_end"],
                                    "start_line": r2["start_line"],
                                    "end_line": r2["end_line"],
                                },
                            },
                            evidencias=[
                                text_span_evidence(
                                    group[i]["meta"],
                                    group[i]["parsed"],
                                    group[i]["span"],
                                    "faixa_multa_1",
                                ),
                                text_span_evidence(
                                    group[j]["meta"],
                                    group[j]["parsed"],
                                    group[j]["span"],
                                    "faixa_multa_2",
                                ),
                            ],
                        )
                    )

    return {
        "total_ranges": len(fine_audit_ranges),
        "ordered_ranges": ordered_count,
        "inverted_ranges": inverted_count,
        "checked_pairs": len(fine_audit_pairs),
        "compatible_pairs": compatible_pairs,
        "incompatible_pairs": incompatible_pairs,
        "ranges": fine_audit_ranges,
        "pairs": fine_audit_pairs,
    }
